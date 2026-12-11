# UPMS Slice 1a-core: migration and serving contract, proposal 0.1

11 December 2026 · drafted by Claude (AI, Opus 5.5) for the product owner · **proposal, not authority**: it binds nothing until the owner ratifies it after independent review. Governing protocol SSDP 7.2.1.

## Why this exists

D4 0.77 §5.4 makes every schema version `READ`, `MIGRATE` or `REJECT`, makes migrations batch-transactional and resumable, and forbids reading an unknown version with defaults. Core 6.34 §9.6 adds staged validation, atomic publication and interruption recovery. Neither says **when** a migration may run against a database that an instance serves, what a refusal looks like, or what a serving process does when it can no longer prove that no migration is running. Sol's repair-round review (`UPMS_Slice_1a_Core_Increment_16c_Repair_Round_Sol_Review.md`, F-S16CM4-01 and -02) showed that the implementation's own rule, a migration lock held shared by `upmsd`, cannot carry that weight:

- the lock lives on one guard session, so it can end while the process's other sessions still run reads, releases and commits (F-S16CM4-01);
- `upms-worker` connects to PostgreSQL directly under its own role (D4 §3.1, §3.2), so a lock held only by `upmsd` never covered worker writes;
- a migrator that loses a race can wait indefinitely behind a newly started server (F-S16CM4-02);
- a daemon built before the shared-lock rule takes no lock at all.

Sol raised no Serious Challenge: §5.4 and §9.6 are coherent and leave this choice to D4. The owner asked to settle the operator contract before the next repair round.

## Where migrations run today

No operator command migrates an existing instance. `migrate.migrate` runs in four places, none with a serving process on the target: `upms init` (its own PostgreSQL, stopped afterwards), restore load (under the runtime lock that already refuses a running instance, D4 §14), physical restore (a staged cluster) and the archive scratch database. Upgrading an instance in place happens only in tests, by calling the migration code directly as the bootstrap superuser. So the contract below mostly writes down what the product already assumes, and closes the two paths that are open: a live instance, and an in-place upgrade.

## Proposed contract (addition to D4 §5.4)

**M1. Migration is offline.** A schema migration of an existing database runs only while no service-role session (`upms_core`, `upms_worker`) is connected to that database, and no such session can start until the migration has ended (completed, or stopped and recorded as interrupted). It runs as the bootstrap superuser over peer authentication (D4 §3.2), as `upms init` does.

**M2. A migration refuses at once.** A migration that cannot establish M1 when it starts refuses immediately with a typed refusal from §18's closed set, naming the reason (another migration; a serving or starting process; service sessions still connected). It writes nothing and waits on nothing. Two migrations never both run; the later one refuses. There is no blocking fallback.

**M3. A process serves only after admission.** `upmsd` and every `upms-worker` take their migration guard before opening any other database session, then check that the registry is this code's (every applied version known, none pending or running). Otherwise they refuse to start with `schema_unsupported` and a reason (`migration_running`, `migration_pending`, or the unknown version), as `upmsd` does now.

**M4. Losing the guard stops the process (fail-stop).** A process that finds its guard gone answers every later request and commit with `fenced`, never takes the guard again, closes its database sessions, and exits with a distinct status. A restart is a new process and passes M3 again. A process never clears its own fence: in particular, a restore's reopening within the same process is allowed only while the guard is intact.

**M5. Checks that stay.** The per-request registry check at admission (F-S16CM2-06, X10) and a logged entry's recheck in its authorization phase, where a registry lost after the durable append becomes a typed void receipt (I-3), both stay. Under M1 they can fire only on a registry change made outside this contract; they are kept as cheap defence in depth (about 0.1 ms per request on the development machine).

**M6. Operator procedure.** To upgrade: stop `upmsd`, every `upms-worker` and `upms-backup`; run the upgrade step; start again. A start that finds a pending or interrupted migration refuses and names it; the operator reruns the upgrade step, which resumes or rolls back (§5.4).

**Why this makes the exclusion sound.** Under M1 the migrator does not trust any lock held by a serving process; it checks that the processes' sessions are gone. A process that has lost its guard but still holds connections keeps the migrator out until those connections end, which M4 makes happen. A daemon built before this rule, or a worker, is excluded the same way, because it shows up as a service-role session. That ties the exclusion to the lifetime of real database work, which is the repair F-S16CM4-01 asks for, and M2 removes the indefinite wait of F-S16CM4-02.

## Delegated to D4 implementation

- How M1 keeps new service sessions out for the migration's duration: every service connection takes the guard first, or the migrator closes the database to the service roles (for example revoking their `CONNECT` until it ends; a migration interrupted in that state then also keeps the instance closed until the upgrade step is rerun). Either must hold across a migrator crash. Only the second also keeps out a process that does not follow M3 (a build from before this contract) if it connects after the migrator's check; with the first, such a build is excluded only when it is already connected at the check.
- The guard's form (the existing advisory lock is enough once M1 does not depend on it alone), how quickly a lost guard is noticed (on the next request or commit, or by a watchdog), and the exit status value.
- The refusal reasons' spelling within §18's existing codes. Proposed: `unsupported_in_slice` with `migration_running`, `instance_serving` or `service_sessions`, so §18's closed set is unchanged.

## Not covered (stated limits)

- Writes made outside this contract by a database superuser, a different database or cluster, or a client that bypasses the service roles.
- Online migration while serving (drain-and-migrate). Not needed for the pilot; it would reopen this contract.
- A guarantee about replies already committed when the guard was lost: they were produced before any migration could start (M1), so sending them is allowed.

## Owner decisions

1. **Adopt M1 to M6** as an addition to D4 0.77 §5.4 (recommended). Alternatives: online migration with drain (larger, not needed for the pilot), or keep the current lock-only rule and carry F-S16CM4-01 and -02 as recorded limits.
2. **Add an operator upgrade step** (`upms upgrade --config <path>`: M2's checks, then the migration as the bootstrap superuser, then its report) in this slice (recommended). Without it an existing instance can move to new code only by archive and restore. Like `upms init`, it connects as the bootstrap superuser; the structural rule that `upms` holds no service credentials is unchanged.
3. **Review route**: one Sol pass over this contract and its implementation together, after the repair round (recommended, to conserve Codex), or a Sol pass on the contract alone first.

## Affected surface and acceptance

- **Code**: `db/migrate.py` (M1, M2), `daemon.py` and `worker.py` (M3, M4; shutdown and the restore reopen), `cli.py` (the upgrade step, if adopted). The per-request and authorization-phase checks (M5) are unchanged.
- **Tests that must falsify it** (real PostgreSQL): a migrator refused, immediately and without writes, by a serving `upmsd`, by a lone worker, by a process whose guard was terminated while its other sessions remain, by a lock-less service session, and by a second migrator, including the three-party race Sol staged (M1, M2); a start and a worker refused during a migration and after an interrupted one (M3); a process that loses its guard fences, closes its sessions and exits, and a restart passes admission (M4); X10, V54 and both typed-void tests still pass (M5); the upgrade step end to end on the upgrade matrix's histories (decision 2).
- **Evidence specification**: C-5.4 gains clauses for M1 to M4; T16(a) and V-54 unchanged.
- **Retained records**: none material. The contract adds refusals and process exits, which appear in the daemon log and the CLI's output; no new canonical or retained record.

Reopen this contract if online migration is wanted, if a process other than these service roles needs database access, or if PostgreSQL's session or locking semantics this relies on change.
