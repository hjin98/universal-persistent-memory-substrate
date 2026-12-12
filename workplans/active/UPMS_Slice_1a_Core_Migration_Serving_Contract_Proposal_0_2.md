# UPMS Slice 1a-core: migration and serving contract, proposal 0.2

12 December 2026 · drafted by Claude (AI, Opus 5.5) for the product owner · **proposal, not authority**: it binds nothing until the owner ratifies it after independent review. Governing protocol SSDP 7.2.1.

Supersedes proposal 0.1 (`UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_1.md`, SHA-256 `fac1dffb0421ea3c103bcb8b1a6e5dd498441e0e8d1338685c3c7a51c9fe92aa`), which is kept unchanged. It answers Sol's review of 0.1 (`UPMS_Migration_Contract_And_16c_Repair_Round_Two_Sol_Review.md`, SHA-256 `5ab05d90ddd7cf77acb76f113718977c155d5775d70319a39ea6467588dff9f5`): the Serious Challenge F-S16CM5-01 and the contract parts of F-S16CM5-02 to -05. The owner chose this revision on 12 December 2026 ("Draft contract 0.2"), to be implemented and then given one Sol pass.

## Why 0.2

Proposal 0.1's M1 kept service sessions out of a running database by closing it to the service roles (revoking `CONNECT`) and then counting the sessions still connected. Sol showed that this cannot work. PostgreSQL checks `CONNECT` before a new backend appears in `pg_stat_activity`. So a connection that passed the check just before the revoke can be missing from the count and still finish starting during the migration. No check made on a live database closes that window. The revoke also changed the database's permissions on a refusal, and could wait on catalog locks (F-S16CM5-02).

Proposal 0.2 does not try to exclude sessions from a live database. An upgrade never runs on the server the services use. It verifies that the cluster is stopped and starts it again on a server no service can enter. That server only admits the bootstrap superuser. The upgrade then migrates, validates the result, and stops that server again. This is the design Sol suggested: a verified stop, then an isolated maintenance start, with service admission closed until the target registry is validated. Sol saw no reason to reopen D3, and none arises here. Core 6.34 §9.6 (staged validation, atomic publication, interruption recovery) and D4 0.77 §5.4 (READ, MIGRATE or REJECT; batch-transactional, resumable migrations) are unchanged.

## Facts this relies on

Checked in the code at `55d295d` and in PostgreSQL 16.

- **F1. One cluster per instance, on a private socket.** `upms init` creates the instance's own cluster. It listens only on a Unix socket in the instance's runtime directory, with no TCP (profile §3.1). Every service process (`upmsd`, `upms-worker`, `upms-backup`) connects only to that configured socket directory.
- **F2. `upmsd` holds the instance's runtime lock for its whole life.** This is an exclusive `flock` on `<socket>.lease`. Restore holds the same lock. `upms-backup` is `upmsd`'s child and ends with it. The kernel releases the lock only when every holder has exited.
- **F3. PostgreSQL authenticates against a configuration chosen at start.**
  - The `hba_file` setting can be set only when the server starts.
  - A reload re-reads only that file.
  - A connection whose role matches no line of it is rejected at authentication, before it reaches any database.
- **F4. A server can start only when the previous one has fully gone.** PostgreSQL's data-directory lock file and shared-memory interlock refuse to start a server while any process of an earlier server on the same data directory is still attached. A successful start therefore proves that every backend of the earlier server has exited.
- **F5. A session never outlives its server.** Stopping the cluster ends every session. A session opened afterwards belongs to a different server, and no session from before survives into it.
- **F6. The registry says exactly how far a migration got.** §5.4's registry (`upms_migration.record`) records each step in the same transaction as its effect:
  - a DDL step together with its record row;
  - a batched step's `running` row first, then each batch with its cursor;
  - an autocommit maintenance step's row stays `running` until that step has succeeded.

  After a crash, the registry is the durable record of progress.

## Proposed contract (addition to D4 0.77 §5.4)

**M1. An upgrade migrates only on an isolated server.** A schema migration of an existing instance's database runs only on a server of that instance's cluster that meets two conditions:

