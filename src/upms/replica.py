"""Synchronous PostgreSQL standby and the local fixture's second KMS member."""
from __future__ import annotations

import errno
import hashlib
import time
from contextlib import contextmanager
from threading import Event, Lock
from typing import NamedTuple

import psycopg
from psycopg.conninfo import conninfo_to_dict
from .db.serving import connect

from . import canonical, crypto, mount_io, secondary_custody
from .errors import UpmsError
from .objectstore import ObjectStore
from .recovery_log import CopyUnavailable, LogError

STANDBY_NAME = "upms_standby"
STANDBY_SETTING = f"FIRST 1 ({STANDBY_NAME})"
STANDBY_WAIT = 2.0
SEEN_SECONDS = 30.0     # above what one round's calls to the log copy and the standby can take


class Seen(NamedTuple):
    """What one round found of a restored instance's new secondary: each part proved, or not."""

    binding: str
    at: float
    log_copy: bool
    standby: bool
    keys: bool
    mirror: bool


def awaiting_proof(conn, tenant, binding):
    """The restore whose refusals still last (D4 §18): the replica was enabled at the restore and ever since, so no
    disable ended them, and this replacement was not proved."""
    row = conn.execute(
        "SELECT s.restore_id FROM upms_meta.restore_state s JOIN canonical.restore_record r USING (restore_id, tenant_id)"
        " WHERE s.tenant_id = %(tenant)s AND s.state = 'open' AND s.proved_secondary IS DISTINCT FROM %(binding)s"
        " AND NOT EXISTS (SELECT 1 FROM canonical.restore_record n WHERE n.tenant_id = r.tenant_id"
        "  AND n.commit_position > r.commit_position)"
        " AND (SELECT bool_and(c.replica_enabled) AND min(c.commit_position) <= r.commit_position"
        "  FROM canonical.backup_config c WHERE c.tenant_id = s.tenant_id AND c.commit_position >= coalesce("
        "   (SELECT max(b.commit_position) FROM canonical.backup_config b WHERE b.tenant_id = s.tenant_id"
        "    AND b.commit_position <= r.commit_position), 0))", {"tenant": tenant, "binding": binding}).fetchone()
    return row and row[0]


def custody_window(conn, tenant):
    """Latest disable, the first position beyond its verified cut, and first enable."""
    return conn.execute(
        "WITH history AS (SELECT max(commit_position) FILTER (WHERE NOT replica_enabled AND was) AS position,"
        " min(commit_position) FILTER (WHERE replica_enabled) AS first_enable FROM ("
        " SELECT commit_position, replica_enabled, lag(replica_enabled) OVER (ORDER BY revision_no) AS was"
        " FROM canonical.backup_config WHERE tenant_id = %s) revisions)"
        " SELECT position, verified_position, first_enable FROM history LEFT JOIN upms_meta.replica_resync"
        " ON tenant_id = %s AND disable_position = position", (tenant, tenant)).fetchone()


def disabled_standby_may_hold(created, disabled_at, verified_at):
    return disabled_at is not None and (created <= disabled_at or verified_at is None or created < verified_at)


class _StandbyConnection(psycopg.Connection):
    replay_deadline = float("inf")

    def wait(self, gen, interval=0.1, timeout=None):
        limit = max(0, self.replay_deadline - time.monotonic())
        try:
            if timeout is not None:
                limit = min(limit, timeout)
            return super().wait(gen, interval=interval, timeout=min(0.5, limit))
        except psycopg.errors._WaitTimeout:
            # Drop this read-only client. A cancellation round trip could also stall.
            self.close()
            raise psycopg.OperationalError("standby did not answer") from None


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
            conn = _StandbyConnection.connect(self.conninfo, autocommit=True, connect_timeout=2,
                                               tcp_user_timeout=5000, keepalives_idle=2,
                                               keepalives_interval=1, keepalives_count=3,
                                               options="-c statement_timeout=500 -c timezone=UTC")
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
        secondary.replay_deadline = deadline
        try:
            while self.secondary_head(secondary, tenant) != head:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise UpmsError("replica_unavailable")
                poll.wait(min(0.02, remaining))
            return head[0]
        finally:
            secondary.replay_deadline = float("inf")


