"""Schema versions and migrations (D4 0.86 §5.4).

The database schema has a version; this code knows versions 1..``CODE_VERSION``.
``admission`` is that section's table: it says for a recorded set of steps whether a start, an
upgrade or a restore may use it. An unknown step is rejected, never read with defaults.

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

An existing instance is migrated offline and in one transaction by ``upms upgrade`` (``upgrade.py``,
``upgrade_in_place.py``), which calls ``migrate_connection`` inside its own transaction. This module
checks nothing about other sessions: ``migrate`` refuses at once only when another migration holds the
migration lock (``migration_running``; it never waits), and its callers (the upgrade, ``upms init``,
restore's staged clusters, an archive test's scratch database) own the isolation.

Serving processes (``upmsd`` and every ``upms-worker``) open a serving session (``serve``) before any
other database session and check the registry on it (M4). A role that cannot read the registry (a
worker on a schema before migration 45) is refused as ``registry_unreadable``, recognised by its
SQLSTATE. A process that finds its serving session gone is fenced for good and exits (M5).
"""
from __future__ import annotations

import functools
import hashlib
import itertools
import os
import sys
from contextlib import nullcontext
from dataclasses import dataclass, field
from importlib import resources
from typing import Callable

import psycopg
from psycopg.types.json import Jsonb

from ..errors import UpmsError
from .serving import ServingDSN, connect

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
RESTORE_STATE_SCHEMA = 3
PHYSICAL_CUSTODY_SCHEMA = 32
ANALYSIS_GENERATION_SCHEMA = 36
HUB_CUSTODY_SCHEMA = 40

MIGRATIONS: tuple[Migration, ...] = (
    Migration(1, "canonical", "ddl", sql_file="0001_canonical.sql"),
    Migration(2, "backup", "ddl", sql_file="0002_backup.sql"),
    Migration(RESTORE_STATE_SCHEMA, "restore", "ddl", sql_file="0003_restore.sql"),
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
    Migration(46, "secondary_proof", "ddl", sql_file="0046_secondary_proof.sql"),
    Migration(47, "archive_custody", "ddl", sql_file="0047_archive_custody.sql"),
    Migration(48, "archive_looks", "ddl", sql_file="0048_archive_looks.sql"),
    Migration(49, "opening", "ddl", sql_file="0049_opening.sql"),
    Migration(50, "secondary_custody", "ddl", sql_file="0050_secondary_custody.sql"),
    Migration(51, "checkpoint_part", "ddl", sql_file="0051_checkpoint_part.sql"),
)
CODE_VERSION = MIGRATIONS[-1].version

# Reviewed with each step (§5.4 point 2): plain SQL that needs no work outside the transaction, leaves no
# effect after a rollback, moves no sequence and changes no existing row outside ``serving``. The value is
# the step's digest, so a changed step is undeclared. Only a step that an admitted upgrade can lack is here.
ONE_TRANSACTION = {
    41: "ec5c95af2906dd2e48c2767c8728141b576d8211ea8e690f7eee515fa4aab952",
    43: "881daa2fd41a71e9a3ec4a332a18d02d61b6ca53c29bc266eadb5aa6582646c5",
    44: "a74f54167b18e3969822ccc490543372692b96fd35e40246517c95e5c5759679",
    45: "4dcf7355c6662168a0b040ca9db62a8ba90e87bec8df1069ed0c53e7694d65b2",
    46: "f4c1c2bf0fa598300d93c6234f8bc5e973a57a235e3bc78b627d41f8959c2c60",
    47: "b0deb10e7b0343e82efb9e87ce330aa31cbfcba18985c3db19967e311d95afaf",
    48: "3cea9af1dde157529ff46136e73a1b2ae76fd1f8e1a9188ae41e9750aebf89cb",
    49: "fd02e8b816d2de4cc215138e5bd04db4939dbc0e465f787ef66953492c21fef0",
    50: "0b6668d40d14c18a1141204b162519eef4b4c59042fe34d4ba47ea646f354a0b",
    51: "eafc46dccaa13151c088f4ceb459f7c3458c9b8e06805f665fc4b7bea1d5ea06",
}

READ, MIGRATE, REJECT = "READ", "MIGRATE", "REJECT"
_BASE = frozenset(m.version for m in MIGRATIONS if m.version <= HUB_CUSTODY_SCHEMA)
# Registries admitted to migration planning: through 40 with any subset of 41, 43 and 44,
# or a complete predecessor registry from 45 onward. The offline plan also checks ONE_TRANSACTION.
UPGRADE_FROM = (frozenset(_BASE | set(extra) for n in range(4) for extra in itertools.combinations((41, 43, 44), n))
                | {frozenset(m.version for m in MIGRATIONS if m.version <= end) for end in range(45, CODE_VERSION)})

_LOCK_KEY = 0x55504D53_4D494752  # "UPMSMIGR"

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
    state: str = ""                     # what ``upms upgrade`` did; empty for a plain migration


def step_list(value: object) -> dict[int, str]:
    """The steps that a mark or an archive's manifest lists: pairs of a version and a digest in ascending
    order, so none is there twice. Anything else is a ``ValueError``; no reader makes a dictionary of the
    list before this check."""
    if (not isinstance(value, list) or not value
            or any(not isinstance(pair, (list, tuple)) or [type(item) for item in pair] != [int, str] for pair in value)
            or any(first >= second for (first, _), (second, _) in itertools.pairwise([[0, ""], *value]))):
        raise ValueError("not a list of steps")
    return {version: digest for version, digest in value}


