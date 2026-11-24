"""Supervise archive triggers and scope-wrapper rotation in upmsd."""
from __future__ import annotations

import os
import threading
from contextlib import contextmanager
from datetime import timedelta
from time import monotonic

import psycopg

from . import archive, backup, backup_worker, crypto, keys, reconcile
from .errors import UpmsError

SHUTDOWN_SECONDS = 120
DELETION_ARCHIVE_DELAY = timedelta(minutes=10)
ROTATION_INTERVAL = timedelta(days=365)


def daily_slot(now, schedule):
    """Most recent local schedule slot, compared and persisted as a UTC instant."""
    local = now.astimezone().replace(tzinfo=None)
    hour, minute = map(int, schedule["daily_at"].split(":"))
    slot = local.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if slot > local:
        slot -= timedelta(days=1)
    return slot.astimezone(now.tzinfo)


def trigger_status(conn, tenant, now):
    cfg = backup.current_config(conn, tenant)
    if cfg is None:
        return []
    status = []
    purge = conn.execute(
        "SELECT d.purged_position, coalesce((surface->>'committed_at')::timestamptz, d.barrier_at)"
        " FROM canonical.deletion d CROSS JOIN LATERAL jsonb_array_elements(d.surfaces) surface"
        " WHERE d.tenant_id = %s AND d.purged_position IS NOT NULL AND surface->>'surface' = 'payload'"
        " ORDER BY d.purged_position DESC LIMIT 1", (tenant,)).fetchone()
    for target in cfg["targets"]:
        tid = target["target_id"]
        configured, enabled_position = conn.execute(
            "SELECT committed_at, commit_position FROM canonical.backup_config"
            " WHERE tenant_id = %s AND targets @> jsonb_build_array(jsonb_build_object('target_id', %s::text))"
            " ORDER BY revision_no LIMIT 1", (tenant, tid)).fetchone()
        last, covered, interrupted, current = conn.execute(
            "SELECT max(attempt_at), max(lower(covered_positions)) FILTER (WHERE attempt = 'succeeded'),"
            " bool_or(state IN ('staged', 'verified') AND attempt IS NULL),"
            " count(*) FILTER (WHERE state IN ('current', 'unreachable') AND current_at IS NOT NULL)"
            " FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'archive' AND target = %s",
            (tenant, tid)).fetchone()
        latest = max(configured, last) if last else configured
        scheduled = latest < daily_slot(now, target["schedule"])
        # A success cut before the purge does not discharge the deletion trigger.
        # Slow or failing targets may retry once per minute until a cut covers it.
        after_deletion = (target["policy"] == "single" and purge is not None and purge[0] > enabled_position
                          and (covered is None or covered < purge[0]))
        keep = 1 if target["policy"] == "single" else target["keep_latest"]
        can_retry = last is None or now - last >= timedelta(minutes=1)
        due = scheduled or can_retry and (after_deletion or interrupted or current > keep)
        trigger = {"target_id": tid, "due": due, "scheduled_missed": scheduled, "pending_deletion": None}
        if after_deletion:
            due_by = purge[1] + DELETION_ARCHIVE_DELAY
            trigger["pending_deletion"] = {"due_by": reconcile.utc(due_by), "overdue": now > due_by}
        status.append(trigger)
    return status


def due_targets(conn, tenant, now):
    return [target["target_id"] for target in trigger_status(conn, tenant, now) if target["due"]]


def rotation_status(conn, tenant):
    return [{"scope": scope, "version": version, "next_due": reconcile.utc(at + ROTATION_INTERVAL)}
            for scope, version, at in conn.execute(
                "SELECT scope_id, version, committed_at FROM canonical.scope_key_version"
                " WHERE tenant_id = %s AND state = 'live' ORDER BY scope_id", (tenant,))]


class Cancelled(Exception):
    pass


