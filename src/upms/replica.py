"""Synchronous PostgreSQL standby and the local fixture's second KMS member."""
from __future__ import annotations

import time
from contextlib import contextmanager
from threading import Event

import psycopg

from . import crypto
from .errors import UpmsError
from .recovery_log import CopyUnavailable, LogError, authenticated_prefix

STANDBY_NAME = "upms_standby"
STANDBY_SETTING = f"FIRST 1 ({STANDBY_NAME})"
STANDBY_WAIT = 2.0


def custody_window(conn, tenant):
    """Latest disable, its first verified resynchronization, and first enable."""
    return conn.execute(
        "WITH history AS (SELECT max(commit_position) FILTER (WHERE NOT replica_enabled AND was) AS position,"
        " min(commit_position) FILTER (WHERE replica_enabled) AS first_enable FROM ("
        " SELECT commit_position, replica_enabled, lag(replica_enabled) OVER (ORDER BY revision_no) AS was"
        " FROM canonical.backup_config WHERE tenant_id = %s) revisions)"
        " SELECT position, verified_position, first_enable FROM history LEFT JOIN upms_meta.replica_resync"
        " ON tenant_id = %s AND disable_position = position", (tenant, tenant)).fetchone()


def disabled_standby_may_hold(created, disabled_at, verified_at):
    return disabled_at is not None and (created <= disabled_at or verified_at is None or created < verified_at)


class Standby:
    """Confirm replay of the primary's fenced commit on the bound standby.

    PostgreSQL first waits for synchronous WAL flush. Replay of the precise
    canonical head also proves durability on retry, including after cancellation
    of a PostgreSQL synchronous-commit wait left a locally committed row.
    """

    def __init__(self, conninfo):
        self.conninfo = conninfo

    @contextmanager
    def connect(self):
        try:
            conn = psycopg.connect(self.conninfo, autocommit=True, connect_timeout=2,
                                   options="-c statement_timeout=500")
        except psycopg.Error:
            raise UpmsError("replica_unavailable") from None
        with conn:
            try:
                standby = conn.execute("SELECT pg_is_in_recovery()").fetchone()
            except psycopg.Error:
                raise UpmsError("replica_unavailable") from None
            if standby != (True,):
                raise UpmsError("replica_unavailable")
            yield conn

    @staticmethod
    def head(conn, tenant):
        return conn.execute(
            "SELECT last_position, last_committed_at FROM upms_meta.tenant WHERE tenant_id = %s",
            (tenant,)).fetchone()

    def secondary_head(self, conn, tenant):
        try:
            return self.head(conn, tenant)
        except psycopg.Error:
            raise UpmsError("replica_unavailable") from None

    def confirm(self, secondary, primary, tenant):
        head = self.head(primary, tenant)
        deadline = time.monotonic() + STANDBY_WAIT
        poll = Event()
        while self.secondary_head(secondary, tenant) != head:
            if time.monotonic() >= deadline:
                raise UpmsError("replica_unavailable")
            poll.wait(0.02)


class Core:
    """The 15a binding, using a physical standby, an independent log endpoint
    and an owner-private second key store on the local test host.
    """

    def __init__(self, standby, log_copy, secondary_kms, *, mirror=None, backups=None):
        self.standby = standby
        self.log_copy = log_copy
        self.secondary_kms = secondary_kms
        self.mirror = mirror
        self.backups = backups
        self.active = False
        self.kms_ready = False
        self.startup_pending = False
        self.startup_replay = False
        self.configuration_pending = False
        self.log_conflicted = False
        self.hook = lambda name: None

    def enable(self, kms):
        self.active = True
        if not self.kms_ready:
            if self.secondary_kms is None or self.standby is None:
                raise crypto.KmsUnavailable("replica")
            kms.bind_secondary(self.secondary_kms)
            self.kms_ready = True

    def disable(self, kms):
        kms.bind_secondary(None)
        self.active = self.kms_ready = self.startup_pending = False

    @contextmanager
    def transaction(self, conn, tenant, *, local_only=False):
        if self.log_conflicted or (self.configuration_pending and not local_only):
            raise UpmsError("replica_unavailable")
        if not self.active or local_only:
            with conn.transaction():
                conn.execute("SET LOCAL synchronous_commit = local")
                yield
            if local_only and self.configuration_pending:
                self.hook("replica.after_switch_commit")
            return

        if self.startup_pending or not self.kms_ready:
            raise UpmsError("replica_unavailable")
        if self.mirror is not None:
            try:
                self.mirror.check_available()
            except OSError:
                raise UpmsError("replica_unavailable") from None
        if conn.execute("SHOW synchronous_standby_names").fetchone() != (STANDBY_SETTING,):
            raise UpmsError("replica_unavailable")
        with self.standby.connect() as secondary:
            # Also covers a read-only idempotent replay of a prior locally committed result.
            self.standby.confirm(secondary, conn, tenant)
            committing = False
            try:
                with conn.transaction():
                    conn.execute("SET LOCAL synchronous_commit = on")
                    yield
                    conn.execute("SET LOCAL statement_timeout = '2s'")
                    committing = True
            except (psycopg.errors.QueryCanceled, psycopg.OperationalError):
                if not committing:
                    raise
                # Do not infer rollback from a failed COMMIT reply.
                conn.close()
                raise UpmsError("replica_unavailable") from None
            self.standby.confirm(secondary, conn, tenant)

    def confirm(self, conn, tenant):
        """Fence a recovered canonical outcome before writing its log decision."""
        if self.active:
            if self.startup_pending or not self.kms_ready:
                raise UpmsError("replica_unavailable")
            with self.standby.connect() as secondary:
                self.standby.confirm(secondary, conn, tenant)

    def status(self, conn, tenant, log, kms):
        if self.log_conflicted:
            return "log_conflict"
        if not self.active:
            return "disabled"
        if (self.startup_pending or self.startup_replay or self.configuration_pending
                or not self.kms_ready or log.pending):
            return "resynchronizing"
        try:
            if not kms.secondary_current():
                return "resynchronizing"
            if conn.execute("SHOW synchronous_standby_names").fetchone() != (STANDBY_SETTING,):
                return "resynchronizing"
            with self.standby.connect() as secondary:
                if self.standby.secondary_head(secondary, tenant) != self.standby.head(conn, tenant):
                    return "resynchronizing"
            remote = authenticated_prefix(log.key, self.log_copy.frames())
            if [entry.framed for entry in remote] != [entry.framed for entry in log.entries()]:
                return "resynchronizing"
        except (UpmsError, OSError, CopyUnavailable, LogError):
            return "resynchronizing"
        return "core_synchronized"

