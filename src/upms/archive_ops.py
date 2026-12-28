"""Supervise archive triggers and scope-wrapper rotation in upmsd."""
from __future__ import annotations

import hashlib
import os
import tempfile
import threading
from contextlib import contextmanager, nullcontext
from contextvars import copy_context
from datetime import datetime, timedelta, timezone
from time import monotonic

import psycopg
from .db.serving import connect

from . import archive, archive_looks, backup, backup_worker, disable_marker, gateb_entry, keys, reconcile, recovery_log
from .errors import UpmsError

SHUTDOWN_SECONDS = 120
DELETION_ARCHIVE_DELAY = timedelta(minutes=10)
ROTATION_INTERVAL = timedelta(days=365)
ARCHIVE_RETRY_DELAY = timedelta(minutes=1)
CHECK_SECONDS = 30


def after(at, duration):
    """``duration`` of elapsed time after ``at``. A sum in the session's time zone follows its clock changes."""
    return at.astimezone(timezone.utc) + duration


def daily_slot(now, schedule):
    """Most recent local schedule slot, compared and persisted as a UTC instant."""
    local = now.astimezone().replace(tzinfo=None)
    hour, minute = map(int, schedule["daily_at"].split(":"))
    slot = local.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if slot > local:
        slot -= timedelta(days=1)
    return slot.astimezone(now.tzinfo)


def trigger_status(conn, tenant, now, writer=None):
    cfg = backup.current_config(conn, tenant)
    if cfg is None:
        return []
    status = []
    proved = writer.proved(conn, backup.archive_copies(conn, tenant)) if writer else {}
    for target in cfg["targets"]:
        tid = target["target_id"]
        configured, enabled_position = conn.execute(
            "SELECT committed_at, commit_position FROM canonical.backup_config"
            " WHERE tenant_id = %s AND targets @> jsonb_build_array(jsonb_build_object('target_id', %s::text))"
            " ORDER BY revision_no LIMIT 1", (tenant, tid)).fetchone()
        last, interrupted, current, inventory_position = conn.execute(
            "SELECT max(attempt_at),"
            " bool_or(state IN ('staged', 'verified') AND attempt IS NULL),"
            " count(DISTINCT name) FILTER (WHERE state IN ('current', 'unreachable') AND current_at IS NOT NULL), max(commit_position)"
            " FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'archive' AND target = %s",
            (tenant, tid)).fetchone()
        covered = max((p.copy["cut"] for p in proved.values()
                       if p.eligible and p.copy["target_id"] == tid), default=0)
        latest = max(configured, last) if last else configured
        scheduled = latest < daily_slot(now, target["schedule"])
        # A success cut before a purge does not discharge its deletion trigger, and a later purge does
        # not move the deadline of an earlier one: the first that no success covers counts (D4 §14.5).
        # Slow or failing targets may retry once per minute until a cut covers it.
        purged, = conn.execute(
            "SELECT min(coalesce((surface->>'committed_at')::timestamptz, d.barrier_at))"
            " FROM canonical.deletion d CROSS JOIN LATERAL jsonb_array_elements(d.surfaces) surface"
            " WHERE d.tenant_id = %s AND d.purged_position > %s AND surface->>'surface' = 'payload'",
            (tenant, max(enabled_position, covered))).fetchone()
        after_deletion = target["policy"] == "single" and purged is not None
        keep = 1 if target["policy"] == "single" else target["keep_latest"]
        can_retry = last is None or now - last >= timedelta(minutes=1)
        due = scheduled or can_retry and (after_deletion or interrupted)
        trigger = {"target_id": tid, "due": due, "scheduled_missed": scheduled,
                   "retention_pending": current > keep, "inventory_position": inventory_position, "pending_deletion": None}
        if after_deletion:
            due_by = after(purged, DELETION_ARCHIVE_DELAY)
            trigger["pending_deletion"] = {"due_by": reconcile.utc(due_by), "overdue": now > due_by}
        status.append(trigger)
    return status


def rotation_status(conn, tenant):
    return [{"scope": scope, "version": version, "next_due": reconcile.utc(after(at, ROTATION_INTERVAL))}
            for scope, version, at in conn.execute(
                "SELECT scope_id, version, committed_at FROM canonical.scope_key_version"
                " WHERE tenant_id = %s AND state = 'live' ORDER BY scope_id", (tenant,))]


