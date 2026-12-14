# UPMS Slice 1a-core: migration and serving contract, proposal 0.4

13 December 2026 · drafted by Claude (AI, Opus 5.5) for the product owner · **proposal, not authority**: it binds nothing until the owner ratifies it after independent review. Governing protocol SSDP 7.2.1.

Supersedes proposal 0.3 (`UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_3.md`, SHA-256 `c2996e8cda4c46a8794b7b4edb3cfac4a371d45ef005da6975eb56ccd6e8916d`), which is kept unchanged. It answers Sol's review of 0.3 (`UPMS_Migration_Contract_0_3_Sol_Review.md`, SHA-256 `c01e80bd944cb887b5602b728af0328180dc7f3a2465e2bcaa360c06f4ceecb8`): the Serious Challenges F-S16CM7-01 to -03 and the contract parts of F-S16CM7-04 to -06. The owner chose this revision on 13 December 2026 ("Draft contract 0.4").

## Why 0.4

0.3 tried to **prove from files** which server an upgrade owns. Sol showed that no set of file checks can do this: the server can change between the check and the signal, a record without a PID accepts a replacement, and PIDs are reused.

0.4 stops asking the question. The upgrade runs the maintenance server as **its own child process**, and the server **inherits the runtime lock**. Three consequences replace most of 0.3's M3 and M7:

- **The stop cannot hit another server.** The upgrade signals its own child. The kernel does not reuse a child's PID before its parent has collected it.
- **An upgrade that dies takes its server with it.** The kernel sends the server a fast-shutdown signal when the upgrade's process ends, however it ends.
- **Holding the lock proves nothing is left.** The lock stays held while any process of the maintenance server lives. A later upgrade or `upmsd` that gets the lock therefore knows that every earlier maintenance server has gone. Any server it then finds running is someone else's, and it is never stopped.

The launch record no longer proves ownership. It only marks an attempt that has not been published, and names its private directory.

0.4 also corrects the replica exclusion (M9), the send boundary (M5), and the connection used for migration (M1). Core 6.34 §9.6 and §9.4 and D4 0.77 §5.4 and §13.2 are unchanged. No D3 change arises.

## Facts this relies on

F1 to F6 of 0.2 stand as corrected by 0.3. F7 to F9 of 0.3 stand with Sol's nuances: line 1 of `postmaster.pid` can be negative for a single-user backend; `pg_ctl status` 3 can coexist with a stale PID file; `postgres -C` describes the configuration files and its own command line only, not an earlier server's command line.

New facts. F10 to F14 were observed on Linux with the project's PostgreSQL 16.15 (probe `probe.py`, in the review package):

- **F10. Child identity.** `postgres` started directly (not through `pg_ctl`) is the caller's child and is itself the postmaster. Its PID cannot be reused until the caller waits for it.
- **F11. Death signal.** With Linux's parent-death signal set to `SIGINT`, the server performs a fast shutdown when the process that launched it is killed with `SIGKILL`. It removed `postmaster.pid` and released the lock (0.1 s in the probe).
- **F12. Inherited lock.** An `flock` belongs to the open file, which a child inherits and PostgreSQL passes on to its own processes. With the launcher killed, the lock stayed held until the server had gone. With the postmaster killed and one backend still busy, `pg_ctl status` already said 3, while the lock stayed held until that backend ended (5.9 s).
- **F13. Command-line settings** outrank every configuration file, `ALTER SYSTEM` and a reload. A server started with an empty `synchronous_standby_names` on its command line kept it empty after the file was changed and reloaded.
- **F14. Connection identity.** On a Unix socket, the peer credentials name the process that listens, which is the postmaster. An explicit empty `hostaddr` stops libpq from taking `PGHOSTADDR` from the environment; a `host` alone does not.
- **F15. `postmaster.opts`** in the data directory holds the command line of the cluster's last start, and stays after the server stops.

## Proposed contract (addition to D4 0.77 §5.4)

