# UPMS Slice 1a-core: migration and serving contract, proposal 0.3

12 December 2026 · drafted by Claude (AI, Opus 5.5) for the product owner · **proposal, not authority**: it binds nothing until the owner ratifies it after independent review. Governing protocol SSDP 7.2.1.

Supersedes proposal 0.2 (`UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_2.md`, SHA-256 `fa7177aa45e40d4214066f3634f0af3d2680a109aa9419e3ef11139cef8b5181`), which is kept unchanged. It answers Sol's review of 0.2 (`UPMS_Migration_Contract_0_2_Sol_Review.md`, SHA-256 `a279bfe8007afb378731273142d80354de3d6f92539822ad8153799d0b8359fa`): the Serious Challenges F-S16CM6-01 and -02 and the contract parts of F-S16CM6-03 to -05. The owner chose this revision on 12 December 2026 ("Draft contract 0.3").

## Why 0.3

Sol kept 0.2's design (a verified stop, then an isolated maintenance start) and found four places where the text or its realization decided too much from too little:

- **Ownership (F-S16CM6-01).** 0.2 took any server on a socket other than the service socket to be an interrupted upgrade's, and stopped it. PostgreSQL writes `postmaster.pid` before it binds its sockets and records only the first socket it binds. So a service server that is still starting, or one started by hand on another socket, would be stopped by an upgrade that should have refused.
- **Synchronous replica (F-S16CM6-02).** The pilot's replica fixture sets `synchronous_standby_names` in the primary's configuration. The maintenance server inherits it but admits no replication connection, so a migration's `COMMIT` can wait for ever.
- **Verified stop (F-S16CM6-03).** `pg_ctl status` exit 4 (data directory not accessible) was read as "stopped", the stop's own result was discarded, and the private files were removed even when the stop was uncertain.
- **Fence and release boundaries (F-S16CM6-04, -05).** Some frames could get an earlier answer than `fenced`; a closed session could be replaced at start; and 0.2 did not say what happens to a release transaction that began before the loss and commits after it.

0.3 keeps M1 and the architecture. It adds a durable **launch record** that proves which server an upgrade owns, a positive **stopped** outcome, an **exclusion** of synchronous-replica configurations from this revision, and exact fence and release boundaries. Core 6.34 §9.6 and D4 0.77 §5.4 are unchanged. No D3 change arises.

## Facts this relies on

F1 to F6 of 0.2 stand, with two corrections from Sol:

- **F2.** The runtime lock (`<socket>.lease`) serializes the processes that take it: `upmsd`, restore and the upgrade. It does not identify the cluster and does not coordinate with a postmaster started by other means.
- **F4.** A successful start proves that **no process of an earlier server can still operate on the cluster** (PostgreSQL checks the data-directory lock and the recorded shared-memory segment). It does not prove more than that.

New facts, checked in PostgreSQL 16:

- **F7. `postmaster.pid`** is written at the start of a server's life. Its first line is the postmaster's PID, its second the data directory, its third the start time, its fifth the first socket directory the server bound (empty until one is bound), and its eighth the server's status (`starting`, `stopping`, `ready`, `standby`). A server is identified by its PID and start time.
- **F8. `pg_ctl status`** exits 0 when a server is running, 3 when none is, and 4 when the data directory cannot be read. `pg_ctl stop -w -t N` exits nonzero when the server did not stop within N seconds.
- **F9. `postgres -C name -D <pg_data>`** prints the value a parameter would have from the configuration files, without starting a server.

## Proposed contract (addition to D4 0.77 §5.4)

**M1. An upgrade migrates only on an isolated server** that it started itself, after a verified stop, and that it owns by its launch record (M3). The server listens only on a new private socket directory that no configuration names, with an `hba_file` admitting only the bootstrap superuser by peer authentication and no replication. Unchanged from 0.2 otherwise.

**M2. Admission refuses at once and changes no instance state.** `upms --config PATH upgrade` decides from the runtime lock, the cluster's status, `postmaster.pid`, the launch record and the configuration files only. It refuses before it opens a database session, starts or stops a server, or writes anything except the lease file. The lease file and its directory are the host's coordination objects; any `upmsd` start creates them too. Refusals use §18's `unsupported_in_slice` with a reason:

| Reason | When |
|---|---|
| `instance_busy` | The runtime lock is held (`upmsd`, a restore or another upgrade). Tried without waiting. |
| `cluster_running` | A server is running and is not owned by a launch record (M3). That includes the service server, a server on any other socket, and a server whose status or socket line is not yet final (`starting`, `stopping`, empty socket line). |
| `cluster_status_unknown` | `pg_ctl status` exits other than 0 or 3, or does not answer within its bound. |
| `synchronous_replica` | The configuration files give `synchronous_standby_names` a non-empty value (F9). See M9. |
| `configuration_unreadable` | `postgres -C` cannot read the configuration files. |
| `socket_path` | The private socket's path would exceed the platform's Unix socket path limit (M3). |

A server that **is** owned by a launch record is an interrupted upgrade's. The upgrade stops it (M3) and continues.

**M3. Launch ownership, verified stop, and publication.**

- **Launch record.** Before it starts the maintenance server, the upgrade writes `upgrade-launch.json` in the instance's data directory (`data_dir`), synced to disk. The record names the cluster's `pg_data`, the private socket directory and the `hba_file`. Once `pg_ctl start` has returned, the upgrade adds the postmaster's PID and start time from `postmaster.pid` (F7), synced again.
- **Ownership.** A running server is owned by the record when all of these hold: `postmaster.pid`'s data directory is the record's `pg_data`; its status is `ready`; its socket line is the record's socket directory; and, when the record holds a PID and start time, they match. Anything else is not owned. The upgrade never stops a server it does not own.
- **Verified stop.** Stopping means `pg_ctl stop -m fast` with a time bound, then `pg_ctl status`. Only exit 3 counts as stopped. A stop that fails or times out, or a status of 4 or no answer, is **unverified**.
- **Private files.** The private socket directory, its `hba_file` and the launch record are removed only after a verified stop, the record last. While the stop is unverified they stay, so a later run can prove ownership again.
- **Publication.** After migrating, the upgrade validates the registry on the maintenance server (`require_current`), stops it, verifies the stop, removes the private files, and only then reports success.
- **Failure.** On any failure after admission, the upgrade attempts a verified stop of the server it owns, then reports `schema_unsupported` with reason `upgrade_interrupted`, the stage reached, and `maintenance` = `stopped` or `unverified`. If ownership cannot be proved (for example a launch that timed out with the server still `starting`), it stops nothing, keeps the record and the private files, and reports `maintenance` = `unverified`.
- **Socket path.** The private socket's path must fit the platform's Unix socket path limit. A longer path is refused at admission, before the record is written (`unsupported_in_slice`, reason `socket_path`).

**M4. A serving process is admitted on one server and uses no other.**

- **Admission** is unchanged from 0.2: `upmsd` and each `upms-worker` open a serving session first and check the registry on it (`migration_pending`, unknown version, or `registry_unreadable` by SQLSTATE 42501).
- **`upmsd` refuses with `maintenance`** before it starts or connects to anything if a launch record exists or the cluster is running on a socket other than its service socket. It starts nothing in that case.
- **`upmsd` stays on its server** because every supported restart of the cluster is serialized against it: `upmsd` itself, a restore and an upgrade all need its runtime lock (F2). A restart by other means while `upmsd` runs is unsupported. If one happens, `upmsd` fences at its next check (M5); until then a new session it opens can reach the restarted server, which has the admitted schema because no upgrade can run without the lock. This is a stated limit, not a guarantee.
- **`upms-worker`** holds no host lock. Each database session it opens after admission is used only after its serving session has been found alive, checked after that session was opened (unchanged).

**M5. Losing the serving session stops the process (fail-stop).**

- **States.** The serving session is in one of four states: `never_held`, `held`, `released` (ended on purpose, as when the daemon stops or a restore replaces the instance) and `lost`. `lost` is sticky: it sets the fence, and nothing clears it. A session can be opened only from `never_held` or `released`. A `held` session found closed or failing a check is `lost`, never replaced.
- **The fence applies first.** Once fenced, every decoded request frame is answered `fenced` before any other check: transmitter, operation name, argument shape, configuration, restore state and quiescing included. Only a frame that cannot be decoded is handled as before (the connection closes). The daemon then closes its sessions and exits with status 4; a worker exits with status 4.
- **The boundary for work in flight is a canonical transaction's begin.** Every canonical transaction checks the serving session as its first step (`_begin`). Then:
  - A transaction whose begin check passed before the loss commits or fails on its own session, which belongs to the admitted server (F5). If it commits, after the fence was set or not, its reply is sent under the unchanged release-right and barrier rules.
  - A transaction whose begin check comes after the loss is refused. For an agent session the answer is `release_unavailable` (I-78), never content; for any other client it is `fenced`.
