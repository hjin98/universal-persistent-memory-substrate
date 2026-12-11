"""Schema versions and migrations (D4 0.36 §5.4).

The database schema has a version; this code knows versions 1..``CODE_VERSION``.
A database at an unknown (newer) version is rejected with ``schema_unsupported``,
never read with defaults. A database at an older version is migrated.

Each migration is recorded in ``upms_migration.record`` with the SHA-256 of its
definition, so a changed migration file is detected rather than silently
trusted. Two kinds exist:

* ``ddl``: one SQL file applied in a single transaction together with its
  record row. If it requires autocommit maintenance, the record remains
  running until that repeatable maintenance succeeds.
* ``batched``: a function applied batch by batch, each batch in its own
  transaction together with the cursor it reached. An interruption leaves the
  record ``running`` at the last committed cursor; the next run resumes from
  there. Batched migrations must only add or transform; rollback of a batched
  migration is a new forward migration, so no restriction, tombstone, barrier
  or history row is dropped and no erased byte is restored (T16 part a).

Migrations run offline (the migration and serving contract, proposal 0.1, M1 to M6;
F-S16CM3-01, F-S16CM4-01 and -02): as the cluster's bootstrap superuser, only while no
service-role session (``upms_core``, ``upms_worker``, ``upms_backup``) is connected to the database, and with
the database closed to those roles until the migration ends. A migration

* takes the migration lock exclusively or refuses at once: ``instance_serving`` while a serving
  process holds it shared, ``migration_running`` otherwise (M2; it never waits);
* revokes ``CONNECT`` on the database from ``PUBLIC`` and the service roles, then refuses with
  ``service_sessions`` (granting ``CONNECT`` back) if any service-role session is still connected
  (M1). A process that lost its lock but still holds sessions, a worker, or a build from before
  this contract is excluded the same way, because each shows up as a service-role session;
* grants ``CONNECT`` to the service roles again when it ends, completed or failed. A migrator that
  crashes leaves the database closed to them and its record ``running``; the instance stays
  closed until the upgrade step is rerun, which resumes or rolls back (D4 §5.4).

Serving processes (``upmsd`` and every ``upms-worker``) take the lock shared on a dedicated
session (``serve``) before any other database session and check the registry under it (M3). A
process that finds that session gone answers ``fenced``, never takes the lock again, and exits
(M4). Not covered: a connection whose ``CONNECT`` check precedes the revoke but which registers in
``pg_stat_activity`` only after the scan, and writes by a superuser or outside the service roles.
"""
from __future__ import annotations

import functools
import hashlib
from dataclasses import dataclass, field
from importlib import resources
from typing import Callable

import psycopg
import psycopg.sql
from psycopg.types.json import Jsonb

from ..errors import UpmsError

# A batched step: (connection, cursor or None) -> new cursor, or None when done.
BatchFn = Callable[[psycopg.Connection, object], object]


@dataclass(frozen=True)
class Migration:
    version: int
    name: str
    kind: str                       # "ddl" or "batched"
    sql_file: str | None = None
    batch: BatchFn | None = None
    batch_identity: str | None = None  # stable text hashed in place of SQL for batched steps
    maintenance_sql: str | None = None
    maintenance_guard: str | None = None
    maintenance_on_upgrade_only: bool = False

    def definition(self) -> bytes:
        if self.kind == "ddl":
            return resources.files("upms.db").joinpath("migrations", self.sql_file).read_bytes()
        return (self.batch_identity or "").encode("utf-8")

    def digest(self) -> str:
        return _digest(self)


@functools.cache
def _digest(m: Migration) -> str:
    """A step's registry digest; its definition is fixed for the life of the process, and every
    request rechecks the registry (daemon.Connection.handle)."""
    definition = m.definition()
    if m.maintenance_sql is not None:
        maintenance = (m.maintenance_sql, m.maintenance_guard or "", str(m.maintenance_on_upgrade_only))
        definition += ("\0" + "\0".join(maintenance)).encode("utf-8")
    return hashlib.sha256(definition).hexdigest()


_CATALOGUE_REWRITE_READY = """
SELECT NOT EXISTS (SELECT 1 FROM pg_stat_activity WHERE datname = current_database()
                   AND pid <> pg_backend_pid() AND (backend_xid IS NOT NULL OR backend_xmin IS NOT NULL))
   AND NOT EXISTS (SELECT 1 FROM pg_replication_slots
                   WHERE (xmin IS NOT NULL OR catalog_xmin IS NOT NULL)
                     AND (database IS NULL OR database = current_database()))
   AND NOT EXISTS (SELECT 1 FROM pg_prepared_xacts WHERE database = current_database())
"""
PHYSICAL_CUSTODY_SCHEMA = 32
ANALYSIS_GENERATION_SCHEMA = 36
HUB_CUSTODY_SCHEMA = 40