**M1. An upgrade migrates only on its own isolated server.**

- **Isolated.** The server listens only on a new private socket directory that no configuration names. Its `hba_file` admits only the bootstrap superuser by peer authentication, and no replication.
- **Its own.** The server is the upgrade's child process (F10), holds the runtime lock by inheritance (F12), and is told to shut down if the upgrade ends (F11).
- **Fixed settings.** `listen_addresses`, the socket directory, the port, `hba_file`, `synchronous_commit`, `fsync` and `synchronous_standby_names` (empty) are set on the command line, so no file change or reload alters them while it runs (F13).
- **Its sessions.** Every session of the upgrade names the private socket directory and port explicitly and takes no libpq default from the environment or a service file. Before its first statement, the upgrade checks that the session's peer process is its child (F14). A session with any other peer is closed unused and the upgrade fails.

**M2. Admission refuses at once and changes no instance state.** `upms --config PATH upgrade` takes the runtime lock without waiting, then decides from the cluster's status, the configuration files and the last start's command line. It refuses before it opens a database session, starts a server, or writes anything except the lease file. The lease file and its directory are the host's coordination objects; any `upmsd` start creates them too. Refusals use §18's `unsupported_in_slice` with a reason, decided in this order:

| Reason | When |
|---|---|
| `instance_busy` | The runtime lock is held: by `upmsd`, a restore, another upgrade, or the server of an upgrade that ended and has not finished shutting down. |
| `cluster_status_unknown` | `pg_ctl status` exits other than 0 or 3, or does not answer within its bound. |
| `cluster_running` | A server is running. With the lock held, it cannot be an upgrade's (F12). The upgrade never stops it. |
| `synchronous_replica` | M9. |
| `configuration_unreadable` | `postgres -C` cannot read the configuration files, or the last start's command line cannot be interpreted where M9 needs it. |
| `socket_path` | The private socket's path would exceed the platform's Unix socket path limit. |

**M3. Launch, stop, cleanup and publication.**

- **Cluster directory.** The upgrade resolves `pg_data` once at admission, uses the resolved path from then on, and holds that directory open. It reads `postmaster.pid` only through the directory it holds, so a path that changes afterwards cannot show it another cluster's file.
- **Launch record.** Before anything else is created, the upgrade writes `upgrade-launch.json` in the instance's data directory, synced. The record names the attempt's private directory. It means "an upgrade began and has not published". It proves nothing about any server.
- **Start.** The upgrade creates the private directory and the `hba_file`, then starts the server. The server is up when `postmaster.pid` in the directory held open names the child's PID with status `ready`, within a bound. A server that started on another directory never satisfies this; the upgrade stops its child and fails.
- **Stop.** The upgrade sends its child the fast-shutdown signal and waits for it, within a bound. It signals nothing else, ever.
- **The stopped predicate.** One predicate decides every later step. A stop is **verified** when all three hold:
  1. the child has ended and been collected, with exit status 0 if it had become `ready` (if no child was ever created, nothing ran and there is nothing to stop);
  2. `postmaster.pid` is absent from the directory held open;
  3. `pg_ctl status` exits 3.

  Anything else is **unverified**.
- **Cleanup.** Only after a verified stop, the upgrade removes the private directory, syncs its parent, then removes the launch record and syncs. A removal that fails leaves the record in place, and the upgrade fails at stage `cleanup`.
- **Publication.** After migrating, the upgrade checks the registry on its server (`require_current`), stops the server, verifies the stop and cleans up. Only then does it report success.
- **Failure after admission.** The upgrade stops its child and cleans up if the stop is verified. It always reports the `stage` reached and `maintenance` = `stopped` or `unverified`. A typed refusal raised during the attempt (an unknown registry version, for example) keeps its own code and reason. Every other failure, including an I/O error during cleanup, is `schema_unsupported` with reason `upgrade_interrupted`.
- **An attempt left by an earlier process.** A later upgrade that holds the lock and finds status 3 knows that no process of the earlier attempt remains (F12). It removes the record and every private directory under the runtime directory (with the lock held, none is in use), and starts again. A stale `postmaster.pid` does not block it: PostgreSQL's own interlocks (F4) decide the next start.