class ArchiveOperations:
    def __init__(self, instance, principal, *, log):
        self.instance = instance
        self.principal = principal
        self.log = log
        self.busy = threading.Lock()
        self.rotation = threading.Lock()
        self.closing = threading.Event()
        self.cancelled = threading.Event()
        self.transfer = None
        self.deadline = None

    def check(self):
        if self.cancelled.is_set() or (self.deadline is not None and monotonic() >= self.deadline):
            raise Cancelled

    def hook(self, name):
        self.check()
        self.instance.failpoints.hit(name)
        self.check()

    @contextmanager
    def _transfer(self, lock_fd):
        cfg = self.instance.cfg
        # The file remains under the service principal's private directory. The
        # daemon passes its location and never reads the rclone configuration.
        location = os.path.join(cfg.owner_dir, "backup", "rclone.conf")
        if os.path.commonpath([os.path.realpath(location), os.path.realpath(cfg.data_dir)]) == os.path.realpath(cfg.data_dir):
            raise UpmsError("archive_failed", reason="target_unavailable")
        with backup_worker.start(location, cfg.tenant, lock_fd) as session:
            self.transfer = session
            try:
                self.check()
                yield session
            finally:
                self.transfer = None

    def writer(self, *, controlled=True):
        inst = self.instance
        cfg = inst.cfg
        remaining = None if self.deadline is None else max(0, self.deadline - monotonic())
        return backup.Writer(ops=inst.logged, store=inst.store, kms=inst.kms,
                             log_key=inst._log_key, instance=cfg.tenant, data_dir=cfg.data_dir,
                             staging_root=os.path.join(cfg.data_dir, "archive-staging"), pg_bin=cfg.pg_bin,
                             recovery_principal=self.principal, transfer=self._transfer,
                             build_seconds=remaining, hook=self.hook,
                             check=self.check if controlled else None)

    def run(self, targets=None):
        if not self.busy.acquire(blocking=False):
            raise UpmsError("archive_failed", reason="target_unavailable", detail="archive_in_progress")
        try:
            if self.closing.is_set():
                raise UpmsError("archive_failed", reason="target_unavailable", detail="shutting_down")
            self.cancelled.clear()
            return [vars(out) for out in self.writer().run(targets=targets)]
        finally:
            self.busy.release()

    def reconcile(self, owner, restore_id, targets, none):
        if not self.busy.acquire(blocking=False):
            raise UpmsError("archive_failed", reason="target_unavailable", detail="archive_in_progress")
        try:
            if self.closing.is_set():
                raise UpmsError("archive_failed", reason="target_unavailable", detail="shutting_down")
            return reconcile.scan(self.writer(), owner, restore_id, targets, none=none)
        finally:
            self.busy.release()

    def tick(self):
        if self.closing.is_set():
            return
        if self.busy.acquire(blocking=False):
            try:
                if self.closing.is_set():
                    return
                writer = self.writer()
                # Policy expiry never needs to contact a provider.
                reconcile.expire_due(writer)
                due = due_targets(writer._conn(), writer.tenant_id, backup._now())
                if due:
                    writer.run(targets=due)
            finally:
                self.busy.release()

    def inventory(self, *, rescan=False):
        writer = self.writer()
        scans = []
        if rescan:
            if not self.busy.acquire(blocking=False):
                raise UpmsError("archive_failed", reason="target_unavailable", detail="archive_in_progress")
            try:
                conn = writer._conn()
                cfg = backup.current_config(conn, writer.tenant_id)
                if cfg and cfg["targets"]:
                    with writer.locked() as lock_fd, writer.transfer_session(lock_fd, cfg["targets"]) as transfer:
                        for t, target, failure in writer._preflight(cfg, cfg["targets"], transfer):
                            names = []
                            if target is not None:
                                try:
                                    names = target.names()
                                except (OSError, UpmsError):
                                    failure = "target_unavailable"
                            scans.append({"target": t["target_id"],
                                          "listed_at": None if failure else reconcile.utc(backup._now()),
                                          "outcome": failure or "listed", "names": names})
            except Cancelled:
                raise UpmsError("archive_failed", reason="target_unavailable", detail="interrupted") from None
            finally:
                self.busy.release()
        copies = []
        for item in writer.copies():
            item = {**item, **{k: reconcile.utc(item[k]) for k in ("current_at", "state_at", "rotation_due")
                               if item[k] is not None}}
            if item["state"] == "expired_by_provider_policy":
                item["exit_notice"] = reconcile.POLICY_NOTICE
            elif item["state"] == "provider_held":
                item["target_removal_basis"] = item["exit_basis"]
                item["exit_basis"] = None
            copies.append(item)
        conn = writer._conn()
        return {"copies": copies, "scans": scans, "restore_sources": reconcile.source_copies(conn, writer.tenant_id),
                "reconciliation": reconcile.provider_entries(conn, writer.tenant_id)}

    def rotate(self, scope, *, due_only=False):
        with self.rotation:
            inst = self.instance
            with psycopg.connect(inst.core_conninfo, autocommit=True) as conn:
                row = conn.execute(
                    "SELECT committed_at FROM canonical.scope_key_version WHERE tenant_id = %s"
                    " AND scope_id = %s AND state = 'live'", (inst.cfg.tenant, scope)).fetchone()
            if row is None:
                raise UpmsError("not_found_or_unauthorized")
            if due_only and backup._now() < row[0] + ROTATION_INTERVAL:
                return None
            try:
                return keys.rotate_scope_key(inst.committer, scope, hook=inst.failpoints.hit)
            except crypto.KmsUnavailable:
                raise UpmsError("payload_unavailable", reason="kms") from None

    def rotate_due(self):
        if self.closing.is_set():
            return
        inst = self.instance
        with psycopg.connect(inst.core_conninfo, autocommit=True) as conn:
            scoped = conn.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s"
                                  " AND scope_type = 'personal'", (inst.cfg.tenant,)).fetchall()
        for scope, in scoped:
            self.rotate(scope, due_only=True)
        keys.reclaim_scope_wrappers(inst.committer)

    def orderly_shutdown(self, timeout=None):
        """Keep the listener live during the final archive, and bound the wait."""
        self.closing.set()
        deadline = monotonic() + (SHUTDOWN_SECONDS if timeout is None else timeout)
        # Stop a previous transfer so it cannot consume the shutdown window.
        self.cancelled.set()
        transfer = self.transfer
        if transfer is not None:
            transfer.abort()
        finished = threading.Event()
        missed = threading.Event()

        def final_archive():
            try:
                remaining = deadline - monotonic()
                if remaining <= 0 or not self.busy.acquire(timeout=remaining):
                    missed.set()
                    return
                try:
                    self.deadline = deadline
                    self.cancelled.clear()
                    writer = self.writer()
                    cfg = backup.current_config(writer._conn(), writer.tenant_id)
                    if cfg and cfg["targets"]:
                        writer.run()
                finally:
                    self.busy.release()
            except Cancelled:
                missed.set()
            except (UpmsError, OSError, psycopg.Error) as error:
                self.log("shutdown_archive", kind=type(error).__name__)
            finally:
                finished.set()

        threading.Thread(target=final_archive, daemon=True).start()
        finished.wait(max(0, deadline - monotonic()))
        if not finished.is_set() or missed.is_set():
            self.cancelled.set()
            transfer = self.transfer
            if transfer is not None:
                transfer.abort()
            self._record_timeout()

    def _record_timeout(self):
        writer = self.writer(controlled=False)
        cfg = backup.current_config(writer._conn(), writer.tenant_id)
        if cfg and cfg["targets"]:
            created = backup._now()
            identity = archive.new_archive_id()
            writer._failed_attempt(cfg["targets"], archive_id=identity,
                                   name=archive.archive_name(writer.instance, created, identity),
                                   reason="shutdown_timeout")