MIGRATIONS: tuple[Migration, ...] = (
    Migration(1, "canonical", "ddl", sql_file="0001_canonical.sql"),
    Migration(2, "backup", "ddl", sql_file="0002_backup.sql"),
    Migration(3, "restore", "ddl", sql_file="0003_restore.sql"),
    Migration(4, "credentials", "ddl", sql_file="0004_credentials.sql"),
    Migration(5, "scope_keys", "ddl", sql_file="0005_scope_keys.sql"),
    Migration(6, "instance_config", "ddl", sql_file="0006_instance_config.sql"),
    Migration(7, "release_accounting", "ddl", sql_file="0007_release_accounting.sql"),
    Migration(8, "lexical", "ddl", sql_file="0008_lexical.sql"),
    Migration(9, "rendering_e2", "ddl", sql_file="0009_rendering_e2.sql"),
    Migration(10, "rendering_extent", "ddl", sql_file="0010_rendering_extent.sql"),
    Migration(11, "session_capture", "ddl", sql_file="0011_session_capture.sql"),
    Migration(12, "coordination_overview", "ddl", sql_file="0012_coordination_overview.sql"),
    Migration(13, "overview_as_of", "ddl", sql_file="0013_overview_as_of.sql"),
    Migration(14, "lifecycle", "ddl", sql_file="0014_lifecycle.sql"),
    Migration(15, "lifecycle_quota", "ddl", sql_file="0015_lifecycle_quota.sql"),
    Migration(16, "deletion", "ddl", sql_file="0016_deletion.sql"),
    Migration(17, "deletion_review", "ddl", sql_file="0017_deletion_review.sql"),
    Migration(18, "replica_resync", "ddl", sql_file="0018_replica_resync.sql"),
    Migration(19, "restore_assembly", "ddl", sql_file="0019_restore_assembly.sql"),
    Migration(20, "similarity", "ddl", sql_file="0020_similarity.sql"),
    Migration(21, "embedding_coverage", "ddl", sql_file="0021_embedding_coverage.sql"),
    Migration(22, "label_outcomes", "ddl", sql_file="0022_label_outcomes.sql"),
    Migration(23, "structure_size", "ddl", sql_file="0023_structure_size.sql"),
    Migration(24, "preview_release", "ddl", sql_file="0024_preview_release.sql"),
    Migration(25, "retrieval_escalation", "ddl", sql_file="0025_retrieval_escalation.sql"),
    Migration(26, "index_batch", "ddl", sql_file="0026_index_batch.sql"),
    Migration(30, "wrapped_key_custody", "ddl", sql_file="0030_wrapped_key_custody.sql"),
    Migration(31, "purge_work", "ddl", sql_file="0031_purge_work.sql"),
    Migration(PHYSICAL_CUSTODY_SCHEMA, "physical_custody", "ddl", sql_file="0032_physical_custody.sql",
              maintenance_sql="VACUUM (FULL) pg_catalog.pg_statistic", maintenance_guard=_CATALOGUE_REWRITE_READY,
              maintenance_on_upgrade_only=True),
    Migration(33, "release_spans", "ddl", sql_file="0033_release_spans.sql"),
    Migration(ANALYSIS_GENERATION_SCHEMA, "analysis_generation", "ddl", sql_file="0036_analysis_generation.sql"),
    Migration(38, "contract_guards", "ddl", sql_file="0038_contract_guards.sql"),
    Migration(39, "index_rotation", "ddl", sql_file="0039_index_rotation.sql"),
    Migration(HUB_CUSTODY_SCHEMA, "hub_custody", "ddl", sql_file="0040_hub_custody.sql",
              maintenance_sql="VACUUM (FULL) pg_catalog.pg_statistic", maintenance_guard=_CATALOGUE_REWRITE_READY,
              maintenance_on_upgrade_only=True),
    Migration(41, "unknown_observed_time", "ddl", sql_file="0041_unknown_observed_time.sql"),
    Migration(43, "observed_time_precision", "ddl", sql_file="0043_observed_time_precision.sql"),
    Migration(44, "manifest_exclusions", "ddl", sql_file="0044_manifest_exclusions.sql"),
    Migration(45, "worker_registry", "ddl", sql_file="0045_worker_registry.sql"),
)
CODE_VERSION = MIGRATIONS[-1].version

_LOCK_KEY = 0x55504D53_4D494752  # "UPMSMIGR"
SERVICE_ROLES = ("upms_core", "upms_worker", "upms_backup")