- **Typed answer while the daemon runs.** An admitted request whose database work fails because the serving session was lost (the server stopped, for example) gets the same typed answer on its live connection: `release_unavailable` for an agent session, otherwise `fenced`. The connection ends only when the daemon exits.
- **Detection is liveness only.** A loss is noticed at the next request, transaction, job or watchdog poll. The watchdog polls about once a second; that is a cadence, not an exit deadline. Safety does not depend on it: no migration can run until the server holding the lost session has stopped (M1, M3), and no process uses a later server (M4).
- **`--once`.** A worker's `--once` run checks its serving session once more before it reports success, and exits 4 if it is lost (unchanged).

**M6. Checks that stay.** Unchanged from 0.2 (the per-request registry check at admission; the authorization-phase recheck with typed void receipts).

**M7. Durable states and recovery.** The durable state is the cluster's run state, `postmaster.pid`, the launch record and the registry.

| State | Durable evidence | `upmsd` (this build) | Rerunning the upgrade |
|---|---|---|---|
| **Published** | no launch record; registry complete | admitted (M4) | finds nothing to apply, validates, reports |
| **Launching** | record without PID; a server may be starting | refuses: `maintenance` | owns it once `ready` on the record's socket; otherwise refuses `cluster_running` while it starts, and finds it stopped if it failed |
| **In maintenance** | record; owned `ready` server | refuses: `maintenance` | stops it (verified), continues |
| **Stop unverified** | record; server state not proven stopped | refuses: `maintenance` (or `cluster_status_unknown` from the CLI) | proves ownership and stops it, or refuses; the operator inspects |
| **Stopped, incomplete** | record; no server; registry incomplete | refuses: `maintenance` | removes the private files, starts again, resumes or rolls back (§5.4) |
| **Stopped, complete** | record; no server; registry complete (crash after validation) | refuses: `maintenance` | removes the private files, starts, validates, publishes |
| **Failed, stopped** | no record (removed after the failure's verified stop); registry incomplete | refuses: `migration_pending` | starts, resumes or rolls back, publishes |

A build from before this contract refuses an incomplete or newer registry by its own §5.4 check. A crash before the attempt's first registry record leaves a registry the old build understands; it serves it correctly, since nothing changed.

**M8. Operator procedure.**

1. Stop `upmsd` (which stops the cluster it started) and every `upms-worker`. A worker built before this contract has no serving check, so the operator verifies that every such worker and its restart supervisor are stopped, and restarts only the selected build afterwards.
2. If the cluster still runs, stop it with `pg_ctl -D <pg_data> stop`.
3. Run `upms --config PATH upgrade`. On `maintenance` = `unverified`, inspect the cluster before anything else.
4. Start `upmsd` and the workers.

While the maintenance server runs it admits no replication connection; physical backup pauses for the upgrade (unchanged).

**M9. Synchronous replicas are excluded from this revision.** An upgrade is refused (`synchronous_replica`) when the configuration files give `synchronous_standby_names` a value. This revision does not specify maintenance-local WAL durability, the status of an upgrade's acknowledgement under primary loss, or the standby's catch-up before synchronized service resumes. Specifying them would change the accepted replica durability guarantee, which belongs to its upstream owner (owner decision 2). Until then, an instance with a synchronous standby cannot be upgraded by this command.

## Other paths that migrate

Unchanged from 0.2: `upms init`, logical and physical restore (which already start their staged clusters with `synchronous_standby_names=''` in a separate data directory), and archive test restores.

## Delegated to D4 implementation

- Names and places of the launch record and the private directory (suggested: `data_dir/upgrade-launch.json`; `upgrade-*` under the runtime directory).
- Time bounds for `pg_ctl status`, `start` and `stop`; the watchdog's period.
- The form of the serving-state machine and of the fence check at frame admission.

## Not covered (stated limits)

- Writes by a database superuser, or by a client running as the instance's operating-system user that finds the private socket (the bootstrap superuser is admitted on purpose). Such a user could also start a server on the record's socket directory by hand.
- A worker built before this contract left running across an upgrade (M8 makes stopping it mandatory).
- A restart of the cluster by other means while `upmsd` runs (M4).
- Synchronous-replica configurations (M9). Online migration. Processes on another host.
- A stalled (not dead) serving session: detection is by liveness only.

## Change map from 0.2

| 0.2 | 0.3 | Finding |
|---|---|---|
| A server on a non-service socket is a leftover; the upgrade stops it | Ownership by a durable launch record bound to `pg_data`, socket, status `ready`, PID and start time; anything else refused `cluster_running` | F-S16CM6-01 (Serious Challenge) |
| Maintenance inherits the primary's configuration | Synchronous-replica configurations refused at admission (M9) | F-S16CM6-02 (Serious Challenge) |
| Any nonzero `pg_ctl status` is stopped; stop result ignored; files removed regardless | Only status 3 is stopped; stop result checked; files kept until a verified stop; `maintenance` = `stopped`/`unverified` reported; `cluster_status_unknown`; socket path checked; lease file creation stated | F-S16CM6-03 |
| Fence checked after frame validation; a closed session could be reopened at start | Four serving states; fence first for every decoded frame, quiescing included | F-S16CM6-04 |
| `upmsd` "uses no other server" | Supported restarts serialized by the runtime lock; external restart a stated limit | F-S16CM6-04 |
| Release after loss: "a release that had not committed answers `release_unavailable`" | The boundary is the transaction's begin check; a begun release may commit and be sent; typed answer on a live connection when the server is gone | F-S16CM6-05 |
| F2, F4 wording | Corrected | Sol's fact dispositions |
| M7 three states | Six states with evidence and rerun behaviour | Sol's M7 note |

## Owner decisions

1. **Ratify 0.3 in place of 0.2** as an addition to D4 0.77 §5.4, after independent review.
2. **Synchronous replicas (M9).** Keep them excluded from this revision (proposed), or have a later revision specify maintenance-local durability, the acknowledgement's status under primary loss, and standby catch-up or reseed. The latter touches the accepted replica durability guarantee.
3. **Pre-contract workers.** Stopped by procedure only (M8; Sol finds this acceptable for the pilot if the operator can verify it), or a version handshake.

## Affected surface and acceptance

- **Code:** `cli.py` (admission, launch record, ownership, verified stop, recovery); `daemon.py` (`pg_status`, verified `pg_stop`, `upmsd`'s `maintenance` refusal on a launch record, serving states, fence at frame admission and in `dispatch`, typed answer on lost-session database failures); `worker.py` (unchanged unless the state machine applies).
- **Tests that must falsify it** (real PostgreSQL, real processes):
  - Refusals for `instance_busy`, `cluster_running` (service server; a server on another socket; a server `starting` with an empty socket line), `cluster_status_unknown`, `synchronous_replica`; each leaves the registry, permissions, data directory, launch record and run state unchanged.
  - An owned maintenance server left by a killed upgrade is stopped and the rerun publishes; an unowned server on another socket is not stopped.
  - A stop that cannot be verified keeps the private files and the record and reports `unverified`.
  - A crash after validation and before publication; `upmsd` refuses on the record; a rerun publishes.
  - The isolated server: service roles refused on both sockets with the authentication failure identified; a replication connection refused; the bootstrap user admitted.
  - Fence precedence: after loss, frames with an unknown operation, a disallowed transmitter, and during quiescing all answer `fenced`. A closed session at `start()` fences.
  - Release boundaries: loss after a release transaction's begin check (it commits; its reply and release right are observed); loss before the begin check (`release_unavailable`, no content); a stopped server before the request's snapshot (typed answer, live connection).
- **Evidence specification:** C-5.4 gains clauses for M1 to M5, M7 and M9.
- **Retained records:** none material. The launch record is transient upgrade state, removed on publication.

Reopen this contract if online migration is wanted, if synchronous replicas must be upgradable (M9), if a service process must reach the cluster other than through the instance's own Unix socket, or if PostgreSQL's start-time authentication, data-directory interlock or `postmaster.pid` layout (F3, F4, F7) changes.