Cancelled = backup.Cancelled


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
        self.scheduled_refusal = None
        self.retention_retry = None
        self.look_threads = {}
        self.kept_results = {}
        self.observe_wake = threading.Event()
        self.next_observation = 0
        self._published_markers = set()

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
        with backup_worker.start(location, cfg.tenant, nullcontext(lock_fd), data_dir=cfg.data_dir) as session:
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
                             allocation_bytes=cfg.allocation_bytes, build_seconds=remaining, hook=self.hook,
                             check=self.check if controlled else None, kept_results=self.kept_results)

    def settle_looks(self):
        cfg = self.instance.cfg
        with archive_looks.transaction(self.instance.core_conninfo, cfg.tenant) as conn:
            archive_looks.settle(conn, cfg.tenant, backup._now())
        writer = self.writer(controlled=False)
        with writer._conn() as conn:
            targets = (backup.current_config(conn, cfg.tenant) or {}).get("targets", [])
        for target in targets:
            proved = self._look_proofs(writer, target["target_id"])
            with archive_looks.transaction(self.instance.core_conninfo, cfg.tenant) as conn:
                self._look_files(conn, target, proved)

    def _look_proofs(self, writer, target):
        tenant = writer.tenant_id
        with writer._conn() as conn:
            copies = [c for c in backup.archive_copies(conn, tenant, target) if c["exit_basis"] is None]
            files = archive_looks.files(conn, tenant, [c["backup_id"] for c in copies])
            missing = [c for c in copies if not files.get(c["backup_id"], {}).get("proof")]
            known = archive_looks.proved(conn, writer, copies, files)
            return [*known.values(), *writer.proved(conn, missing, nonblocking=True).values()]

    def check_protection(self):
        if self.closing.is_set() or monotonic() < self.next_observation:
            return
        self.next_observation = monotonic() + archive_looks.INTERVAL
        cfg = self.instance.cfg
        if self.kept_results:
            try:
                self.writer(controlled=False)._close_kept()
            except (OSError, UpmsError, psycopg.Error) as error:
                self.log("archive_check", kind=type(error).__name__)
        with archive_looks.transaction(self.instance.core_conninfo, cfg.tenant) as conn:
            current = backup.current_config(conn, cfg.tenant) or {}
            archive_looks.prune(conn, cfg.tenant)
        self.look_threads = {key: thread for key, thread in self.look_threads.items() if thread.is_alive()}
        for settings in current.get("targets", []):
            for kind in ("list", "read"):
                key = settings["target_id"], kind
                thread = self.look_threads.get(key)
                if thread is None:
                    thread = threading.Thread(target=copy_context().run, args=(self._observe, settings, kind), daemon=True)
                    self.look_threads[key] = thread
                    thread.start()

    def _observe(self, settings, kind):
        cfg = self.instance.cfg
        try:
            if kind == "read":
                with gateb_entry.admit(cfg):          # an uncertain append must not last until the next entry (F-RP51W-02)
                    self.instance.logged.log.settle()
            proved = self._look_proofs(self.writer(controlled=False), settings["target_id"]) if kind == "read" else []
            with archive_looks.transaction(self.instance.core_conninfo, cfg.tenant) as conn:
                entered = self._enter_look(conn, settings, kind, proved)
            if entered is None:
                return
            look, name, witness, place = entered
            path = os.path.join(cfg.owner_dir, "backup", "rclone.conf") if settings["class"] == "remote" else ""
            try:
                with gateb_entry.admit(cfg, gateb_entry.Transaction.LAUNCH), \
                        tempfile.TemporaryFile(dir=cfg.data_dir) as lease, backup_worker.start(
                            path, cfg.tenant, nullcontext(lease.fileno()), data_dir=cfg.data_dir,
                            observe_seconds=CHECK_SECONDS if kind == "list" else 0,
                            observer=f"{settings['target_id']}-{kind}") as transfer:
                    if path:
                        transfer.config_dump()
                    outcome = transfer.target(settings).look(name, witness, place)
            except (OSError, UpmsError):
                outcome = {"error": "target_unavailable"}
            # Keep the observed answer and this slot through a failed recording.
            while True:
                try:
                    with archive_looks.transaction(self.instance.core_conninfo, cfg.tenant) as conn:
                        archive_looks.close(conn, cfg.tenant, look, outcome, backup._now())
                    return
                except psycopg.Error as error:
                    self.log("archive_check", kind=type(error).__name__)
                    if self.closing.wait(15):
                        return
        except (OSError, UpmsError, psycopg.Error) as error:
            self.log("archive_check", kind=type(error).__name__)

    def _look_files(self, conn, settings, proved):
        tenant, tid = self.instance.cfg.tenant, settings["target_id"]
        files = archive_looks.files(conn, tenant, (p.copy["backup_id"] for p in proved))
        for pub in proved:
            bid = pub.copy["backup_id"]
            proof = pub.receipt
            if bid not in files:
                loc = settings["locator"]
                place = ("remote", loc["backend"], loc["remote"], loc["path"].strip("/")) if pub.copy["off_machine"] \
                    else ("unresolved", tid)
                archive_looks.register(conn, tenant, bid, pub.copy["name"], place, pub.witness, landed=True, proof=proof)
            elif not files[bid].get("proof"):
                archive_looks.update(conn, tenant, bid, {"proof": proof})

    def _enter_look(self, conn, settings, kind, proved):
        tenant, tid = self.instance.cfg.tenant, settings["target_id"]
        epoch = archive_looks.epoch(conn, tenant, settings)
        if epoch is None or len(backup.archive_bindings(conn, tenant).get(tid, ())) != 1:
            return None
        candidates = {c["backup_id"] for c in backup.archive_copies(conn, tenant, tid)
                      if c["exit_basis"] is None and c["attempt"] != "failed"}
        self._look_files(conn, settings, proved)
        now = backup._now()
        files = archive_looks.files(conn, tenant, ["", *candidates])
        basis = files.pop("", {}).get("basis")
        if kind == "list":
            scope = {bid: file["landed"] for bid, file in files.items()}
            return archive_looks.enter(conn, tenant, kind, tid, epoch, scope, now), None, None, None
        for pub in sorted(proved, key=lambda p: backup._rotation_order(p.copy), reverse=True):
            bid = pub.copy["backup_id"]
            if not pub.eligible or bid not in files:
                continue
            if opened := files[bid].get("open"):
                archive_looks.close(conn, tenant, opened, {"status": "given_up"}, now)
                continue
            checks = archive_looks.state(files[bid], epoch)
            if pub.witness and archive_looks.due(checks, now, basis):
                look = archive_looks.enter(conn, tenant, kind, tid, epoch, {bid: True}, now)
                if look:
                    return look, pub.copy["name"], pub.witness, files[bid]["place"]
            if archive_looks.view(checks, pub.witness, now, basis)["check_state"] == "verified":
                break
        return None

    def _wake_check(self):
        self.next_observation = 0
        self.observe_wake.set()

    @gateb_entry.guarded(lambda self, *args, **kwargs: self.instance.cfg, gateb_entry.Transaction.LAUNCH)
    def run(self, targets=None):
        if not self.busy.acquire(blocking=False):
            raise UpmsError("archive_failed", reason="target_unavailable", detail="archive_in_progress")
        try:
            if self.closing.is_set():
                raise UpmsError("archive_failed", reason="target_unavailable", detail="shutting_down")
            self.cancelled.clear()
            return [vars(out) for out in self.writer().run(targets=targets)]
        finally:
            self._wake_check()
            self.busy.release()

    def reconcile(self, owner, restore_id, targets, none):
        with gateb_entry.admit(self.instance.cfg, gateb_entry.Transaction.IN_PROCESS if none
                              else gateb_entry.Transaction.LAUNCH):
            return self._reconcile(owner, restore_id, targets, none)

    def _reconcile(self, owner, restore_id, targets, none):
        if not self.busy.acquire(blocking=False):
            raise UpmsError("archive_failed", reason="target_unavailable", detail="archive_in_progress")
        try:
            if self.closing.is_set():
                raise UpmsError("archive_failed", reason="target_unavailable", detail="shutting_down")
            return reconcile.scan(self.writer(), owner, restore_id, targets, none=none)
        finally:
            self.busy.release()

    @gateb_entry.guarded(lambda self: self.instance.cfg, gateb_entry.Transaction.LAUNCH)
    def tick(self):
        if self.closing.is_set() or not self.busy.acquire(blocking=False):
            return
        try:
            writer = self.writer()
            reconcile.expire_due(writer)
            now = backup._now()
            with writer._conn() as conn:
                triggers = trigger_status(conn, writer.tenant_id, now, writer)
            due = [t["target_id"] for t in triggers if t["due"]]
            if not due or self.scheduled_refusal and now < self.scheduled_refusal[1]:
                if not due:
                    self.scheduled_refusal = None
                self._retry_retention(writer, triggers, now)
                return
            self.scheduled_refusal = None
            succeeded = False
            try:
                succeeded = all(out.state == "current" for out in writer.run(targets=due))
            except UpmsError as error:
                reason = error.fields.get("reason") if error.code == "archive_failed" else error.code
                if reason not in ("disk_reserve", "restore_unresolved", "payload_unavailable"):
                    raise
                self.scheduled_refusal = (reason, backup._now() + ARCHIVE_RETRY_DELAY)
            finally:
                if not succeeded:
                    self._retry_retention(writer, triggers, now)
                self._wake_check()
        finally:
            self.busy.release()

    def _retry_retention(self, writer, triggers, now):
        pending = tuple((t["target_id"], t["inventory_position"]) for t in triggers
                        if t["retention_pending"])
        signature, retry_at, delay = self.retention_retry or (None, now, 0)
        if pending and (pending != signature or now >= retry_at):
            delay = delay if pending == signature else 0
            try:
                failed = writer.retry_retention([target for target, _ in pending])
            except (OSError, UpmsError, psycopg.Error, backup.InventoryFault, recovery_log.LogError) as error:
                self.log("retention_retry", kind=type(error).__name__)
                failed = True
            delay = min(3600, max(60, delay * 2)) if failed else 0
            self.retention_retry = (pending, backup._now() + timedelta(seconds=delay), delay)

    @gateb_entry.guarded(lambda self: self.instance.cfg, gateb_entry.Transaction.LAUNCH)
    def publish_disable_markers(self):
        """Try each target from the switching revisions, separately from commit acknowledgements.

        A committed disable in the authenticated local log is the restart source.
        Repeating a publication is harmless if the existing bytes are identical.
        """
        inst = self.instance
        if inst.replica is None or inst.replica.startup_replay:
            return
        if not self.busy.acquire(blocking=False):
            return
        try:
            writer = self.writer(controlled=False)
            entries = inst.logged.log.entries()
            committed = {e.body["decides"] for e in entries if e.body["kind"] == "commit"}
            for entry in entries:
                if entry.position not in committed or entry.body["kind"] != "backup_config":
                    continue
                state = entry.body["replayable_state"]
                if state["replica_enabled"] or state["revision_no"] <= 1:
                    continue
                with writer._conn() as conn:
                    prior = conn.execute(
                        "SELECT replica_enabled, targets FROM canonical.backup_config"
                        " WHERE tenant_id = %s AND revision_no = %s",
                        (inst.cfg.tenant, state["revision_no"] - 1)).fetchone()
                if prior is None or not prior[0]:
                    continue
                targets = {t["target_id"]: t for t in [*prior[1], *state["targets"]]}
                pending = [t for tid, t in targets.items()
                           if (entry.position, tid) not in self._published_markers]
                if pending:
                    self._publish_marker(writer, entry, pending)
        finally:
            self.busy.release()

    def _publish_marker(self, writer, entry, pending):
        signing_key = self.instance.kms.get_secret(archive.SIGNING_SECRET)
        name, encoded = disable_marker.encode(self.instance.cfg.tenant, entry.position,
                                              entry.body["time"], signing_key)
        digest = hashlib.sha256(encoded).hexdigest()
        with tempfile.NamedTemporaryFile(dir=self.instance.cfg.data_dir) as source:
            source.write(encoded)
            source.flush()
            with writer.locked(work=False) as lock_fd:
                # Try local targets even when the remote worker cannot start.
                for settings in pending:
                    try:
                        if settings["class"] == "remote":
                            with self._transfer(lock_fd) as transfer:
                                backup.require_off_scratch(
                                    backup.scratch_refusal(settings, transfer.config_dump()))
                                ok = self._put_marker(transfer.target(settings), source.name,
                                                      name, len(encoded), digest)
                        else:
                            backup.require_off_scratch(backup.scratch_refusal(settings, None))
                            ok = self._put_marker(backup.open_target(settings), source.name,
                                                  name, len(encoded), digest)
                        if ok:
                            self._published_markers.add((entry.position, settings["target_id"]))
                    except (OSError, UpmsError):
                        self.log("disable_marker_retry")

    @staticmethod
    def _put_marker(target, source, name, size, digest):
        staged = name + disable_marker.STAGING_SUFFIX
        with open(source, "rb") as file:
            expected = file.read()
        names = target.names()
        if name in names and target.verify(name, size, digest):
            if isinstance(target, backup.LocalTarget):
                target.sync_file(name)
            if staged in names and expected.startswith(target.head(staged, size + 1)):
                target.delete(staged)
            return True

        # The deterministic marker names belong to this authenticated disable
        # under the exclusive-target binding. Only recover a prefix of these
        # exact bytes. Leave any other existing data in place.
        if name in names:
            observed = target.head(name, size + 1)
            if len(observed) >= size or not expected.startswith(observed):
                return False
        if staged in names and not target.verify(staged, size, digest):
            observed = target.head(staged, size + 1)
            if len(observed) >= size or not expected.startswith(observed):
                return False
            target.delete(staged)
            names = [held for held in names if held != staged]
        if staged not in names:
            target.put(source, staged)
        if not target.verify(staged, size, digest):
            return False
        if isinstance(target, backup.LocalTarget):
            target.sync_file(staged)
        if name in names:
            target.delete(name)
        try:
            target.move(staged, name)
        except FileExistsError:
            # An occupied final name has priority, including on retry.
            if not target.verify(name, size, digest):
                return False
            if isinstance(target, backup.LocalTarget):
                target.sync_file(name)
            target.delete(staged)
            return True
        return target.verify(name, size, digest)

    def retry_status(self):
        refusal = self.scheduled_refusal
        return None if refusal is None else {"reason": refusal[0], "retry_at": reconcile.utc(refusal[1])}

    def inventory(self, *, rescan=False):
        with gateb_entry.admit(self.instance.cfg, gateb_entry.Transaction.LAUNCH if rescan
                              else gateb_entry.Transaction.IN_PROCESS):
            return self._inventory(rescan=rescan)

    def _inventory(self, *, rescan):
        writer = self.writer()
        scans = []
        if rescan:
            if not self.busy.acquire(blocking=False):
                raise UpmsError("archive_failed", reason="target_unavailable", detail="archive_in_progress")
            try:
                with writer._conn() as conn:
                    cfg = backup.current_config(conn, writer.tenant_id)
                if cfg and cfg["targets"]:
                    with writer.locked(work=False) as lock_fd, writer.transfer_session(lock_fd, cfg["targets"]) as transfer:
                        for t, target, failure in writer._preflight(cfg, cfg["targets"], transfer):
                            names = []
                            if target is not None:
                                try:
                                    names = target.names()
                                except (OSError, UpmsError):
                                    failure = "target_unavailable"
                            writer.mark_unreachable(t["target_id"], names)
                            if not failure:
                                writer.verify_returns(t["target_id"], target, names)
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
        with writer._conn() as conn:
            result = {"copies": copies, "scans": scans,
                      "restore_sources": reconcile.source_copies(conn, writer.tenant_id),
                      "reconciliation": reconcile.provider_entries(conn, writer.tenant_id)}
            from . import secondary_custody
            from .replica_backup import Repository

            targets = secondary_custody.inventory(conn, writer.tenant_id)
            replica = getattr(self.instance, "replica", None)
            repository = replica.backups if replica is not None else None
            observed = repository.observed_target if repository is not None else None
            if repository is not None and observed is None:
                targets.append({"role": "repository", "target_id": None, "epoch": None,
                                "state": "unproved", "coverage": "unknown", "through": None})
            if targets:
                result["secondary_targets"] = targets
            if secondary_custody.available(conn):
                copies = Repository.inventory(conn, writer.tenant_id, observed)
                if repository is not None or copies or conn.execute(
                        "SELECT 1 FROM canonical.restore_record WHERE tenant_id = %s"
                        " AND fault_class IN ('node_loss', 'site_loss', 'corruption') LIMIT 1",
                        (writer.tenant_id,)).fetchone() is not None:
                    result["replica_copies"] = copies
            return result

    @gateb_entry.guarded(lambda self, *args, **kwargs: self.instance.cfg)
    def rotate(self, scope, *, due_only=False):
        with self.rotation:
            inst = self.instance
            with connect(inst.core_conninfo, autocommit=True) as conn:
                row = conn.execute(
                    "SELECT committed_at FROM canonical.scope_key_version WHERE tenant_id = %s"
                    " AND scope_id = %s AND state = 'live'", (inst.cfg.tenant, scope)).fetchone()
            if row is None:
                raise UpmsError("not_found_or_unauthorized")
            if due_only and backup._now() < after(row[0], ROTATION_INTERVAL):
                return None
            return keys.rotate_scope_key(inst.committer, scope, hook=inst.failpoints.hit)

    @gateb_entry.guarded(lambda self: self.instance.cfg)
    def rotate_due(self):
        if self.closing.is_set():
            return
        inst = self.instance
        with connect(inst.core_conninfo, autocommit=True) as conn:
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
        active_writer = None

        def final_archive():
            nonlocal active_writer
            try:
                remaining = deadline - monotonic()
                if remaining <= 0 or not self.busy.acquire(timeout=remaining):
                    missed.set()
                    return
                try:
                    with gateb_entry.admit(self.instance.cfg, gateb_entry.Transaction.LAUNCH, blocking=False):
                        self.deadline = deadline
                        self.cancelled.clear()
                        active_writer = self.writer()
                        with active_writer._conn() as conn:
                            cfg = backup.current_config(conn, active_writer.tenant_id)
                        if cfg and cfg["targets"]:
                            self.hook("shutdown.before_archive")
                            active_writer.run()
                finally:
                    self.busy.release()
            except Cancelled:
                missed.set()
            except (UpmsError, OSError, psycopg.Error) as error:
                self.log("shutdown_archive", kind=type(error).__name__)
            finally:
                finished.set()

        threading.Thread(target=copy_context().run, args=(final_archive,), daemon=True).start()
        finished.wait(max(0, deadline - monotonic()))
        if not finished.is_set() or missed.is_set():
            self.cancelled.set()
            transfer = self.transfer
            if transfer is not None:
                transfer.abort()
            with gateb_entry.admit(self.instance.cfg, gateb_entry.Transaction.LAUNCH, blocking=False):
                self._record_timeout(active_writer)

    def _record_timeout(self, active_writer):
        writer = self.writer(controlled=False)
        # A final publication already admitted to the log may still be committing.
        # Let it finish before reading its outcome. Cancellation gates later writes.
        with active_writer.record_lock if active_writer is not None else nullcontext():
            attempt = active_writer.active_run if active_writer is not None else None
            if attempt is None:
                with writer._conn() as conn:
                    cfg = backup.current_config(conn, writer.tenant_id)
                if not cfg or not cfg["targets"]:
                    return
                identity, created = archive.new_archive_id(), backup._now()
                attempt = (identity, created, archive.archive_name(writer.instance, created, identity), cfg["targets"])
            identity, created, name, targets = attempt
            copies = {c["target_id"]: c for c in writer.copies() if c["archive_id"] == identity}
            for target in targets:
                copy = copies.get(target["target_id"])
                if copy is None:
                    writer._failed_attempt([target], archive_id=identity, name=name, cut_at=created.isoformat(),
                                           reason="shutdown_timeout")
                elif copy["attempt"] is None:
                    writer._transition(copy, "failed", may_exist=copy["may_exist"],
                                       failure="shutdown_timeout", attempt="failed")