**M4. A serving process is admitted on one server and uses no other.**

- **Admission** is unchanged from 0.2: `upmsd` and each `upms-worker` open a serving session first and check the registry on it (`migration_pending`, unknown version, or `registry_unreadable` by SQLSTATE 42501).
- **`upmsd` startup decides in this order**, before it starts or connects to anything:
  1. the runtime lock: held means `instance_running`, which covers a live upgrade and an ended one whose server is still shutting down;
  2. the launch record: present means `maintenance`. A record that cannot be read or parsed, or that is not a regular file, counts as present;
  3. the cluster's status: neither running nor stopped means `cluster_status_unknown`, and nothing is started or stopped;
  4. a server running on a socket other than its service socket means `maintenance`.
- **`upmsd` stays on its server** because every supported restart of the cluster takes its runtime lock. A restart by other means while `upmsd` runs is unsupported. If one happens, `upmsd` fences at its next check (M5). This is a stated limit, not a guarantee.
- **`upms-worker`** is unchanged: each database session it opens after admission is used only after its serving session has been found alive, checked after that session was opened.

**M5. Losing the serving session stops the process (fail-stop).**

- **States.** Unchanged from 0.3: `never_held`, `held`, `released`, `lost`. `lost` is sticky and sets the fence.
- **The fence applies first.** A *request* is a decoded frame with a well-formed ID. Once the fence is set, every request is answered `fenced` before any other check. The fence and the quiescing flag are read together under the admission lock, the fence first, so a request cannot get the quiescing answer after the fence was set. A frame that cannot be decoded, or whose ID is missing or malformed, cannot be answered: the connection closes, fenced or not, as before. A fenced greeting says `fenced` and the connection closes.
- **Three cuts for a release.** Committing a release record, authorizing its send, and writing it are separate steps (D4 §13.2). The loss acts on each:

| Loss occurs | Release record | Right | What crosses the boundary |
|---|---|---|---|
| before the release transaction's begin check | none | `held`, or none | nothing: `release_unavailable` |
| after that begin check, before `begin_send`'s begin check | commits or fails on its own session | `committed` if it commits | **nothing**: `begin_send` is refused, and the agent gets `release_unavailable` without content |
| after `begin_send`'s begin check | committed | `sending` if `begin_send` commits | if `begin_send` commits and its answer reaches the send owner, the send owner may write the result. `end_send` is then refused, so the right stays `sending` and counts as possibly sent |

  So a begun transaction may still commit, but **only a `sending` right lets content out**, and no right becomes `sending` by a transaction begun after the loss. A right left `sending` when the daemon exits is in the same state as after any other exit of `upmsd`; this contract adds no rule for it.
- **The same rule for every canonical transaction.** It checks the serving session as its first step. If that check passed before the loss, it commits or fails on its own session, which belongs to the admitted server (F5). If it comes after the loss, it is refused: `release_unavailable` to an agent session, `fenced` to any other client.
- **Typed answer on a live connection.** An admitted request whose database work fails because the serving session was lost is answered `release_unavailable` (agent session) or `fenced` (any other). The daemon gives that answer if the connection is still open when the request ends. The daemon's exit, or its closing of the connection, can come first; the client then sees the connection close and has no result. Only the absence of content is guaranteed in both cases.
- **Detection is liveness only.** A loss is noticed at the next request, transaction, job or watchdog poll. The watchdog polls about once a second; that is a cadence, not an exit deadline.
- **Exit.** The daemon exits with status 4 and a worker exits with status 4. A worker's `--once` run checks its serving session once more before it reports success (unchanged).

**M6. Checks that stay.** Unchanged from 0.2.

**M7. Durable states and recovery.** The evidence is the runtime lock, the cluster's status, the launch record and the registry.