_BOOTSTRAP = """
CREATE SCHEMA IF NOT EXISTS upms_migration;
REVOKE ALL ON SCHEMA upms_migration FROM PUBLIC;
CREATE TABLE IF NOT EXISTS upms_migration.record (
  version      integer PRIMARY KEY,
  name         text NOT NULL,
  digest       text NOT NULL,
  state        text NOT NULL CHECK (state IN ('running', 'applied')),
  cursor       jsonb,
  started_at   timestamptz NOT NULL DEFAULT clock_timestamp(),
  finished_at  timestamptz
);
"""


@dataclass
class Report:
    applied: list[int] = field(default_factory=list)
    resumed: list[int] = field(default_factory=list)
    version: int = 0


def _recorded(conn: psycopg.Connection) -> dict[int, tuple[str, str, object]]:
    exists = conn.execute(
        "SELECT to_regclass('upms_migration.record') IS NOT NULL").fetchone()[0]
    if not exists:
        return {}
    rows = conn.execute("SELECT version, digest, state, cursor FROM upms_migration.record").fetchall()
    return {v: (d, s, c) for v, d, s, c in rows}


def _check_known(recorded: dict, migrations: tuple[Migration, ...]) -> None:
    known = {m.version: m for m in migrations}
    for version, (digest, _state, _cursor) in recorded.items():
        m = known.get(version)
        if m is None:
            raise UpmsError("schema_unsupported", schema_version=version,
                            code_version=migrations[-1].version)
        if m.digest() != digest:
            raise UpmsError("schema_unsupported", schema_version=version,
                            reason="migration_definition_changed")


def current_version(conn: psycopg.Connection,
                    migrations: tuple[Migration, ...] = MIGRATIONS) -> int:
    """The applied schema version, after checking every recorded step is known and unchanged."""
    recorded = _recorded(conn)
    _check_known(recorded, migrations)
    applied = [v for v, (_d, s, _c) in recorded.items() if s == "applied"]
    return max(applied, default=0)


def require_current(conn: psycopg.Connection,
                    migrations: tuple[Migration, ...] = MIGRATIONS) -> None:
    """Refuse to serve unless the database is exactly at this code's version (upmsd start).

    Every registered step must be applied, not only the last: a database that recorded a later
    step without an earlier one (a branch registry lacking a step another branch added) is not at
    this version. Its reported version is the last step before the first one missing."""
    recorded = _recorded(conn)
    _check_known(recorded, migrations)
    version = 0
    for m in migrations:
        if recorded.get(m.version, (None, None, None))[1] != "applied":
            raise UpmsError("schema_unsupported", schema_version=version,
                            code_version=migrations[-1].version, reason="migration_pending")
        version = m.version


def _lock_holders(conn: psycopg.Connection, mode: str) -> int:
    """Sessions of this database holding the migration lock in ``mode``."""
    return conn.execute(
        "SELECT count(*) FROM pg_locks WHERE locktype = 'advisory' AND granted AND mode = %s"
        " AND database = (SELECT oid FROM pg_database WHERE datname = current_database())"
        " AND objsubid = 1 AND ((classid::bigint << 32) | objid::bigint) = %s",
        (mode, _LOCK_KEY)).fetchone()[0]


def serve(conninfo: str) -> psycopg.Connection:
    """A serving session: the migration lock held shared, then the registry checked under it.

    The caller keeps the returned connection open for as long as it serves and closes it to stop.
    A migration in progress, or one that crashed and left the database closed to the service
    roles, refuses the start (``migration_running``; M3); an incompatible registry refuses it as
    ``require_current`` does."""
    try:
        conn = psycopg.connect(conninfo, autocommit=True)
    except psycopg.OperationalError as error:
        if "permission denied for database" not in str(error):
            raise
        raise UpmsError("schema_unsupported", reason="migration_running") from None
    try:
        if not conn.execute("SELECT pg_try_advisory_lock_shared(%s)", (_LOCK_KEY,)).fetchone()[0]:
            raise UpmsError("schema_unsupported", reason="migration_running")
        require_current(conn)
    except BaseException:
        conn.close()
        raise
    return conn


def migrate(conninfo: str, migrations: tuple[Migration, ...] = MIGRATIONS, *, hook=None) -> Report:
    """Apply every pending migration in order; resume an interrupted batched one."""
    with psycopg.connect(conninfo, autocommit=True) as conn:
        return migrate_connection(conn, migrations, hook=hook)


def _service_sessions(conn: psycopg.Connection) -> int:
    """Service-role sessions connected to this database, other than this one (M1)."""
    return conn.execute(
        "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database()"
        " AND usename = ANY(%s) AND pid <> pg_backend_pid()", (list(SERVICE_ROLES),)).fetchone()[0]