- the upgrade itself started it, after finding the cluster stopped;
- it listens only on a new private socket directory that no configuration names, with an `hba_file` admitting only the bootstrap superuser by peer authentication, and no replication.

No service-role connection can authenticate to this server, whatever build made it and whenever it started (F3). No session from before the start survives into it (F4, F5). The migration runs as the bootstrap superuser (D4 §3.2), as `upms init` does.

**M2. Admission refuses at once and changes nothing.** `upms --config PATH upgrade` (the CLI's global-option form) refuses before it writes anything, opens a database session or starts a server. The refusals use §18's `unsupported_in_slice` with a reason, so §18's closed set is unchanged:

- `instance_busy`: the runtime lock is held, by `upmsd`, a restore or another upgrade. The lock is tried without waiting.
- `cluster_running`: the cluster is running on its service socket. `pg_ctl status` is used for this check, with a time bound.

A server running on a private maintenance socket is what an interrupted upgrade leaves behind (M7). The upgrade stops it and continues; it does not refuse.

**M3. Publication only after validation.** After migrating, the upgrade checks, on the maintenance server, that the registry is exactly this code's: every known step applied with its recorded digest, none running and none unknown (`require_current`). It then stops the maintenance server and verifies that the server has stopped. Only then does it report success.

The upgrade never starts the cluster on the service socket. The next ordinary `upmsd` start does that, and it is admitted only on a complete registry (M4).

On any failure after admission (a migration error, a refused or timed-out start, a failed validation), the upgrade does three things:

- stops the server it started or tried to start (a failed `pg_ctl start` may still have started one);
- verifies that the server has stopped;
- reports the typed error with the stage it reached.

The registry keeps the progress (F6). A crash of the upgrade process itself is handled by M7.

**M4. A serving process is admitted on one server and uses no other.**

- **Admission.**
  - `upmsd` and each `upms-worker` open a serving session before any other database session. They check the registry on it as `require_current` does.
  - Otherwise they refuse to start with `schema_unsupported` and a reason: `migration_pending`, the unknown version, or `registry_unreadable`. `registry_unreadable` applies when the role cannot read the registry, as a worker on a schema before migration 45 cannot. That case is recognised by its SQLSTATE (`42501`, insufficient privilege), never by message text.
  - Before it starts or connects to anything, `upmsd` refuses with `schema_unsupported` and reason `maintenance` if the cluster is running on a socket other than its service socket. It starts nothing in that case.
- **Staying on that server.** The process uses database sessions of only the server it was admitted on:
  - **`upmsd`**: no upgrade can start while it lives, because the upgrade needs its runtime lock (F2, M2). So every server it can reach has the admitted schema.
  - **`upms-worker`**: it holds no host lock. Each database session it opens after admission is used only after its serving session has been found alive, checked after the new session was opened. A session opened on a later server finds the serving session dead (F5).

**M5. Losing the serving session stops the process (fail-stop).**

- **One sticky transition.** Loss of the serving session, however it is detected, sets a single process-wide fence that is never cleared. From then on:
  - every frame is answered `fenced`, including `ping` and both hello forms;
  - no new canonical transaction begins;
  - the process closes its sessions and exits with status 4.

  The process never admits itself again, including a restore's reopening within the same process. A restart is a new process and passes M4.
- **Work in flight.**
  - A reply whose transaction committed before the loss may be sent. It was produced on the admitted server, before any migration could start (M1, M2). The release-right and barrier rules for committed replies are unchanged.
  - A transaction begun before the loss commits or fails on its own session, which belongs to the admitted server (F5). If that server has stopped, the transaction fails without committing. A request that `upmsd` admitted before the loss may still read, on a server with the admitted schema (M4). But any canonical transaction it begins after the loss is refused. So a release that had not committed answers `release_unavailable` (I-78), never content.
  - A worker's `--once` run checks its serving session once more before it reports success. If the session is gone, it exits with status 4.
- **Detection is liveness, not safety.** A lost session is noticed at the next request, commit, job or watchdog poll (every second for `upmsd`). Safety does not depend on how soon. No migration can start until the server holding the lost session has stopped (M1). And no process uses a later server (M4).

**M6. Checks that stay.** These are kept as cheap defence in depth against registry changes made outside this contract:

- the per-request registry check at admission (F-S16CM2-06, X10);
- the authorization-phase recheck of a logged entry, where a registry lost after the durable append becomes a typed void receipt (I-3).

**M7. Durable states and recovery.** The cluster's run state and the registry are the upgrade's durable state. No separate state file is needed.

| State | What is durable | Starts of this build | A build from before the upgrade |
|---|---|---|---|
| **Published** | registry complete, cluster stopped or serving normally | admitted (M4) | finds versions it does not know: refused (§5.4) |
| **In maintenance** | a server on a private socket (its `postmaster.pid` names the socket) | `upmsd` refuses with `maintenance`; a worker cannot reach the service socket and exits | cannot reach the service socket |
| **Interrupted** | no server; registry incomplete | refused: `migration_pending` (an `upmsd` that started the cluster to check stops it again) | finds an unknown version: refused (§5.4); if the crash came before the attempt's first record, finds its own complete registry and serves it correctly, since nothing changed |

**Recovery** is running `upms --config PATH upgrade` again. It stops a leftover maintenance server (M2) and starts a new one. It then resumes, or rolls back as §5.4 provides (a batched step's rollback is a new forward migration), validates, and publishes (M3). An upgrade that is run again on a published instance finds nothing to apply, validates, and reports.

**M8. Operator procedure.**

1. Stop `upmsd`, which stops the cluster it started, and every `upms-worker`.
2. If the cluster is still running (something else started it), stop it with `pg_ctl -D <pg_data> stop`.
3. Run `upms --config PATH upgrade`.
4. Start `upmsd` and the workers.

A worker of this build left running does not block the upgrade. It fences itself and exits with status 4 when it next touches the database (M4, M5). A worker built before this contract has no such check, so stopping it in step 1 is mandatory.

While the maintenance server runs, it admits no replication connection, so physical backup and standby streaming pause for the upgrade. They resume against the published server under the existing WAL-retention and backup rules, which this contract does not change.

## Other paths that migrate

- **`upms init`**: migrates a new cluster before any service exists. `upmsd --bootstrap` is part of provisioning, a lifecycle path distinct from serving admission.
- **Logical restore and physical restore**: migrate a staged cluster in a separate data directory on a private temporary socket, under the runtime lock. They publish it by exchange after stopping the live cluster. No service process can reach the stage (F1). A worker that outlives the exchange fences by M4 and M5.
- **Archive test restore**: migrates a scratch database that nothing serves.

None of these changes. M1 to M3 bind the one path that migrates an instance's own database in place: the upgrade.

## Delegated to D4 implementation

- The private socket directory's place, its name and its removal. The suggested place is under the runtime directory, which the runtime lock already requires to be the owner's with mode 0700. Also the maintenance `hba_file`'s place.
- How the upgrade recognises its own leftover server. The suggested way is the socket directory named in `postmaster.pid`. Also the time bounds on `pg_ctl status`, `start` and `stop`.
- The form of the serving session. It needs no advisory lock any more: exclusion rests on M1, M2 and F2, not on a lock. Also the watchdog's period and the exact exit statuses, beyond 4 for a fence and 3 for a refused start.
- How a worker routes its sessions through the after-open check.

## Not covered (stated limits)

- Writes by a database superuser, or by a client that runs as the instance's operating-system user and finds the private socket. The bootstrap superuser is the instance's owner. M1's `hba_file` admits it on purpose.
- A worker built before this contract and left running across an upgrade (M8 makes stopping it mandatory). A build before this contract is otherwise excluded: from the maintenance server by M1, which holds for any client, and after an interrupted upgrade by its own §5.4 registry check.
- Online migration while serving. It is not needed for the pilot and would reopen this contract.
- Processes on another host. F1 makes the cluster reachable only through a Unix socket on this host.

## Change map from 0.1

| 0.1 | 0.2 | Finding |
|---|---|---|
| M1: close the live database (revoke `CONNECT`), then count service sessions | M1: migrate only on an isolated server the upgrade started after a verified stop | F-S16CM5-01 (Serious Challenge) |
| M2: immediate refusal, but the revoke was written first and could wait on catalog locks | M2: refusals decided from the host lock and the cluster's run state only, before any write or session; reasons `instance_busy` and `cluster_running` | F-S16CM5-02 |
| (none): unconditional regrant reopened the database after a failure | M3 and M7: publication only after a validated registry; durable states and recovery; failed starts cleaned up and verified | F-S16CM5-03 |
| `upms upgrade --config <path>` | `upms --config PATH upgrade`, as the parser and the other commands have it | F-S16CM5-03 |
| M3: shared advisory lock, then the registry; a closed database read from libpq's English message | M4: serving session and registry; `registry_unreadable` from SQLSTATE; `maintenance` refusal; a worker's after-open check; no exclusion lock | F-S16CM5-05; F-S16CM5-01 for the lock |
| M4: fence set on some paths only; `ping` and hello not fenced; detection treated as part of exclusion | M5: one sticky fence; every frame `fenced`; committed replies may be sent; `--once` final check; detection only for liveness | F-S16CM5-04 |
| M5 | M6, unchanged | — |
| M6: stop the services, upgrade, start | M8: also stop the cluster; mandatory for pre-contract workers; replication and backup pause | F-S16CM5-03; Sol's note on physical backup |

## Owner decisions

1. **Ratify 0.2 in place of 0.1** as an addition to D4 0.77 §5.4 (recommended), after the one Sol pass the owner has already chosen. Ratifying it also retires proposal 0.1's M1 to M6.
2. **Accept the limit on pre-contract workers** (stopping them is procedure only). The alternative is a version handshake on the worker's connection to `upmsd`, which is a protocol change this slice does not otherwise need.

## Affected surface and acceptance

- **Code**:
  - `cli.py`: the upgrade command, M1 to M3 and M7.
  - `daemon.py`:
    - `pg_start` for the maintenance server;
    - the `maintenance` start refusal;
    - the fence (M5);
    - removal of the exclusion lock from the serving session.
  - `db/migrate.py`:
    - remove the `CONNECT` revoke, regrant and session count;
    - `registry_unreadable`.
  - `worker.py`:
    - the after-open check;
    - `--once`.

  M6's checks are unchanged.
- **Tests that must falsify it** (real PostgreSQL, real processes):
  - **Refusals.**
    - The upgrade is refused by a running `upmsd`, a second upgrade and a running cluster.
    - Each refusal leaves the permissions, the registry and the cluster's run state unchanged.
  - **The isolated server.** During maintenance:
    - `upms_core`, `upms_worker` and `upms_backup` cannot connect, neither to the service socket nor to the private one;
    - the bootstrap superuser can connect.
  - **A real pending migration through the CLI.** `upmsd` refuses before the upgrade and serves after it.
  - **Crash and recovery.**
    - The upgrade process is killed with its maintenance server left running, and before and after the migration commits.
    - `upmsd` refuses in each state.
    - A rerun recovers and publishes.
  - **A failed migration** stops the server and leaves the registry incomplete.
  - **Worker admission on predecessor grants** gives `registry_unreadable`.
  - **Fencing.**
    - A worker session opened on a restarted server fences the worker.
    - `--once` exits 4 when its session is lost after its last check.
    - `ping` and hello answer `fenced` after loss.
    - A fenced `upmsd` exits 4.
  - **M6 regressions**: X10, V54 and both typed-void tests still pass.
- **Evidence specification**: C-5.4 gains clauses for M1 to M5 and M7. T16(a) and V-54 are unchanged.
- **Retained records**: none material, because the upgrade's durable outcome is the registry, which §5.4 already retains. Refusals and exits appear in the CLI output and the daemon log. No new canonical or retained record.

Reopen this contract if:

- online migration is wanted;
- a service process must reach the cluster other than through the instance's own Unix socket;
- PostgreSQL's start-time authentication or data-directory interlock (F3, F4) changes.