| State | Evidence | `upmsd` (this build) | Rerunning the upgrade |
|---|---|---|---|
| **Published** | lock free; no record; registry complete | admitted (M4) | finds nothing to apply, checks, reports |
| **Not begun** | lock free; no record; registry incomplete | refuses: `migration_pending` | migrates, publishes |
| **Upgrade alive, or its server still shutting down** | lock held | refuses: `instance_running` | refuses: `instance_busy` |
| **Ended before publication** | lock free; record; status 3 | refuses: `maintenance` | removes the attempt's files, then resumes, rolls back (§5.4) or only checks, and publishes |
| **A foreign server runs** | lock free; status 0 | admitted only on the service socket and without a record; otherwise `maintenance` | refuses: `cluster_running` |
| **No run state** | lock free; status neither 0 nor 3 | refuses: `maintenance` with a record, otherwise `cluster_status_unknown` | refuses: `cluster_status_unknown` |

Every crash cut falls in one of these rows: before the record, after the record and before the private directory, between the fork and `postmaster.pid`, before `ready`, inside a migration, after the registry check, during the stop, and during cleanup. "Ended before publication" needs no finer division, because the rerun does the same in each case.

A build from before this contract refuses an incomplete or newer registry by its own §5.4 check, and finds the runtime lock held while a maintenance server lives.

**M8. Operator procedure.**

1. Stop `upmsd` (which stops the cluster it started) and every `upms-worker`. A worker built before this contract has no serving check, so the operator verifies that every such worker and its restart supervisor are stopped, and restarts only the selected build afterwards.
2. If the cluster still runs, stop it with `pg_ctl -D <pg_data> stop`.
3. Run `upms --config PATH upgrade`. After an interrupted run, run it again; `instance_busy` just after an interruption means the earlier server is still shutting down. On `maintenance` = `unverified`, inspect the cluster first.
4. Start `upmsd` and the workers.

While the maintenance server runs it admits no replication connection; physical backup pauses for the upgrade (unchanged).

**M9. Synchronous replication is excluded from this revision.**

- **What is excluded** is an instance whose *primary is configured to wait for a standby*, not every instance that has a replica. An asynchronous replica does not delay a commit and is not refused.
- **Admission** refuses `synchronous_replica` when `synchronous_standby_names` has a non-empty value in either place:
  1. the configuration files, included files and `postgresql.auto.conf` among them (F9);
  2. the command line of the cluster's last start (F15).

  The value is compared with the empty string exactly. Nothing is trimmed: a quoted name consisting of a space is not empty.
- **Through the migration** the setting is fixed empty on the maintenance server's command line (M1, F13), so a file changed after admission cannot make a migration wait for a standby that cannot connect.
- **Not detected:** a synchronous setting that only an earlier start's command line held, if the cluster has been started since without it. No supported command starts the service with that setting.

This revision does not specify what an upgrade's acknowledgement means under primary loss, or how a standby catches up before synchronized service resumes. Specifying them touches the accepted replica durability guarantee, which belongs to its upstream owner (owner decision 2).

## Other paths that migrate

Unchanged from 0.2: `upms init`, logical and physical restore, and archive test restores. They start a separate staged or new cluster.

## Delegated to D4 implementation

- Names and places of the launch record and the private directory.
- Time bounds for status, start and stop; the watchdog's period.
- The form of the serving-state machine and of the fence check.

## Not covered (stated limits)

- A database superuser, or any process running as the instance's operating-system user. Such a process can connect to the private socket, replace the lease file, or signal any of these processes.
- Platforms without the Linux facilities of F10 to F12. The slice is Linux-only.
- A process started by the maintenance server through a configured shell command (an archive command, for example) that outlives it would keep the runtime lock until it ends. The effect is a refusal, never an unsafe admission.
- A worker built before this contract left running across an upgrade (M8).
- A restart of the cluster by other means while `upmsd` or an upgrade runs (M4). PostgreSQL's own interlock still prevents two servers on one cluster.
- A cluster last started with an alternative configuration file on its command line.
- Synchronous replication (M9). Online migration. Processes on another host.
- A stalled (not dead) serving session: detection is by liveness only.