def _connect_grant(conn: psycopg.Connection, grant: bool) -> None:
    """Open (``grant``) or close the database to the service roles that exist (M1).

    ``PUBLIC`` never gets ``CONNECT`` back: after the first migration only the service roles and
    superusers may connect."""
    roles = [r for (r,) in conn.execute("SELECT rolname FROM pg_roles WHERE rolname = ANY(%s)",
                                        (list(SERVICE_ROLES),))]
    db = psycopg.sql.Identifier(conn.info.dbname)
    if grant:
        if roles:
            conn.execute(psycopg.sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(
                db, psycopg.sql.SQL(", ").join(map(psycopg.sql.Identifier, roles))))
        return
    conn.execute(psycopg.sql.SQL("REVOKE CONNECT ON DATABASE {} FROM {}").format(
        db, psycopg.sql.SQL(", ").join([psycopg.sql.SQL("PUBLIC"), *map(psycopg.sql.Identifier, roles)])))


def migrate_connection(conn: psycopg.Connection, migrations: tuple[Migration, ...] = MIGRATIONS, *, hook=None) -> Report:
    """Apply migrations on the caller's writable, autocommit admin connection, offline (M1, M2)."""
    report = Report()
    if not conn.execute("SELECT pg_try_advisory_lock(%s)", (_LOCK_KEY,)).fetchone()[0]:
        # Never wait (M2): a serving process holds the lock shared, or another migration holds it.
        reason = "instance_serving" if _lock_holders(conn, "ShareLock") else "migration_running"
        raise UpmsError("unsupported_in_slice", reason=reason)
    try:
        _connect_grant(conn, False)
        if _service_sessions(conn):
            raise UpmsError("unsupported_in_slice", reason="service_sessions")
    except BaseException:
        try:
            _connect_grant(conn, True)
        finally:
            conn.execute("SELECT pg_advisory_unlock(%s)", (_LOCK_KEY,))
        raise
    try:
        with conn.transaction():
            conn.execute(_BOOTSTRAP)
        recorded = _recorded(conn)
        _check_known(recorded, migrations)
        for m in migrations:
            state = recorded.get(m.version)
            if state and state[1] == "applied":
                continue
            if m.kind == "ddl":
                maintain = m.maintenance_sql is not None and (bool(recorded) or not m.maintenance_on_upgrade_only)
                if state is None:
                    with conn.transaction():
                        try:
                            conn.execute(m.definition().decode("utf-8"))
                        except psycopg.errors.CheckViolation as error:
                            constraint = error.diag.constraint_name
                            if m.version != 43 or constraint != "event_observed_time_precision":
                                raise
                            raise UpmsError("schema_unsupported", reason="observed_precision",
                                            migration_version=m.version, constraint=constraint) from None
                        if hook is not None:
                            hook("migration.mid_batch")
                        conn.execute(
                            "INSERT INTO upms_migration.record (version, name, digest, state, finished_at)"
                            " VALUES (%s, %s, %s, %s, CASE WHEN %s THEN clock_timestamp() END)",
                            (m.version, m.name, m.digest(),
                             "running" if maintain else "applied", not maintain))
                else:
                    report.resumed.append(m.version)
                if maintain:
                    if m.maintenance_guard is not None and not conn.execute(m.maintenance_guard).fetchone()[0]:
                        raise UpmsError("schema_unsupported", schema_version=m.version, reason="migration_snapshot_active")
                    conn.execute(m.maintenance_sql)
                    conn.execute("UPDATE upms_migration.record SET state = 'applied',"
                                 " finished_at = clock_timestamp() WHERE version = %s", (m.version,))
                report.applied.append(m.version)
            elif m.kind == "batched":
                cursor = None
                if state is None:
                    with conn.transaction():
                        conn.execute(
                            "INSERT INTO upms_migration.record (version, name, digest, state)"
                            " VALUES (%s, %s, %s, 'running')",
                            (m.version, m.name, m.digest()))
                else:
                    cursor = state[2]
                    report.resumed.append(m.version)
                while True:
                    with conn.transaction():
                        nxt = m.batch(conn, cursor)
                        if hook is not None:
                            hook("migration.mid_batch")
                        if nxt is None:
                            conn.execute(
                                "UPDATE upms_migration.record SET state = 'applied', cursor = NULL,"
                                " finished_at = clock_timestamp() WHERE version = %s",
                                (m.version,))
                        else:
                            conn.execute(
                                "UPDATE upms_migration.record SET cursor = %s WHERE version = %s",
                                (Jsonb(nxt), m.version))
                    if nxt is None:
                        break
                    cursor = nxt
                report.applied.append(m.version)
            else:
                raise ValueError(f"unknown migration kind {m.kind!r}")
        report.version = current_version(conn, migrations)
    finally:
        try:
            _connect_grant(conn, True)
        finally:
            conn.execute("SELECT pg_advisory_unlock(%s)", (_LOCK_KEY,))
    return report