class Core:
    """The 15a binding, using a physical standby, an independent log endpoint
    and an owner-private second key store on the local test host.
    """

    def __init__(self, standby, log_copy, secondary_kms, *, mirror=None, mirror_path=None, backups=None, mirror_io=None):
        self.standby = standby
        self.log_copy = log_copy
        self.secondary_kms = secondary_kms
        lane = getattr(mirror, "_secondary_io", None)
        self.mirror_io = mirror_io or (lane if isinstance(lane, mount_io.Mount) else mount_io.Mount())
        self._mirror_probe_io, self._mirror_stage_io = mount_io.Mount(), mount_io.Mount()
        self.mirror = mirror
        self.mirror_path = mirror_path
        self._mirror_mark = self.mirror_failure = None
        self.admitted_targets = None
        self.backups = backups
        self.active = False
        self.mirror_epoch = 0
        self.kms_ready = False
        self.startup_pending = False
        self.startup_replay = False
        self.configuration_pending = False
        self.log_conflicted = False
        self.confirmed_position = None
        self.gate = None            # the restore whose refusals last until this secondary is proved (D4 §18)
        self.seen = None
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
        if self.active:
            self.mirror_epoch += 1
        self.active = self.kms_ready = self.startup_pending = False
        self.confirmed_position = self.gate = self.seen = None

    @property
    def gated(self):
        return self.active and self.gate is not None

    def binding(self):
        """Which replacement this is, for a proof that outlives the process. It holds no address in clear."""
        standby = conninfo_to_dict(self.standby.conninfo) if self.standby is not None else {}
        return hashlib.sha256(canonical.dumps(
            [*(standby.get(name) for name in ("host", "hostaddr", "port", "dbname")),
             *(getattr(part, name, None) for part, name in (
                 (self.log_copy, "path"), (self.secondary_kms, "_path"))),
             self.mirror_path or getattr(self.mirror, "root", None)])).hexdigest()

    @property
    def mirror(self):
        return self._mirror

    @mirror.setter
    def mirror(self, store):
        if isinstance(store, ObjectStore):
            store._secondary_io = self.mirror_io
            store._staging_io = self._mirror_stage_io
        self._mirror = store

    @property
    def backups(self):
        return self._backups

    @backups.setter
    def backups(self, repository):
        lane = getattr(repository, "io", None)
        if isinstance(lane, mount_io.Mount):
            lane.reopen()
        self._backups = repository

    def probe_mirror(self, *, short=False):
        """Sample a mount without leaving a database or commit lock waiting for the kernel."""
        store = self.mirror
        if (store is None and self.mirror_path is None
                or self._mirror_mark is not None and self._mirror_mark[0] is store):
            return
        def probe():
            opened = store
            if opened is None:
                from .gateb_entry import require_off_scratch

                require_off_scratch(self.mirror_path)
                mount_io.checkpoint()
                opened = ObjectStore(self.mirror_path)
            try:
                mount_io.checkpoint()
                target = secondary_custody.identity("mirror", opened.custody_locator())
            except BaseException:
                if store is None:
                    opened.close()
                raise
            return opened, target

        def discard(result):
            if store is None:
                result[0].close()

        try:
            opened, target = self.mirror_io.call(probe, discard=discard, short=short)
        except OSError as error:
            self.mirror_failure = errno.errorcode.get(error.errno, type(error).__name__)
            return
        self.mirror_failure = None
        if self.mirror is store:
            self.mirror = opened
            self._mirror_mark = opened, target
        else:
            discard((opened, target))

    def close_owned_mirror(self):
        if self.mirror_path is not None:
            store = self.mirror
            self.mirror = None
            lock, lanes = Lock(), 3

            def drained():
                nonlocal lanes
                with lock:
                    lanes -= 1
                    if lanes:
                        return
                store.close()

            self.mirror_io.close(drained if store is not None else None)
            self._mirror_probe_io.close(drained if store is not None else None)
            self._mirror_stage_io.close(drained if store is not None else None)

    def check_mirror(self, check, /, *args):
        """One short lane for checks of pinned names. No payload read or sync uses it."""
        if self.mirror_io.stalled() or self._mirror_stage_io.stalled():
            raise mount_io.Unavailable("secondary filesystem stopped responding")
        return self._mirror_probe_io.call(check, *args, short=True)

    def targets(self):
        targets = {}
        if self.standby is not None:
            dsn = conninfo_to_dict(self.standby.conninfo)
            targets["standby"] = secondary_custody.identity(
                "standby", [dsn.get(name) for name in ("host", "hostaddr", "port", "dbname")])
        if self.mirror is not None or self.mirror_path is not None:
            mark = self._mirror_mark
            targets["mirror"] = mark[1] if mark is not None and mark[0] is self.mirror else None
        return targets

    def custody_ready(self):
        if self.admitted_targets is None:
            return True
        targets = self.targets()
        return targets == self.admitted_targets and all(targets.values())

    def current(self):
        """The last observation, if it is of this replacement and not too old. No call leaves the process."""
        seen = self.seen
        if seen is not None and seen.binding == self.binding() and time.monotonic() - seen.at <= SEEN_SECONDS:
            return seen

    def lacking(self):
        """The first part that is not proved, in the order of D4 §18. Without a current observation none is named."""
        seen = self.current()
        if seen is None:
            return {}
        return {"reason": "log_copy_unavailable" if not seen.log_copy
                # No part of that order names a standby that is silent or late, or the payload mirror beside it (I-159).
                else "secondary_kms_unavailable" if seen.standby and not seen.keys else "replacement_standby_required"}

    def observe(self, conn, tenant, log, kms, head, *, mirror=False):
        """Look at each part by itself, whatever the others answer: the whole log and exactly this canonical head."""
        def proved(check):
            try:
                return check()
            except (UpmsError, OSError, CopyUnavailable, LogError):
                return False

        def level():
            if self.log_copy is None or self.startup_pending:
                return False
            log.flush_pending()
            frontier = log.frontier
            return frontier is not None and self._log_proved(log, *frontier[:2], frontier[0])

        binding = self.binding()
        parts = (proved(level), proved(lambda: self.standby is not None and self._replays(conn, tenant) == head),
                 proved(lambda: self.kms_ready and kms.secondary_current()))
        self.seen = Seen(binding, time.monotonic(), *parts, mirror)
        return self.seen

    def _replays(self, conn, tenant):
        """The head that the synchronous standby has replayed."""
        if conn.execute("SHOW synchronous_standby_names").fetchone() != (STANDBY_SETTING,):
            return None
        with self.standby.connect() as secondary:
            return self.standby.secondary_head(secondary, tenant)

    def _log_proved(self, log, position, digest, required):
        return log.prove_offsite(self.log_copy, position, digest, required)

    @contextmanager
    def transaction(self, conn, tenant, *, local_only=False):
        if self.log_conflicted or (self.configuration_pending and not local_only):
            raise UpmsError("replica_unavailable")
        if not self.active or local_only:
            with crypto.transaction(conn):
                conn.execute("SET LOCAL synchronous_commit = local")
                yield
            if local_only and self.configuration_pending:
                self.hook("replica.after_switch_commit")
            return

        if self.startup_pending or not self.kms_ready or not self.custody_ready():
            raise UpmsError("replica_unavailable")
        if self.mirror is not None:
            try:
                self.check_mirror(self.mirror.check_available)
            except OSError:
                raise UpmsError("replica_unavailable") from None
        if conn.execute("SHOW synchronous_standby_names").fetchone() != (STANDBY_SETTING,):
            raise UpmsError("replica_unavailable")
        with self.standby.connect() as secondary:
            # Also covers a read-only idempotent replay of a prior locally committed result.
            self.confirmed_position = self.standby.confirm(secondary, conn, tenant)
            committing = False
            try:
                with crypto.transaction(conn):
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
            self.confirmed_position = self.standby.confirm(secondary, conn, tenant)

    def confirm(self, conn, tenant, *, through=None):
        """Fence a recovered canonical outcome before writing its log decision."""
        if self.active:
            if self.startup_pending or self.configuration_pending or self.log_conflicted:
                raise UpmsError("replica_unavailable")
            if (self.admitted_targets is not None
                    and self.targets().get("standby") != self.admitted_targets.get("standby")):
                raise UpmsError("replica_unavailable")
            if through is not None and self.confirmed_position is not None and self.confirmed_position >= through:
                return
            if not self.kms_ready:
                raise UpmsError("replica_unavailable")
            with self.standby.connect() as secondary:
                self.confirmed_position = self.standby.confirm(secondary, conn, tenant)

    def locally_ready(self, log):
        frontier = log.frontier
        return (self.active and self.kms_ready and not self.startup_pending and not self.startup_replay
                and not self.configuration_pending and not self.log_conflicted
                and self.custody_ready() and frontier is not None)

    def status(self, conn, tenant, log, kms, *, through=None, log_through=None):
        """Verify standby replay through a canonical head and the sampled local log prefix."""
        if self.log_conflicted:
            return "log_conflict"
        if not self.active:
            return "disabled"
        frontier = log.frontier
        if (self.startup_pending or self.startup_replay or self.configuration_pending
                or not self.kms_ready or not self.custody_ready() or frontier is None):
            return "resynchronizing"
        position, digest, sent = frontier if log_through is None else log_through
        required = min(position, sent)
        head = Standby.head(conn, tenant) if through is None else through
        try:
            if not kms.secondary_current():
                return "resynchronizing"
            replayed = self._replays(conn, tenant)
            if replayed is None or replayed[0] < head[0] or (replayed[0] == head[0] and replayed != head):
                return "resynchronizing"
            if not self._log_proved(log, position, digest, required):
                return "resynchronizing"
        except (UpmsError, OSError, CopyUnavailable, LogError):
            return "resynchronizing"
        return "core_synchronized"