## Change map from 0.3

| 0.3 | 0.4 | Finding |
|---|---|---|
| Ownership inferred from the launch record and `postmaster.pid`; stop by data directory | The server is the upgrade's child, holds the runtime lock and dies with the upgrade; only the child is ever signalled; no other server is ever stopped | F-S16CM7-01 (Serious Challenge) |
| Exclusion read from the files only, with quotes and spaces trimmed | Files and the last start's command line, compared exactly; the setting fixed empty on the maintenance server | F-S16CM7-02 (Serious Challenge) |
| "Its reply is sent" for a release begun before the loss | Three cuts; content leaves only under a `sending` right, so a release whose `begin_send` comes after the loss is withheld | F-S16CM7-03 (Serious Challenge) |
| Stop accepted on partial evidence; cleanup on status 3 alone; removal errors ignored | One stopped predicate; cleanup errors keep the record and fail the upgrade; record written before the private directory exists | F-S16CM7-04 |
| Startup precedence unstated; unreadable record an I/O error; fence read before the admission lock | Startup order stated; an unreadable record counts as present; fence and quiescing read together; a request defined by its ID; the typed answer scoped to an open connection | F-S16CM7-05 |
| Migration connection names only the socket directory | Socket directory, port and empty address explicit; no environment or service defaults; peer process checked | F-S16CM7-06 |
| M7: seven rows called six states | Six rows by lock, status and record | F-S16CM7-04, -10 |

## Owner decisions

1. **Ratify 0.4 in place of 0.3** as an addition to D4 0.77 §5.4, after independent review.
2. **Scope of the replica exclusion (M9).** Proposed: refuse only synchronous replication, with the setting fixed through the migration. The alternative is to refuse every instance that has a replica. That is stricter, but an asynchronous standby cannot always be detected from the stopped primary.
3. **Pre-contract workers.** Proposed: stopped by procedure only (M8). Sol finds this reasonable for a supervised pilot. Unattended upgrades would need enforcement where workers connect to the database.

## Affected surface and acceptance

- **Code:** `cli.py` (admission, child server, stop, cleanup, sessions); `daemon.py` (startup order, fence read under the admission lock, record reading); `db/migrate.py` (session check hook). `owns_server`, `pg_stop_verified` and the PID fields of the launch record are removed.
- **Tests that must falsify it** (real PostgreSQL, real processes):
  - Every refusal of M2 leaves the registry, permissions, record and run state unchanged; a foreign server survives with a matching record, a mismatching record and no record.
  - The upgrade killed at each cut of M7: its server ends without help, the lock is refused until it has, `upmsd` refuses, and a rerun publishes. The lock stays held while one orphaned backend lives.
  - Two upgrades at once: the second is refused `instance_busy`, and the first publishes.
  - The stopped predicate: a child that does not stop in time, one that ends with a nonzero status, a PID file still present, a status other than 3, and a private directory that cannot be removed. Each keeps the record.
  - A nondefault port; `PGHOSTADDR`, `PGPORT`, `PGOPTIONS` and `PGSERVICE` set; a session whose peer is another server.
  - Synchronous replication in `postgresql.conf`, an included file, `postgresql.auto.conf`, a quoted space, and the last start's command line; the setting changed in a file during the migration.
  - The three release cuts through the real MCP adapter, observing the bytes written and the durable right.
  - Both typed answers across a live socket after the real server has stopped.
- **Evidence specification:** C-5.4 gains clauses for M1 to M5, M7 and M9.
- **Retained records:** none material. The launch record is transient upgrade state, removed on publication.

Reopen this contract if online migration is wanted, if synchronous replicas must be upgradable (M9), if the slice must run where F10 to F12 do not hold, or if a service process must reach the cluster other than through the instance's own Unix socket.