def _recorded(conn: psycopg.Connection) -> dict[int, tuple[str, str, object, str]]:
    exists = conn.execute(
        "SELECT to_regclass('upms_migration.record') IS NOT NULL").fetchone()[0]
    if not exists:
        return {}
    rows = conn.execute("SELECT version, digest, state, cursor, name FROM upms_migration.record").fetchall()
    recorded = {version: step for version, *step in rows}
    if len(recorded) != len(rows):
        raise UpmsError("schema_unsupported", reason="step_recorded_twice")
    return {version: tuple(step) for version, step in recorded.items()}


def _steps(migrations: tuple[Migration, ...] | None) -> tuple[Migration, ...]:
    return MIGRATIONS if migrations is None else migrations


def changed(migration: Migration, step: tuple) -> bool:
    """Whether a recorded step, as ``admission`` takes it, is not this one: another text or another name."""
    return step[0] != migration.digest() or len(step) == 4 and step[3] != migration.name


def admission(recorded: dict, action: str, migrations: tuple[Migration, ...] | None = None) -> str:
    """The table of D4 §5.4 for ``start``, ``upgrade`` or ``restore``; the first row that fits decides.

    ``recorded`` maps each recorded step to its digest and state, and for a registry (``_recorded``) to its
    cursor and name. An archive records the digests of applied steps only."""
    known = {m.version: m for m in _steps(migrations)}
    if not recorded or any(version not in known or changed(known[version], step) or step[1] != "applied"
                           for version, step in recorded.items()):
        return REJECT
    steps = frozenset(recorded)
    if steps == frozenset(known):
        return READ
    if action != "start" and steps in UPGRADE_FROM:
        return MIGRATE
    top = max(steps)
    if action == "restore" and top < HUB_CUSTODY_SCHEMA and steps == {v for v in known if v <= top}:
        return MIGRATE
    return REJECT


def _check_known(recorded: dict, migrations: tuple[Migration, ...]) -> None:
    known = {m.version: m for m in migrations}
    for version, step in recorded.items():
        m = known.get(version)
        if m is None:
            raise UpmsError("schema_unsupported", schema_version=version,
                            code_version=migrations[-1].version)
        if changed(m, step):
            raise UpmsError("schema_unsupported", schema_version=version,
                            reason="migration_definition_changed")


def current_version(conn: psycopg.Connection,
                    migrations: tuple[Migration, ...] | None = None) -> int:
    """The applied schema version, after checking every recorded step is known and unchanged."""
    recorded = _recorded(conn)
    _check_known(recorded, _steps(migrations))
    applied = [v for v, step in recorded.items() if step[1] == "applied"]
    return max(applied, default=0)


def require_current(conn: psycopg.Connection,
                    migrations: tuple[Migration, ...] | None = None) -> None:
    """Refuse to serve unless the database is exactly at this code's version (upmsd start).

    Every registered step must be applied, not only the last: a database that recorded a later
    step without an earlier one (a branch registry lacking a step another branch added) is not at
    this version. Its reported version is the last step before the first one missing. A registry
    that the session may not or cannot read is refused as ``registry_unreadable``."""
    migrations = _steps(migrations)
    try:
        recorded = _recorded(conn)
    except psycopg.Error:
        if conn.closed:
            raise                                       # the session is lost; that says nothing of the registry
        raise UpmsError("schema_unsupported", reason="registry_unreadable") from None
    if admission(recorded, "start", migrations) == READ:
        return
    _check_known(recorded, migrations)
    version = 0
    for m in migrations:
        if recorded.get(m.version, (None, None, None))[1] != "applied":
            raise UpmsError("schema_unsupported", schema_version=version,
                            code_version=migrations[-1].version, reason="migration_pending")
        version = m.version


def on_cluster(conn: psycopg.Connection, pg_data: str) -> bool:
    """Whether a session is on the cluster in the data directory ``pg_data`` (§5.4 Serving). The system
    identifier is the first field of its control file."""
    try:
        with open(os.path.join(pg_data, "global", "pg_control"), "rb") as control:
            identifier = int.from_bytes(control.read(8), sys.byteorder)
    except OSError:
        return False
    found, = conn.execute("SELECT system_identifier FROM pg_catalog.pg_control_system()").fetchone()
    return found % (1 << 64) == identifier


def serve(conninfo: str, own=None) -> psycopg.Connection:
    """A registry session (§5.4 Serving), with the registry checked on it.

    The caller keeps the returned connection open for as long as it serves and closes it to stop;
    its loss fences the caller (M5). An incompatible registry refuses the start as
    ``require_current`` does. ``own`` tells from the session whether it is on the caller's instance."""
    conn = connect(ServingDSN(conninfo, nullcontext), autocommit=True)
    try:
        require_current(conn)
        if own is not None and not own(conn):
            raise UpmsError("schema_unsupported", reason="another_instance")
    except BaseException:
        conn.close()
        raise
    return conn


def migrate(conninfo: str, migrations: tuple[Migration, ...] | None = None, *, hook=None) -> Report:
    """Apply every pending migration in order; resume an interrupted batched one."""
    with psycopg.connect(conninfo, autocommit=True) as conn:
        return migrate_connection(conn, migrations, hook=hook)


def migrate_connection(conn: psycopg.Connection, migrations: tuple[Migration, ...] | None = None, *, hook=None) -> Report:
    """Apply migrations on the caller's writable, autocommit admin connection; the caller owns the
    isolation (M1)."""
    migrations, report = _steps(migrations), Report()
    if not conn.execute("SELECT pg_try_advisory_lock(%s)", (_LOCK_KEY,)).fetchone()[0]:
        raise UpmsError("unsupported_in_slice", reason="migration_running")     # never waits (M2)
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
        conn.execute("SELECT pg_advisory_unlock(%s)", (_LOCK_KEY,))
    return report
