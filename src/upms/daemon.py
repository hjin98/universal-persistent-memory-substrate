"""``upmsd``: the memory core's process and its socket (D4 0.51 §3.1, §3.2, §4.2, §4.3; reading I-71).

``upmsd`` holds the single committer, authorization, the KMS client and the recovery-log
writer, and serves one Unix-domain socket. ``upms`` and ``upms-mcp`` hold no database
credential: they reach the memory only through this socket.

**The socket** (§3.2) is created with mode 0600 in a directory of mode 0700 that this user
owns. ``upmsd`` reads the peer's credentials (``SO_PEERCRED``) at accept and refuses a peer
with another user ID before reading anything from it.

**Authentication** (§4.2). The first frame is ``hello``, carrying the owner's credential and
the transmitter's (the ``cli`` or ``mcp`` service principal's). Both are authenticated
through the start-up gate (``credentials.Authenticator``, I-57); the owner's must be the
tenant's human user and the transmitter's a ``cli`` or ``mcp`` service principal. A failed
greeting closes the connection after its refusal.

The session-capture adapter uses the same greeting only when the applied configuration names
its service principal. That principal can call ``capture_turn``; the binding is absent in
the MCP-only profile.

**Operations.** ``OPERATIONS`` names every operation and the service principals that may call it:

- ``cli`` alone: the owner's direct entry (``capture_direct``, §8.1, with no session), the
  configuration, permissions, status, approval, backup, restore, keys, rebuild and the owner's
  answers about a deletion;
- ``mcp`` alone: ``session_open`` (§4.3), once per connection and under the configured session
  binding (profile §3.2: conservative, D-177), and ``save_note`` and ``add_rendering`` in that session;
- ``indexer`` alone: the ``index_*`` operations of the worker;
- ``capture`` alone: ``capture_turn``, for an existing owner session;
- ``cli`` and ``mcp``: the reads, checkpoints, coordination, corrections, suppression, redaction,
  deletion, and ``begin_send`` and ``end_send`` (§13.2) for a right this connection was handed.

An agent-facing answer (``delivery``) is the rendered envelope, the content if any, and for content
the release right. A refusal is itself a size-accounted envelope, except ``release_unavailable`` and
``release_revoked``.

**The send owner's process** (§13.2; reading I-81). At accept ``upmsd`` takes a process handle
on the peer (``SO_PEERPIDFD``, else ``pidfd_open`` on the peer's process ID). When a connection
closes, its rights still ``sending`` become ``uncertain``, and ``aborted`` once the handle
shows the process has exited; rights handed over but never begun are cancelled. Only a handle
bound to the peer (``SO_PEERPIDFD``) can show that; with the fallback or no handle, the rights
stay ``uncertain``.

While the file's digest is not the newest configuration revision (``pending``), ``upmsd``
serves ``ping`` and ``config_apply`` only; every other operation gets
``forbidden{reason: configuration_unapplied}`` (reading I-70).

Every refusal is a D4 §18 code with content-free fields. An unexpected exception closes the
connection and is logged by type and source site, never its message.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import select
import signal
import socket
import stat
import struct
import subprocess
import sys
import threading
import time
from collections import deque
from contextlib import ExitStack, contextmanager, nullcontext, suppress
from contextvars import copy_context
from datetime import datetime, timedelta, timezone
from itertools import batched
from pathlib import Path
from dataclasses import dataclass, field

import psycopg
from .db.serving import connect, is_outage, ServingDSN

from . import escalation, label_index, process, tokens
from . import embedding
from . import authz, barrier_times, capture, config, coordination, credentials, crypto, delivery, overview, reads, refsize
from . import gateb_b0d_lock, gateb_entry, gateb_lock, hostcheck, mirror, mount_io, resources
from . import archive_ops, backup, backup_work, canonical, deletion, history, keys, lifecycle, outbox, purge, release, sessions
from . import deferred_language, opening
from . import reconcile as archive_reconcile
from .archive import PIN_SECONDS
from . import search as retrieval
from . import upgrade_custody, upgrade_mark
from .checkpoint import task_name as _budget_task
from .committer import CommitResult, Committer, CommitterBusy, derive_request_key
from .db import migrate
from .errors import UpmsError, restore_diagnostic
from .ids import is_id, new_id
from .index_jobs import MODES, REBUILD_QUEUE_LIMIT, RETRY_REASONS, VERSIONS, IndexJobs, Job, worker_lock
from .logged import LoggedOperations
from .objectstore import ObjectStore, ObjectUnavailable, STAGING_EXPIRY_SECONDS
from .process import disable_dumps, exited as process_exited, identity as process_identity
from .protocol import ProtocolError, encode_frame, read_frame, request_id, send_frame
from .recovery_log import (CopyUnavailable, FileLogCopy, LogError, PositionConflict, RecoveryLog,
                           floor as log_floor, read_frames, reconcile, refusal as log_refusal)
from .replica import Standby, awaiting_proof, custody_window
from . import secondary_custody
from .restore import LOG_KEY_SECRET, handlers, status as restore_status
from . import restore as recovery

TRANSMITTERS = ("cli", "mcp")
MAX_TEXT_FIELD = 256          # integration names, builds, session keys


# The exit status of a daemon whose serving session was lost (contract 0.2, M5); distinct from 2
# (invalid configuration) and 3 (start refused). A supervisor restarts it; the restart passes M4 again.
FENCED_EXIT = 4
UNFIT_EXIT = 3      # the registry changed under a running daemon: a restart is refused for the same reason
REPLICA_WARNING_SECONDS = 300   # L0 waits so long for a replica that counted in this run (core §12.7)

def _log(event: str, **fields: object) -> None:
    """A content-free line on standard error."""
    parts = " ".join(f"{k}={v}" for k, v in fields.items())
    print(f"upmsd: {event} {parts}".rstrip(), file=sys.stderr, flush=True)


def _log_exception(event: str, error: Exception) -> None:
    """Report an exception class and source site without its message or local values."""
    trace, site = error.__traceback__, None
    while trace is not None:
        module = trace.tb_frame.f_globals.get("__name__", "")
        if module == "__main__":
            module = __spec__.name if __spec__ is not None else ""
        if module.startswith("upms."):
            site = f"{module}:{trace.tb_lineno}"
        trace = trace.tb_next
    _log(event, kind=type(error).__name__, **({"site": site} if site is not None else {}))


# ------------------------------------------------------------------ the instance

class Instance:
    """What ``upmsd`` holds for one configured instance. ``core_conninfo`` and ``kms`` default to
    the configuration's; tests pass a TCP connection and their own key store."""

    def __init__(self, cfg: config.Config, *, core_conninfo: str | None = None, kms=None, sizer=None,
                 failpoints: delivery.Failpoints | None = None, replica=None) -> None:
        self.cfg = cfg
        self._configured_session = core_conninfo is None
        self.core_conninfo = ServingDSN(core_conninfo or cfg.core_conninfo(), self.while_serving)
        self.kms = kms if kms is not None else crypto.LocalKeyStore(cfg.key_store, create=False)
        log_key = self.kms.get_secret(LOG_KEY_SECRET)
        if log_key is None:
            raise UpmsError("unauthenticated", cause="key")     # an instance without its log key is not ours
        self.committer = Committer(self.core_conninfo, cfg.tenant, self.kms, derive_request_key(log_key),
                                   data_dir=cfg.data_dir)
        self.committer.disk = resources.Disk(cfg.data_dir, cfg.allocation_bytes)
        self.replica = self.committer.replica = replica
        if replica is not None:
            replica.admitted_targets = {}
        if replica is not None and getattr(replica, "standby", None) is not None:
            replica.standby.conninfo = ServingDSN(replica.standby.conninfo, self.while_serving)
        self.committer.replica_protection = self.protection
        self._log_key = log_key
        self.logged: LoggedOperations | None = None
        self.purge: purge.Controller | None = None
        self.archives: archive_ops.ArchiveOperations | None = None
        self.backup_config_lock = threading.Lock()
        self._replica_retry_lock = threading.Lock()
        self._mirror_lock = threading.RLock()
        self._mirror_history = deque()
        self._replica_counted = None, 0     # the replica that last counted (core §12.7), and when
        self.start_block = UpmsError("recovery_log_unavailable")    # what holds the start (``_start_block``)
        self._mirror_outages = 0
        self._server_key: bytes | None = None
        self.places = credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)
        self.authenticator = credentials.Authenticator(self.core_conninfo, self.kms)
        self.store = ObjectStore(cfg.objects)
        self.failpoints = failpoints or delivery.Failpoints()
        self.index_jobs = IndexJobs(self.committer, self.store, model_directory=cfg.embedding_model_dir,
                                    hook=lambda name: self.failpoints.hit(name),
                                    served=embedding.VERSIONS[retrieval.served_embedding(cfg)],
                                    segment_cache_bytes=cfg.segment_cache_bytes)
        embedding.serve(cfg.tenant, self.index_jobs.served)
        if cfg.embedding_model_dir is not None:
            self.committer.label_model = embedding.LocalModel(cfg.embedding_model_dir)
        self.projection = overview.consumer(self.committer, self.store)
        self.index_outbox = outbox.index_consumer(self.index_jobs)
        # Without the pinned encoding, replies that need accounting cannot be sized (I-74).
        self.tokenizer_notice = None
        if sizer is None:
            try:
                sizer = refsize.ReferenceTokens(refsize.default_path(cfg.data_dir))
            except refsize.TokenizerUnavailable as error:
                self.tokenizer_notice = {"level": hostcheck.checker.WARN, "check": "tokenizer", "summary": str(error)}
                _log("tokenizer_unavailable")
        self.sizer = sizer
        if self.replica is not None:
            self.replica.hook = self.failpoints.hit
        self.delivery = (delivery.Delivery(self.committer, sizer, self.failpoints,
                                           allowance=cfg.task_content_ref, engine_ms=cfg.task_engine_ms)
                         if sizer is not None else None)
        self.repairs = capture.RepairList()
        # The serving session (migrate.serve; contract 0.2, M4): opened before any other session, the
        # registry checked on it. Every request, hello and canonical commit checks it first. No
        # upgrade can run while this process lives (it holds the runtime lock), so the session's
        # loss means the server went away, never that a migration ran under it.
        self._serving: psycopg.Connection | None = None
        # never_held, held, released (ended on purpose) or lost (contract 0.4, M5). A session can be
        # opened only from never_held or released; a held one found closed or failing is lost.
        self._serving_state = "never_held"
        self._serving_mutex = threading.Lock()
        # The fence (M5): one sticky transition, set however the loss is found. From then on every
        # frame is answered ``fenced``, the instance is never admitted again (a restore's reopening
        # included), and a serving daemon exits (``Daemon._watch_serving``).
        self.fenced = threading.Event()
        self._recover_payloads = True
        self.restore_pending = None

    @property
    def server_key(self) -> bytes:
        """The token key (§5.1), provisioned before this instance starts."""
        return self._server_key if self._server_key is not None else credentials.server_key(self.kms)

    def require_serving(self, *, registry: bool = True) -> None:
        """D4 §5.4 at the serving boundary: the serving session is alive and, unless ``registry`` is
        false, its registry is this code's. A session found lost, by a failed check or already
        closed, fences the instance for good (M5); one released on purpose is not serving."""
        with self.while_serving(registry=registry):
            pass

    @contextmanager
    def while_serving(self, *, registry: bool = False):
        """``require_serving``, then a short local effect that no fence can come before: a loss that another
        thread finds is recorded, and answered, only after it."""
        with self._serving_mutex:
            if self.fenced.is_set():
                raise UpmsError("fenced")
            conn = self._serving
            if self._serving_state != "held" or conn is None:
                raise UpmsError("fenced")             # released (stopping) or never held: not a loss
            if conn.closed:
                self._lose()
                raise UpmsError("fenced")
            try:
                if registry:
                    migrate.require_current(conn)
                else:
                    conn.execute("SELECT 1")
            except UpmsError:
                self.committer.unfit.set()            # upmsd exits (``Daemon._watch_registry``)
                raise
            except psycopg.Error:
                self._lose()
                raise UpmsError("fenced") from None
            yield

    def _lose(self) -> None:
        """The serving session is lost: the sticky transition (M5). Called under the mutex."""
        self._serving_state = "lost"
        self.fenced.set()
        if self._serving is not None:
            self._serving.close()

    def start(self) -> None:
        if hasattr(self.committer, "label_model"):
            self.committer.label_model.get()
        # A start that left a restore pending keeps its serving session; the restore's opening
        # starts again under the same session (its registry checked once more by ``require_serving``).
        held = self._serving_state == "held"
        if held:
            self.require_serving()                # a held session found closed is lost, never replaced
        else:
            self.hold_serving(self._own)
        try:
            self._start()
        except BaseException as error:
            try:
                if not is_outage(error):
                    raise
                self.require_serving(registry=False)
                raise _start_block(error) from None
            finally:
                if not held:
                    self.release_serving()

    def hold_serving(self, own=None) -> None:
        """§5.4 at admission (M4): open the serving session and check the registry on it, and with
        ``own`` that the store is this instance's."""
        with self._serving_mutex:
            if self.fenced.is_set() or self._serving_state == "lost":
                raise UpmsError("fenced")             # a fenced instance is never admitted again (M5)
            if self._serving_state == "held":
                if self._serving is None or self._serving.closed:
                    self._lose()                      # held and gone: lost, not reopened
                raise UpmsError("fenced")             # one serving session per instance
            try:
                self._serving = migrate.serve(str(self.core_conninfo), own)
            except psycopg.OperationalError as error:
                if not is_outage(error):
                    raise
                raise UpmsError("payload_unavailable", reason="database") from None
            self._serving_state = "held"

    def _own(self, conn) -> bool:
        """The session is on this instance: its tenant, in the configured database of the cluster in its data
        directory. Another cluster can hold a restored copy with the same tenant."""
        if self._configured_session and not (
                conn.execute("SELECT current_database()").fetchone() == (self.cfg.database,)
                and migrate.on_cluster(conn, self.cfg.pg_data)):
            return False
        return conn.execute("SELECT 1 FROM upms_meta.tenant WHERE tenant_id = %s",
                            (self.cfg.tenant,)).fetchone() is not None

    def release_serving(self) -> None:
        """End the serving session on purpose (the instance stops serving); not a fence."""
        with self._serving_mutex:
            if self._serving is not None:
                self._serving.close()
                self._serving = None
            if self._serving_state == "held":
                self._serving_state = "released"

    def _start(self) -> None:
        with connect(self.core_conninfo, autocommit=True) as c:
            pending = c.execute("SELECT restore_id, state FROM upms_meta.restore_state WHERE tenant_id = %s"
                                " AND state <> 'open' ORDER BY started_at DESC LIMIT 1",
                                (self.cfg.tenant,)).fetchone()
        if pending is not None:
            rid, state = pending
            if state == "loading":
                raise UpmsError("restore_incomplete", restore_id=rid, step="load", reason="load_interrupted")
            self.authenticator.start(self.places, hook=self.failpoints.hit)
            if state == "closed_unproven":
                self.restore_pending = rid
                return
            try:
                recovery._complete(core_conninfo=self.core_conninfo,
                                   places=recovery.Places(self.cfg.data_dir, self.cfg.key_store),
                                   restore_id=rid, hook=self.failpoints.hit)
            except UpmsError as error:
                # A block in step 3 pauses the restore (``restore_id``); every other one stops the start.
                if isinstance(error, LogError) or error.code != "recovery_log_unavailable" and (
                        error.code != "restore_incomplete" or "restore_id" not in error.fields):
                    raise
                self.require_serving(registry=False)
                _log("restore_replay_pending", code=restore_diagnostic(
                    log_refusal(error) if isinstance(error, CopyUnavailable) else error))
                self.restore_pending = rid
                return
        self.committer.acquire()
        archive_ops.archive_looks.start(self.core_conninfo, self.cfg.tenant, backup._now)
        if pending is None:
            self.authenticator.start(self.places, hook=self.failpoints.hit)
        with self.while_serving():
            local = FileLogCopy.open_local(self.cfg.local_log)
        local.while_serving = self.while_serving
        with connect(self.core_conninfo, autocommit=True) as conn:
            cfg = backup.current_config(conn, self.cfg.tenant)
            restored = conn.execute("SELECT restore_id FROM upms_meta.restore_state"
                                    " LEFT JOIN canonical.restore_record r USING (restore_id, tenant_id)"
                                    " WHERE tenant_id = %s AND state = 'open' ORDER BY r.commit_position DESC LIMIT 1",
                                    (self.cfg.tenant,)).fetchone()
            recorded = log_floor(conn, self.cfg.tenant)
        if cfg and cfg["replica_enabled"] and self.replica is None and restored:
            from .replica import Core

            remote = recovery.restore_remote(self.core_conninfo, self.cfg.tenant, restored[0])
            self.replica = self.committer.replica = Core(None, remote, None)
            self.replica.admitted_targets = {}
            self.committer.replica_protection = self.protection
        if self.replica is not None and self.replica.log_copy is not None:
            self.replica.log_copy.while_serving = self.while_serving
        remote = None
        if self.replica is not None:
            self.replica.startup_replay = True
            if restored:
                with connect(self.core_conninfo, autocommit=True) as conn:
                    self.replica.gate = awaiting_proof(conn, self.cfg.tenant, self.replica.binding())
        if cfg and cfg["replica_enabled"]:
            if self.replica is None:
                raise UpmsError("plan_invalid", reason="replica_unconfigured")
            with connect(self.core_conninfo, autocommit=True) as conn:
                secondary_custody.observe_configured(self.committer, conn, short=True)
            try:
                if self.replica.log_copy is None:
                    # A recovered source can prove the prefix while leaving the
                    # replacement instance without an off-site endpoint.
                    raise CopyUnavailable
                report = reconcile(self._log_key, local, self.replica.log_copy, known=recorded)
                recorded, known_digest = report.head, report.digest
                remote = self.replica.log_copy
            except CopyUnavailable as error:
                if error.copy == "local":
                    raise
                raw = local.raw()
                frames, end = read_frames(raw)
                if not frames or end != len(raw) or len(frames) < recorded:
                    raise LogError("cannot reconcile a missing or torn local log without the off-site copy",
                                   reason="invalid_local_prefix") from None
                recorded, known_digest = len(frames), hashlib.sha256(frames[-1]).hexdigest()
                self.replica.startup_pending = True
        else:
            report = reconcile(self._log_key, local, None, known=recorded)
            recorded, known_digest = report.head, report.digest
        log = RecoveryLog(self._log_key, local, remote, known=recorded, known_digest=known_digest)
        self.logged = LoggedOperations(self.committer, log,
                                       handlers(self.cfg.tenant, committer=self.committer,
                                                store=self.store, hook=lambda name: self.failpoints.hit(name)),
                                       hook=self.failpoints.hit, observed_at_start=bool(cfg and cfg["replica_enabled"]))
        self.logged.log.on_copy_failure = self._record_mirror
        self._server_key = credentials.server_key(self.kms)
        try:
            if self.replica is None:
                self.complete_key_destructions()
                self.logged.resolve_unresolved()
            else:
                self.retry_replica()
        except (OSError, ObjectUnavailable, UpmsError, psycopg.Error) as error:
            if is_outage(error):
                self.require_serving(registry=False)            # else M5 answers
            elif isinstance(error, psycopg.Error):
                raise
            # A later round retries what holds a replica's start.
            if (self.replica is None or not (self.replica.active or is_outage(error) and cfg and cfg["replica_enabled"])
                    or isinstance(error, LogError)
                    or self.start_block.code not in
                    ("replica_unavailable", "recovery_log_unavailable", "payload_unavailable")):
                raise
        self.purge = purge.Controller(self.logged, self.index_jobs, self.store, log=_log,
                                     hook=lambda name: self.failpoints.hit(name))
        if self.replica is None:
            self.recover_payloads()
        with connect(self.core_conninfo, autocommit=True) as conn:
            recovery_principal = conn.execute(
                "SELECT principal_id FROM canonical.principal WHERE tenant_id = %s AND service_name = 'recovery'",
                (self.cfg.tenant,)).fetchone()[0]
        self.archives = archive_ops.ArchiveOperations(self, recovery_principal, log=_log)
        self.archives.settle_looks()
        self.committer.settle_archive_work = lambda: self.archives.writer(controlled=False)._reconcile_attempts(None)
        with backup_work.custody(self.committer, clear=True, check_repository=False) as (problem, _):
            if problem:
                _log("staging_cleanup_pending", reason=problem[0])
        try:
            self.settle_exited()
        except UpmsError as error:              # whoever has to wait for such a send settles it again
            if error.code != "release_unavailable":     # the replica's failure
                raise
            _log("right_unsettled", kind=error.code)
        self.restore_pending = None

    def settle_exited(self):
        """Close what an earlier run of ``upmsd`` left open for a process that is gone: index attempts and
        sends. An attempt itself stays uncertain (D4 §9.2), and nothing is held against its input."""
        with connect(self.core_conninfo, autocommit=True) as conn:
            scopes = [scope for scope, in conn.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s",
                                                       (self.cfg.tenant,))]
        release.settle_exited(self.committer, scopes)

    def complete_key_destructions(self):
        keys.complete_destructions(self.committer)

    @property
    def payload_repairs(self):
        return self.repairs.snapshot()

    def recover_payloads(self):
        lifecycle.expire_stages(self.logged)
        with capture.payload_io():
            self.repairs.scan(lambda: capture.recover_publishes(self.committer, self.store))
        self._recover_payloads = False

    def recheck_repairs(self):
        """Take a listed text off the list once it can be read again (F-B33-06). No lock waits for the disk."""
        for revision, ref in self.payload_repairs.items():
            unit, digest, _ = capture.parse_payload_ref(ref)
            with suppress(OSError, ObjectUnavailable):
                self.store.get(unit, digest)
                self.repairs.resolved(revision, ref)

    def _record_mirror(self, seen=None, *, failed_check=None, since=None):
        """Keep the preceding observation as well as changes within the archive pin window. ``since`` counts the
        outages when the check began, because the clock can go back during it."""
        with self._mirror_lock:
            at = datetime.now(timezone.utc)
            if self._mirror_history and self._mirror_history[-1][0] > at:
                self._mirror_history.clear()   # the clock went back: these times no longer order anything
            last = self._mirror_history[-1][0] if self._mirror_history else None
            if not (seen and seen[-1]):
                self._mirror_outages += 1      # also one that comes too late for the history: a check still runs
            elif since not in (None, self._mirror_outages):
                return False                   # an outage was recorded during this check
            if failed_check is not None:
                binding, failed_at = failed_check
                if binding != mirror.generation(self.committer) or (last is not None and last > failed_at):
                    return
            self._mirror_history.append((at, seen))
            if seen and seen[-1] and self.replica.locally_ready(self.logged.log):
                self._replica_counted = seen[0], process.elapsed()
            floor = at - timedelta(seconds=PIN_SECONDS)
            while len(self._mirror_history) > 1 and self._mirror_history[1][0] < floor:
                self._mirror_history.popleft()
            return True

    def retry_replica(self):
        with self._replica_retry_lock:
            try:
                self._check_replica()
            except Exception as error:
                self.start_block = _start_block(error)
                self._record_mirror()
                raise

    def _check_replica(self):
        try:
            self.logged.retry_replica()
        finally:
            if self.replica.gated:          # whatever failed above, a refusal can name the first part that lacks
                with suppress(psycopg.Error), connect(self.core_conninfo, autocommit=True) as conn:
                    self.replica.observe(conn, self.cfg.tenant, self.logged.log, self.kms,
                                         Standby.head(conn, self.cfg.tenant))
        if self._recover_payloads:
            self.complete_key_destructions()
            self.recover_payloads()
        self.replica.startup_replay = False
        if (self.replica.active and getattr(self.replica, "admitted_targets", None) is not None
                and not self.replica.custody_ready()):
            raise UpmsError("replica_unavailable")
        binding = mirror.generation(self.committer)
        if binding is None:
            self._record_mirror()
            return
        secondary = binding.store
        tenant, log, gated = self.cfg.tenant, self.logged.log, self.replica.gated
        with connect(self.core_conninfo, autocommit=True) as conn:
            window = custody_window(conn, tenant)
            targets = self.replica.targets()

            def same_generation():
                return (binding == mirror.generation(self.committer) and self.replica.targets() == targets
                        and custody_window(conn, tenant)[0] == window[0])

            def look():
                began, since = datetime.now(timezone.utc), self._mirror_outages
                head, frontier = Standby.head(conn, tenant), log.frontier
                return began, since, head, frontier, mirror.current(conn, tenant, secondary, head[0])

            def observe(checked):
                ended = max(began, datetime.now(timezone.utc))
                return self._record_mirror((binding, window[0], head[0], began, ended, checked), since=since)

            began, since, head, frontier, healthy = look()
            if not healthy:
                observe(False)
                self.repairs.scan(lambda: capture.recover_publishes(self.committer, self.store, binding=binding))
                for batch in batched(sorted(mirror.tombstones(conn, tenant)), 32):
                    if not mirror.disk(secondary, secondary.has_copy, set(batch)):
                        continue
                    units = {unit for unit in batch if mirror.disk(secondary, secondary.has_copy, {unit})}
                    if units:
                        @contextmanager
                        def admit():
                            with self.committer._commit_lock:
                                if not same_generation():
                                    raise mirror.SwitchedOff
                                yield

                        try:
                            mirror.purge(secondary, units, admit=admit)
                        except mirror.SwitchedOff:
                            return
                began, since, head, frontier, healthy = look()

            if gated and healthy:
                proof = self.replica.observe(conn, tenant, log, self.kms, head, mirror=True)
                checked = all(proof[2:])
            else:
                checked = (healthy and frontier is not None and self.replica.status(
                    conn, tenant, log, self.kms, through=head, log_through=frontier) == "core_synchronized")

            def covers_cut():
                current, now = log.frontier, Standby.head(conn, tenant)
                if not same_generation() or current is None or frontier is None:
                    return False
                if gated:                       # the proof is of this very cut and replacement, and of nothing later
                    return now == head and current[:2] == frontier[:2] and proof.binding == self.replica.binding()
                return now[0] >= head[0] and (current[0] > frontier[0] or current[:2] == frontier[:2])

            if checked:
                checked = purge.resynchronized(self.committer, secondary=secondary, window=window,
                                               through=head[0],
                                               verify=lambda: covers_cut() and custody_window(conn, tenant) == window)
            if checked:
                mirror.disk(secondary, secondary.check_available)
            with self.committer._commit_lock, self._mirror_lock:    # an outage is noted before this, or after it
                checked = checked and covers_cut()
                if observe(checked) and checked and gated:
                    with conn.transaction():    # kept before the refusals end, so that no restart brings them back
                        conn.execute("SET LOCAL synchronous_commit = local")
                        conn.execute("UPDATE upms_meta.restore_state SET proved_secondary = %s WHERE restore_id = %s",
                                     (proof.binding, self.replica.gate))
                    self.replica.gate = None

    def protection(self, conn, now=None, *, historical=None):
        from .restore_command import restore_custody

        historical = now is not None if historical is None else historical
        tenant = self.cfg.tenant
        core = core_position = None
        if now is None and self.replica is not None:
            binding = mirror.generation(self.committer)
            head = Standby.head(conn, tenant)
            core = self.replica.status(conn, tenant, self.logged.log, self.kms)
            if core == "core_synchronized":
                core_position = head[0]
            elif binding is not None:
                self._record_mirror(failed_check=(binding, datetime.now(timezone.utc)))
        at = now or datetime.now(timezone.utc)
        position_at_read = Standby.head(conn, tenant)[0]
        with self._mirror_lock:
            counted, since = self._replica_counted
            seen = next((evidence for when, evidence in reversed(self._mirror_history)
                         if when <= at and (evidence is None or not evidence[-1] or evidence[2] <= position_at_read)), None)
            latest = self._mirror_history[-1][1] if self._mirror_history else None
            if not historical and (latest is None or not latest[-1]):
                seen = latest
        generation = mirror.generation(self.committer)
        lately = counted is not None and counted == generation and 0 <= process.elapsed() - since < REPLICA_WARNING_SECONDS
        observation = None
        synchronized = False
        if seen is not None:
            binding, disabled, position, began, ended, checked = seen
            if (ended <= at and binding == generation
                    and disabled == custody_window(conn, tenant)[0] and position <= position_at_read):
                observation = {"position": position, "started_at": began.isoformat(), "checked_at": ended.isoformat(),
                               "state": "verified" if checked else "incomplete"}
                synchronized = checked and (historical or lately) and self.replica.locally_ready(self.logged.log)
        archived = self.archives
        result = backup.protection(conn, tenant, now=at, replica_core=core, replica_synchronized=synchronized,
                                   replica_observation=observation, replica_counted_lately=lately,
                                   historical=historical, brief=now is not None and not historical,
                                   writer=archived.writer(controlled=False) if archived and not historical else None)
        if core is not None:
            result["replica_core_checked_at"] = at.isoformat()
            if core_position is not None:
                result["replica_core_checked_position"] = core_position
        if observation is not None:
            result["mirror_seen_seconds_ago"] = int((at - began).total_seconds())
        custody = restore_custody(self.cfg.data_dir)
        if custody:
            result["restore_custody"] = custody
        return result

    def configuration_applied(self) -> bool:
        with connect(self.core_conninfo, autocommit=True) as c:
            row = config.latest_revision(c, self.cfg.tenant)
        return row is not None and row[1] == self.cfg.digest

    def close(self) -> None:
        if getattr(self.replica, "mirror_path", None) is not None:
            self.replica.close_owned_mirror()
        repository = getattr(self.replica, "backups", None)
        if repository is not None:
            repository.io.close()
        self.index_jobs.segment_cache.close()
        self.committer.key_cache.close()
        self.committer.close()
        self.release_serving()


# ------------------------------------------------------------------ peers

@dataclass(frozen=True)
class Peer:
    pid: int
    uid: int
    gid: int


SO_PEERPIDFD = getattr(socket, "SO_PEERPIDFD", 77)       # Linux 6.5 and later


class ProcessHandle:
    """A handle on the peer's process, taken at accept: ``wait`` returns once it has exited.

    ``bound`` is true only for ``SO_PEERPIDFD``, which the kernel binds to the process that
    connected. The fallback, ``pidfd_open`` on the process ID ``SO_PEERCRED`` reported, may
    name another process if that ID was reused in between, so its exit is not taken as the
    peer's: a right it would settle stays ``uncertain`` (reading I-81)."""

    def __init__(self, fd: int, bound: bool) -> None:
        self.fd = fd
        self.bound = bound

    @classmethod
    def of(cls, sock: socket.socket, pid: int) -> "ProcessHandle | None":
        try:
            return cls(sock.getsockopt(socket.SOL_SOCKET, SO_PEERPIDFD), True)
        except OSError:
            pass
        try:
            return cls(os.pidfd_open(pid), False)
        except (OSError, AttributeError):
            return None

    def wait(self, timeout: float | None = None) -> bool:
        p = select.poll()
        p.register(self.fd, select.POLLIN)
        return bool(p.poll(None if timeout is None else int(timeout * 1000)))

    def close(self) -> None:
        try:
            os.close(self.fd)
        except OSError:
            pass


def _start_block(error):
    """The step that holds the start of an instance without a gate, by its own name (D4 §§14.2, 18): the log, the key
    service, a payload, the database or the replica. A fault that has no name of its own keeps the replica from being ready."""
    if isinstance(error, UpmsError):
        return UpmsError(error.code, **{k: v for k, v in error.fields.items() if k == "reason"})
    if is_outage(error):
        return UpmsError("payload_unavailable", reason="database")
    return UpmsError("replica_unavailable")


def peer_credentials(sock: socket.socket) -> Peer:
    raw = sock.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
    pid, uid, gid = struct.unpack("3i", raw)
    return Peer(pid, uid, gid)


# ------------------------------------------------------------------ one connection

@dataclass
class Connection:
    """One authenticated connection's state and its request handling."""

    daemon: "Daemon"
    peer: Peer
    connection_id: str = field(default_factory=new_id)
    owner: str | None = None
    transmitter: str | None = None
    transmitter_name: str | None = None
    session_id: str | None = None
    process: ProcessHandle | None = None
    rights: set = field(default_factory=set)
    _home: str | None = None
    index_job: Job | None = field(default=None, repr=False)
    _close_after_reply: bool = field(default=False, init=False, repr=False)
    indexing_deferred: bool = False
    index_lane: tuple[str, float] | None = field(default=None, repr=False)
    index_lock: psycopg.Connection | None = field(default=None, repr=False)
    index_staging: ExitStack = field(default_factory=ExitStack, repr=False)
    index_attempt: str | None = None
    EXIT_SECONDS = 0.5
    _process_id: str | None = None
    _kit_public: tuple | None = field(default=None, repr=False)
    _accounted: UpmsError | None = field(default=None, init=False, repr=False)

    @property
    def process_id(self) -> str:
        """The peer process's identity, first read while it holds the connection open (§13.2)."""
        if self._process_id is None:
            self._process_id = process_identity(self.peer.pid)
        return self._process_id

    # -------------------------------------------------- hello
    def hello(self, frame: dict) -> dict:
        """Authenticate both credentials, or ``unauthenticated`` and nothing else."""
        with gateb_entry.admit(self.daemon.instance.cfg):
            return self._admitted_hello(frame)

    def _admitted_hello(self, frame):
        inst = self.daemon.instance
        inst.require_serving()          # before any credential or canonical read (F-S16CM3-01)
        if frame.get("op") == "indexer_hello":
            return self._indexer_hello(frame)
        try:
            if frame.get("op") != "hello" or set(frame) != {"op", "owner_credential", "transmitter_credential"}:
                raise ValueError
            owner_secret = bytes.fromhex(frame["owner_credential"])
            transmitter_secret = bytes.fromhex(frame["transmitter_credential"])
        except (ValueError, TypeError):
            raise UpmsError("unauthenticated") from None
        owner = inst.authenticator.authenticate(owner_secret)
        transmitter = inst.authenticator.authenticate(transmitter_secret)
        with connect(inst.core_conninfo, autocommit=True) as c:
            kinds = dict(c.execute(
                "SELECT principal_id, coalesce(service_name, principal_kind) FROM canonical.principal"
                " WHERE tenant_id = %s AND principal_id = ANY(%s)",
                (inst.cfg.tenant, [owner, transmitter])).fetchall())
        name = kinds.get(transmitter)
        is_adapter = name == "capture" and transmitter == inst.cfg.capture_adapter_principal
        if kinds.get(owner) != "human" or (name not in TRANSMITTERS and not is_adapter):
            raise UpmsError("unauthenticated")
        self.owner, self.transmitter, self.transmitter_name = owner, transmitter, name
        return {"principal": owner, "transmitter": self.transmitter_name,
                "connection_id": self.connection_id}

    def _indexer_hello(self, frame: dict) -> dict:
        from .index_jobs import worker_build

        inst = self.daemon.instance
        try:
            if "credential" not in frame or set(frame) - {"op", "credential", "build"}:
                raise ValueError
            principal = inst.authenticator.authenticate(bytes.fromhex(frame["credential"]))
        except (ValueError, TypeError):
            raise UpmsError("unauthenticated") from None
        with connect(inst.core_conninfo, autocommit=True) as c:
            if c.execute("SELECT service_name FROM canonical.principal WHERE tenant_id = %s AND principal_id = %s",
                         (inst.cfg.tenant, principal)).fetchone() != ("indexer",):
                raise UpmsError("unauthenticated")
        if frame.get("build") != worker_build():
            _log("index_worker_refused", reason="worker_build_mismatch")
            raise UpmsError("schema_unsupported", reason="worker_build_mismatch")
        self.transmitter, self.transmitter_name = principal, "indexer"
        return {"transmitter": "indexer"}

    # -------------------------------------------------- requests
    def handle(self, frame: dict) -> dict:
        """One request frame's answer. ``ProtocolError`` closes the connection."""
        rid = request_id(frame)
        op, args = frame.get("op"), frame.get("args", {})
        inst = self.daemon.instance
        barrier = op in ("correct", "redact", "delete_confirm", "add_restriction_tag", "suppress",
                         "set_permissions", "set_scope_config", "set_session_grant", "restore_resolve")
        times = barrier_times.Times(op, _log) if barrier else None
        # A request is one attempt, and so are all those of one index job (D4 §15). Maintenance takes unit by unit.
        with (nullcontext() if str(op).startswith(("backup_", "restore_"))
              and op not in ("restore_resolve", "restore_review", "backup_config_set") else
              inst.committer.key_cache.attempt(self.index_job and self.index_job.attempt)) as attempt, (
              inst.committer.barrier_request() if barrier else nullcontext()), (
              times.measured() if barrier else nullcontext()):
            if attempt is not None and isinstance(args, dict):
                attempt.request = args.get("request_id")
            while True:
                try:
                    reply = self._dispatch(frame, rid, op, args)
                except release.RetryReply:
                    continue
                if barrier and ((refused := reply.get("error") or times.refused) or times.cleared is not None):
                    times.report(refused or "acknowledged")     # without either, no barrier was asked for
                return reply

    def _dispatch(self, frame, rid, op, args):
        inst, self._accounted = self.daemon.instance, None
        admitted = False
        restore_operation = op in (*RESTORE_CONTROLS, "restore_resolve")
        try:
            if inst.fenced.is_set():
                raise UpmsError("fenced")             # before any other check (contract 0.4, M5)
            if not isinstance(op, str) or not isinstance(args, dict) or set(frame) - {"id", "op", "args"}:
                raise UpmsError("plan_invalid", reason="frame")
            handler = OPERATIONS.get(op)
            if handler is None:
                raise UpmsError("unsupported_in_slice", operation="unknown")
            allowed, fn = handler
            if self.transmitter_name not in allowed:
                if op == "backup_reconcile" or (op == "deletion_attest" and args.get("kind") == "attest_copy"):
                    raise UpmsError("forbidden", reason="reauthentication_required")
                raise UpmsError("forbidden", reason="transmitter")
            pending = self.daemon.instance.restore_pending
            if op != "ping":
                # An admitted connection is served only while the serving session is alive and the
                # registry stays this code's (D4 §5.4: an unknown version is never read;
                # F-S16CM2-06, F-S16CM3-01). ``ping`` reads only in-process state.
                inst.require_serving()
            admitted = True
            if op == "hostcheck":
                return {"id": rid, "result": fn(self, args)}
            if pending is not None and op not in ("status", *RESTORE_CONTROLS):
                return self._early_refusal(rid, op, args, self._restore_refusal(pending), closed=True)
            if pending is None and op not in ("ping", "config_apply") and not self.daemon.configured():
                return self._early_refusal(rid, op, args, UpmsError("forbidden", reason="configuration_unapplied"))
            replica = inst.replica
            gated = replica is not None and replica.gated
            inventory_only = op == "backup_inventory" and args.get("rescan", False) is False
            if ((gated or replica is not None and replica.startup_replay)
                    and op not in ("ping", "status", "backup_status", "backup_config_set") and not inventory_only):
                if replica.log_conflicted:
                    return self._early_refusal(rid, op, args,
                                               UpmsError("recovery_log_unavailable", reason="log_conflict"),
                                               conflicted=True)
                if gated and op not in RESTORE_CONTROLS:
                    return self._early_refusal(rid, op, args, UpmsError("replica_unavailable", **replica.lacking()))
                if not gated:
                    return self._early_refusal(rid, op, args, inst.start_block)
            if (inst.delivery is None and (op in SELF_ACCOUNTED or _bare_entry(op, args))
                    and not (op in RESTORE_CONTROLS and (pending is not None or gated))):
                raise UpmsError("release_unavailable")
            _check_wire_depth(args)
            # Checkpoints bind malformed input, the scheduler accepts fractional times,
            # and lifecycle controls already validate their logical arguments.
            if op not in ("save_checkpoint", "index_schedule", *LIFECYCLE_WRITES):
                _check_wire_args(op, args)
            task = args.get("task_ref")
            if (self.transmitter_name == "mcp" and isinstance(task, str)
                    and _utf8(task)
                    and inst.delivery is not None and not delivery.task_ref_fits(inst.delivery.sizer, task)):
                # Every agent operation: a reference whose JSON string exceeds the bound could not ride
                # in a next call inside the envelope (SC-I11AR6-01, F-I11AR6-02).
                return {"id": rid, "result": self._refusal(self._caller(), op,
                                                           UpmsError("plan_invalid", reason="task_ref"), None)}
            if op in CAPTURE_WRITES:
                with self.daemon.processing.capture():
                    return {"id": rid, "result": self._answer(op, fn, args)}
            approved = None
            if op in escalation.READS and "approval_ref" in args:
                if self.transmitter_name != "mcp":
                    raise UpmsError("plan_invalid", reason="approval_ref")
                caller = self._caller()
                try:
                    if set(args) - {"approval_ref", "task_ref"}:
                        raise UpmsError("plan_invalid", reason="approval_ref")
                    approved = escalation.consume(inst.delivery, caller, op, _budget_task(task),
                                                  args["approval_ref"])
                except UpmsError as error:
                    return {"id": rid, "result": self._refusal(caller, op, error, None)}
                args = {**approved["arguments"], **({"task_ref": task} if task is not None else {})}
            # A search opens the stored plan that it is given before its delivery begins.
            stored = op == "search" and not args.keys().isdisjoint(("plan_ref", "continuation_token"))
            current = escalation.arguments.set(args)
            capability = escalation.grant.set(approved)
            try:
                with inst.committer.reading() if stored else nullcontext():
                    return {"id": rid, "result": self._answer(op, fn, args)}
            finally:
                escalation.grant.reset(capability)
                escalation.arguments.reset(current)
        except (LogError, CopyUnavailable) as error:
            return self._error_reply(rid, op, args, log_refusal(error) if restore_operation else error)
        except UpmsError as error:
            if admitted and error.code == "fenced" and self.transmitter_name == "mcp" and op in escalation.READS:
                error = UpmsError("release_unavailable")
            return self._error_reply(rid, op, args, error)
        except psycopg.Error as error:
            try:
                failure = self._database_error(error, op, reissue=op == "restore_resolve" and args.get("choice") == "reissue")
            except UpmsError as refused:
                return self._error_reply(rid, op, args, refused)
            return self._error_reply(rid, op, args, failure, outage=True)

    def _restore_refusal(self, pending):
        inst = self.daemon.instance
        try:
            with reads.read_snapshot(inst.core_conninfo) as conn:
                state, interval = conn.execute("SELECT state, unproven_interval FROM upms_meta.restore_state"
                                               " WHERE restore_id = %s", (pending,)).fetchone()
        except psycopg.Error as error:
            if not is_outage(error):
                raise
            inst.require_serving(registry=False)
        else:
            if state == "closed_unproven":
                return UpmsError("restore_unproven", restore_id=pending, interval=recovery.interval_json(interval))
        return UpmsError("restore_incomplete", restore_id=pending)

    def _early_refusal(self, rid, op, args, error, *, closed=False, conflicted=False):
        """An admission refusal under §§13.1 and 18, before any operation result exists."""
        try:
            if self.transmitter_name == "cli":
                if (op in OWNER_REAUTHENTICATED
                        or op == "deletion_attest" and args.get("kind") == "attest_copy"):
                    self._backup_reauthenticate(args)
                else:
                    self._backup_owner()
                if closed and error.code == "restore_incomplete" and op in ENVELOPES:
                    caller = authz.Caller(self.owner)
                    return {"id": rid, "result": self._closed_refusal(caller, op, args, error)}
            elif op == "capture_turn" or self._agent_accounts(op):
                if conflicted:
                    if op == "capture_turn":
                        self._capture_turn_caller(args)
                    raise UpmsError("release_unavailable")
                if op == "capture_turn" and not closed:
                    try:
                        self._capture_turn_input(args)
                    except UpmsError as invalid:
                        error = invalid
                return self._error_reply(rid, op, args, error, closed=closed)
            elif (closed or conflicted) and self.transmitter_name == "mcp" and op in ENVELOPES:
                self._caller()                  # no session can receive the refusal
            return {"id": rid, **error.to_dict()}
        except UpmsError as refused:
            return {"id": rid, **refused.to_dict()}

    def _agent_accounts(self, op):
        return (self.transmitter_name == "mcp" and self.session_id is not None
                and op not in ("ping", "begin_send", "end_send"))

    def _error_reply(self, rid, op, args, error, *, closed=False, outage=False):
        if not isinstance(op, str) or op not in OPERATIONS:
            op = "unknown"                      # a name that this code does not know is not written down
        try:
            args = args if isinstance(args, dict) else {}
            if error.code not in UNACCOUNTED_ERRORS and error is not self._accounted:
                if op == "capture_turn" and self.transmitter_name == "capture":
                    caller = self._capture_turn_caller(args)
                    if closed:
                        self._closed_refusal(caller, op, args, error, bare=True)
                    self._refusal(caller, op, error, None, bare=True)
                if self._agent_accounts(op) or outage and op in ENVELOPES:
                    caller = self._caller() if self.transmitter_name == "mcp" else authz.Caller(self.owner)
                    result = (self._closed_refusal(caller, op, args, error) if closed else
                              self._refusal(caller, op, error, args.get("task_ref")))
                    return {"id": rid, "result": result}
                if (outage and (op in LOG_WRITERS or op == "restore_resolve" and "choice" in args
                                or op == "restore_review" and "request_id" in args)
                        or op in ("restore_review", "backup_config_set")
                        and (getattr(error, "_validate_reply", None) is not None or isinstance(error, LogError))):
                    self._refusal(authz.Caller(self.owner), op, error, None, bare=True)
        except UpmsError as refused:
            error = refused
        return {"id": rid, **error.to_dict()}

    def _database_error(self, error, op=None, *, reissue=False):
        inst = self.daemon.instance
        try:
            inst.require_serving(registry=False)
        except UpmsError:
            if inst.fenced.is_set() and self.transmitter_name == "mcp" and op is not None:
                raise UpmsError("release_unavailable") from None
            raise
        if is_outage(error):
            if self.transmitter_name == "indexer" or op in ("begin_send", "end_send"):
                self._close_after_reply = True
            return UpmsError("payload_unavailable", reason="database")
        if reissue:
            raise UpmsError("release_unavailable") from None
        raise error

    def _answer(self, op, fn, args):
        """The operation's reply. An acknowledgement that goes out without an envelope has its entry first (§13.1)."""
        if not _bare_entry(op, args):
            return fn(self, args)
        inst, before = self.daemon.instance, self.session_id
        try:
            reply = fn(self, args)
        except UpmsError as error:
            if (error is self._accounted
                    or not isinstance(error, crypto.LeaseEnded) and "result_available" not in error.fields):
                raise
            return self._refusal(authz.Caller(self.owner), op, error, None, bare=True)
        if ("reissue_confirmation" in reply                 # its page has a release record
                or op in RESTORE_CONTROLS and (inst.restore_pending is not None
                                             or inst.replica is not None and inst.replica.gated)):
            return reply
        session = None
        if op == "capture_turn":
            session = args.get("session_id")
            if session is not None and reply["outcome"] == "void":
                try:
                    self._capture_turn_caller(args)
                except UpmsError as error:
                    if error.code != "not_found_or_unauthorized":
                        raise
                    return reply                          # a refusal before the turn was attributable
        try:
            return self._acknowledged(op, reply, session)
        except UpmsError:
            self.session_id = before                        # the same request opens the session again
            if op == "restore_prepare_live":                # and prepares again; until then this instance serves
                self.daemon.restore_replacement_ready.clear()
                self.daemon.cancel_quiesce()
            raise

    def _acknowledged(self, op, receipt, session=None, validate=None):
        """``receipt``, bare, once its entry stands."""
        caller = authz.Caller(self.owner, session)
        try:
            self._acknowledge(caller=caller, operation=op, task_ref=None, result=receipt, bare=True, validate=validate)
        except crypto.LeaseEnded as late:
            return self._refusal(caller, op, late, None, bare=True)
        return receipt

    # -------------------------------------------------- operations
    def op_ping(self, args: dict) -> dict:
        return {"configured": self.daemon.configured()}

    def op_hostcheck(self, args: dict) -> dict:
        if args:
            raise UpmsError("plan_invalid", reason="argument")
        self._backup_owner()
        return self.daemon.host_checks.check()

    def op_explain_capture(self, args: dict) -> dict:
        if args:
            raise UpmsError("plan_invalid", reason="argument")
        return {"categories": sorted(capture.NEVER_STORE),
                "method": "deterministic pattern matching",
                "coverage": "Sensitive content outside the declared patterns can be stored."}

    def op_status(self, args: dict) -> dict:
        if args:
            raise UpmsError("plan_invalid", reason="argument")
        inst = self.daemon.instance
        with reads.read_snapshot(inst.core_conninfo) as conn:
            now, = conn.execute("SELECT statement_timestamp()").fetchone()
            cut = _, _, processing = self.daemon.processing.cut()       # nothing below reads a clock for the work lines
            tenant = inst.committer.tenant_id
            result = restore_status(conn, tenant, inst.logged)
            owner = self.owner == backup._owner(conn, tenant)
            if owner:
                result["hostcheck"] = self.daemon.host_checks.status()
            if inst.restore_pending is not None:
                if not owner:
                    raise UpmsError("forbidden")
                return result
            result["disk"] = inst.committer.disk.status()
            queued = inst.index_jobs.pending_requests(conn)
            work = inst.index_jobs.work(conn=conn, now=now)
            result["queue_depth"] = {"index": len(work), "explicit_rebuilds": queued}
            result["processing"] = processing
            if owner:
                if authz.pilot_owner(conn, tenant, authz.Caller(self.owner)):
                    result["live_inventory"] = resources.live_inventory(conn, tenant)
                result["opening"] = opening.status(conn, tenant)
                due = inst.index_jobs.outstanding(conn, now, purge.held_scopes(conn, tenant))
                processing.update(self.daemon.processing.due_work(due, now, cut))
            else:
                result["processing"].pop("worker_ends", None)
            result["processing"]["deferred"] = (queued >= REBUILD_QUEUE_LIMIT
                                                 or bool(work) and result["disk"]["state"] == "disk_reserve"
                                                 or result["processing"]["index_in_flight"] == 2
                                                 or bool(work) and result["processing"]["capture_in_flight"] > 0)
            # The queue alone does not show that nothing works on it (F-M-01).
            if not work:
                result["processing"]["waiting_without_worker_seconds"] = 0
            result["coverage"] = {"unindexed_spans": {
                tier: inst.index_jobs.unprocessed_spans(conn, tier) for tier in VERSIONS}}
            if owner:
                if inst.delivery is not None:
                    result["overview_cutoffs"] = dict(inst.delivery.cutoffs)
                result["coverage"]["deferred_language"] = deferred_language.waiting(conn, tenant)
            if not inst.cfg.embedding_model_dir:
                result["a"] = {scope: "unavailable" for scope in result["a"]}
            result["coverage"]["embedding_version"] = inst.index_jobs.served.identity
            result["storage_growth_by_month"] = [
                {"month": month, "records": records, "retained_payload_bytes": int(payload_bytes)}
                for month, records, payload_bytes in conn.execute(
                    "SELECT to_char(r.committed_at AT TIME ZONE 'UTC', 'YYYY-MM'), count(*),"
                    " coalesce(sum(e.payload_bytes),0) FROM canonical.record r"
                    " LEFT JOIN canonical.event e USING (tenant_id, revision_id)"
                    " WHERE r.tenant_id = %s GROUP BY 1 ORDER BY 1", (tenant,))]
            result["purge_debt"] = purge.debt(conn, tenant)
            result["protection"] = inst.protection(conn)
            if inst.replica is not None and inst.replica.backups is not None:
                result["physical_backup"] = inst.replica.backups.status(conn, tenant)
            result["scope_key_rotation"] = archive_ops.rotation_status(conn, tenant)
            result.update(deletion.scheduled(conn, tenant, authz.Caller(self.owner)))
            result["integration_defects"] = {"missing_declarations": conn.execute(
                "SELECT count(*) FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
                " WHERE e.tenant_id = %s AND e.witness_principal = %s"
                " AND channel = 'captured_turn' AND declarations_state = 'missing'"
                " AND 'M' = ANY(r.source_classes)",
                (tenant, self.owner)).fetchone()[0]}
            if owner:
                revisions = conn.execute(
                    "SELECT revision_id FROM canonical.event WHERE tenant_id = %s AND witness_principal = %s"
                    " AND revision_id = ANY(%s) ORDER BY revision_id", (tenant, self.owner, list(inst.payload_repairs)))
                # A disk that hangs must not stop the status (F-B33-06).
                result["payload_repairs"] = [{"revision_id": revision, "state": "payload_unavailable"}
                                             for revision, in revisions]
                result["payload_repairs_label"] = "Last checked"
            return result

    def op_restore_acknowledge(self, args):
        if set(args) != {"restore_id", "credential", "reason", "confirmed"} or args["confirmed"] is not True:
            raise UpmsError("plan_invalid", reason="restore_confirmation")
        inst = self._backup_reauthenticate(args)
        with self.daemon.restore_lock:
            result = recovery.acknowledge_unproven(
                args["restore_id"], core_conninfo=inst.core_conninfo, data_dir=inst.cfg.data_dir,
                confirm_warning=lambda _: True, auth=inst.authenticator,
                owner_credential=bytes.fromhex(args["credential"]), hook=inst.failpoints.hit, cfg=inst.cfg)
            self.daemon.restore_opened(result)
            return result

    def op_restore_attest_continuity(self, args):
        if (set(args) != {"restore_id", "credential", "reason", "candidate_digest", "answer"}
                or args["answer"] not in ("yes", "unknown")):
            raise UpmsError("plan_invalid", reason="continuity_attestation")
        inst = self._backup_reauthenticate(args)
        with self.daemon.restore_lock:
            result = recovery.attest_continuity(
                args["restore_id"], cfg=inst.cfg, core_conninfo=inst.core_conninfo, auth=inst.authenticator,
                owner_credential=bytes.fromhex(args["credential"]), candidate_digest=args["candidate_digest"],
                answer=args["answer"], hook=inst.failpoints.hit)
            self.daemon.restore_opened(result)
            return result

    def op_restore_resolve(self, args):
        inst = self._backup_reauthenticate(args)
        if set(args) - {"target_offset"} == {"position", "credential", "reason"}:
            position, offset = args["position"], args.get("target_offset", 0)
            if type(position) is not int or type(offset) is not int or offset < 0:
                raise UpmsError("plan_invalid", reason="not_restore_unresolved")
            entry = inst.logged.log.entry(position)
            decision = inst.logged.log.resolved().get(position)
            if entry is None or (position not in inst.logged.unresolved
                    and (decision is None or decision.body["kind"] != "disposition")):
                raise UpmsError("plan_invalid", reason="not_restore_unresolved")
            targets = entry.body["needed_refs"]
            if entry.body["kind"] in ("deletion_schedule", "deletion_barrier"):
                targets = entry.body["replayable_state"].get("targets", targets)
            end = offset + 5000
            return {"position": position, "kind": entry.body["kind"], "targets": targets[offset:end],
                    **({"target_offset": end} if end < len(targets) else {})}
        if set(args) - {"request_id"} != {"position", "credential", "reason", "choice"}:
            raise UpmsError("plan_invalid", reason="resolution_arguments")
        position, choice = args["position"], args["choice"]
        request = args.get("request_id")
        # The CLI supplies the previous resolution binding so an in-flight request can resume.
        if not (type(position) is int and choice in ("set_aside", "reissue")
                and request == f"resolve:{position}:{choice}"):
            request = _request(args)
        try:
            reply = recovery.resolve(inst.logged, auth=inst.authenticator,
                                     owner_credential=bytes.fromhex(args["credential"]),
                                     position=position, choice=choice, request_id=request)
        except UpmsError as error:
            if error.code not in ("pending", "barrier_deadline_failed", "payload_unavailable", "replica_unavailable",
                                  "recovery_log_unavailable"):
                raise
            if isinstance(error, (LogError, CopyUnavailable)):
                error = log_refusal(error)              # as it goes out, so that its entry has its size
            return self._refusal(authz.Caller(self.owner), "restore_resolve", error, None, bare=True)
        preview = reply.pop("reissue_confirmation", None)
        if preview is not None:
            page = deletion.preview_page(
                inst.delivery, inst.server_key, authz.Caller(self.owner), preview["scope"], self.connection_id,
                str(self.peer.pid), {"preview_ref": preview["preview_ref"]}, "delete_preview", preview["preview_ref"])
            reply["reissue_confirmation"] = {"request_id": preview["request_id"],
                                             "preview_ref": preview["preview_ref"], "page": self._give(page)}
        return {k: _commit_result(v) if isinstance(v, CommitResult) else v for k, v in reply.items()}

    def op_restore_review(self, args):
        inst = self._backup_reauthenticate(args)
        scope = args.get("scope")
        if not is_id(scope):
            raise UpmsError("plan_invalid", reason="review_arguments")
        fields = {k: v for k, v in args.items() if k not in ("scope", "credential", "reason", "request_id")}
        if "request_id" not in args and (not fields or fields == {"renew_binding": True}):
            with reads.read_snapshot(inst.core_conninfo) as conn:
                if conn.execute("SELECT 1 FROM canonical.scope WHERE tenant_id = %s AND scope_id = %s",
                                (inst.cfg.tenant, scope)).fetchone() is None:
                    raise UpmsError("not_found_or_unauthorized")
                if fields:
                    inst.committer.check_open(scope)
                    return recovery.renewal_items(conn, scope)
                return recovery.review_items(conn, scope)
        if (fields.keys() != recovery.RestoreReview.RENEWAL_FIELDS
                and fields.keys() - {"language_binding"} != {"restore_id", "eligible_processors", "entries",
                                                             "default_session_grant"}):
            raise UpmsError("plan_invalid", reason="review_arguments")
        return _commit_result(recovery.review(inst.logged, auth=inst.authenticator,
                                              owner_credential=bytes.fromhex(args["credential"]), scope_id=scope,
                                              request_id=_request(args), **fields))

    def op_restore_repair_payloads(self, args):
        from .restore_command import repair_payloads

        inst = self._backup_owner()
        if set(args) != {"archive", "kit", "recovery_key"} or not all(
                isinstance(value, str) and value for value in args.values()):
            raise UpmsError("plan_invalid", reason="repair_arguments")
        result = repair_payloads(inst, archive_name=args["archive"], kit_path=args["kit"],
                                 recovery_key=args["recovery_key"])
        _log("payload_repair", repaired=result["repaired"])
        return result

    def op_restore_prepare_live(self, args):
        from .restore_command import guard_archive

        inst = self._backup_reauthenticate(args)
        if (set(args) != {"credential", "reason", "confirmed", "archive_id", "cut", "signing_public"}
                or args["confirmed"] is not True or type(args["cut"]) is not int):
            raise UpmsError("plan_invalid", reason="restore_confirmation")
        self.daemon.quiesce_for_restore()
        try:
            result = guard_archive(inst, args["signing_public"], self.owner)
        except BaseException:
            self.daemon.cancel_quiesce()
            raise
        self.daemon.restore_replacement_ready.set()
        return result

    def _backup_owner(self):
        inst = self.daemon.instance
        with reads.read_snapshot(inst.core_conninfo) as conn:
            if self.owner != backup._owner(conn, inst.cfg.tenant):
                raise UpmsError("forbidden")
        return inst

    def op_backup_status(self, args):
        inst = self._backup_owner()
        if args:
            raise UpmsError("plan_invalid", reason="argument")
        with reads.read_snapshot(inst.core_conninfo) as conn:
            status = inst.protection(conn)
            if inst.replica is not None and inst.replica.backups is not None:
                status["physical_backup"] = inst.replica.backups.status(conn, inst.cfg.tenant)
            status["triggers"] = archive_ops.trigger_status(conn, inst.cfg.tenant, backup._now(),
                                                           inst.archives.writer(controlled=False))
            status["scheduled_retry"] = inst.archives.retry_status()
            status["reconciliation"] = archive_reconcile.provider_entries(conn, inst.cfg.tenant)
            cfg = backup.current_config(conn, inst.cfg.tenant)
            status["configuration"] = {"revision_no": cfg["revision_no"], "targets": cfg["targets"],
                                       "replica_enabled": cfg["replica_enabled"]} if cfg else None
            return status

    def op_backup_inventory(self, args):
        inst = self._backup_owner()
        if set(args) - {"rescan"} or type(args.get("rescan", False)) is not bool:
            raise UpmsError("plan_invalid", reason="argument")
        return inst.archives.inventory(rescan=args.get("rescan", False))

    def op_backup_run(self, args):
        inst = self._backup_owner()
        target = args.get("target")
        if set(args) - {"target"} or ("target" in args and not is_id(target)):
            raise UpmsError("plan_invalid", reason="backup_target")
        try:
            return {"outcomes": inst.archives.run([target] if target is not None else None)}
        except archive_ops.Cancelled as error:
            raise UpmsError("archive_failed", **{"reason": "target_unavailable", "detail": "interrupted",
                                                 **error.fields}) from None

    def op_backup_reconcile(self, args):
        inst = self._backup_reauthenticate(args)
        restore_id, targets, none = args.get("restore_id"), args.get("targets", []), args.get("none", False)
        if (set(args) - {"restore_id", "targets", "none", "credential", "reason"} or not is_id(restore_id)
                or type(none) is not bool or not isinstance(targets, list)
                or not all(is_id(t) for t in targets) or none == bool(targets)):
            raise UpmsError("plan_invalid", reason="reconcile_targets")
        try:
            return inst.archives.reconcile(self.owner, restore_id, targets, none)
        except archive_ops.Cancelled:
            raise UpmsError("archive_failed", reason="target_unavailable", detail="interrupted") from None

    def op_scope_key_rotate(self, args):
        inst = self._backup_owner()
        scope = args.get("scope", self._home_scope())
        if set(args) - {"scope"} or scope != self._home_scope():
            raise UpmsError("not_found_or_unauthorized")
        return inst.archives.rotate(scope)

    def op_index_key_rotate(self, args):
        inst = self._backup_owner()
        scope = args.get("scope", self._home_scope())
        request = args.get("request_id")
        if set(args) - {"scope", "request_id"} or not is_id(request):
            raise UpmsError("plan_invalid", reason="index_rotation")
        if scope != self._home_scope():
            raise UpmsError("not_found_or_unauthorized")
        return inst.index_jobs.rotate(scope, request)

    def _backup_reauthenticate(self, args):
        if self.transmitter_name != "cli" or self.session_id is not None:
            raise UpmsError("forbidden", reason="reauthentication_required")
        inst = self._backup_owner()
        try:
            secret = bytes.fromhex(args.get("credential"))
            principal = inst.authenticator.authenticate(secret)
        except (ValueError, TypeError, UpmsError):
            raise UpmsError("forbidden", reason="reauthentication_required") from None
        if principal != self.owner:
            raise UpmsError("forbidden", reason="reauthentication_required")
        reason = args.get("reason")
        if not isinstance(reason, str) or not reason.strip() or len(reason) > 1024:
            raise UpmsError("plan_invalid", reason="reason_required")
        return inst

    def op_backup_kit(self, args):
        inst = self._backup_reauthenticate(args)
        if set(args) != {"credential", "reason"}:
            raise UpmsError("plan_invalid", reason="argument")
        with inst.backup_config_lock:
            offer = backup.offer_kit(inst.kms, inst.cfg.tenant)
            self._kit_public = (offer.kit.recovery_recipient, offer.kit.signing_public_key, offer.code)
        return {"kit": offer.text()}

    def op_backup_config_set(self, args):
        inst = self._backup_reauthenticate(args)
        if set(args) - {"credential", "reason", "request_id", "targets", "confirmation",
                        "expected_revision", "replica_enabled"}:
            raise UpmsError("plan_invalid", reason="argument")
        request = _request(args)
        requested = {name: value for name, value in args.items() if name not in ("credential", "reason", "request_id")}
        binding = inst.committer.binding(self.owner, request, "backup_config", requested)
        with inst.logged._reply_errors(binding, request):
            inst.logged._retry_pending(binding, request)
        with inst.backup_config_lock:
            with reads.read_snapshot(inst.core_conninfo) as conn:
                cfg = backup.current_config(conn, inst.cfg.tenant)
                used = self._kit_public is not None and conn.execute(
                    "SELECT 1 FROM canonical.backup_config WHERE tenant_id = %s AND recovery_public_key = %s LIMIT 1",
                    (inst.cfg.tenant, self._kit_public[0])).fetchone()
            prior = cfg or {"revision_no": 0, "targets": [], "replica_enabled": False,
                            "recovery_public_key": None, "signing_public_key": None}
            expected = args.get("expected_revision", prior["revision_no"])
            targets = args.get("targets", prior["targets"])
            recovery, signing = prior["recovery_public_key"], prior["signing_public_key"]
            # A repeat gets its recorded result (§6.2). The code of a kit confirms one change.
            confirming = "confirmation" in args and not inst.logged.known(self.owner, request)
            if confirming:
                if self._kit_public is None or args["confirmation"] != self._kit_public[2] or used:
                    raise UpmsError("plan_invalid", reason="kit_not_confirmed")
                recovery, signing = self._kit_public[:2]

            def finish(result):
                if ("error" not in result.result and inst.replica is not None and not inst.replica.active
                        and inst.replica.startup_replay):
                    # Complete the local-only startup pass before acknowledging the
                    # owner's disable. Immediate follow-up requests must see the new mode.
                    inst.retry_replica()

            result = inst.logged.run(principal=self.owner, request_id=request, operation="backup_config",
                                     args={"expected_revision": expected, "targets": targets,
                                           "replica_enabled": args.get("replica_enabled", prior["replica_enabled"]),
                                           "recovery_public_key": recovery, "signing_public_key": signing},
                                     requested=requested, finish=finish)
            out = dict(result.result)
            if "error" in out:
                self._refusal(authz.Caller(self.owner), "backup_config_set", _refusal_in(out), None, bare=True)
            return out

    def op_session_open(self, args: dict) -> dict:
        if self.session_id is not None:
            raise UpmsError("plan_invalid", reason="session_already_open")
        integ = args.get("integration")
        if (not isinstance(integ, dict) or set(integ) != {"name", "build"}
                or not all(_short(integ[k]) for k in ("name", "build"))):
            raise UpmsError("plan_invalid", reason="integration")
        key, fork = args.get("session_key"), args.get("forked_from_key")
        if (key is not None and not _short(key)) or (fork is not None and not _short(fork)):
            raise UpmsError("plan_invalid", reason="session_key")
        capture.screen_fields(integ)
        r = sessions.session_open(self.daemon.instance.committer, owner=self.owner, transmitter=self.transmitter,
                                  request_id=_request(args), integration_name=integ["name"],
                                  integration_build=integ["build"], binding=self.daemon.instance.cfg.binding,
                                  session_key=key, forked_from_key=fork)
        out = _commit_result(r)
        if r.outcome == "committed" and "session_id" in r.result:
            self.session_id = r.result["session_id"]
            # The served retrieval configuration decides the search tool's guidance (SRCH-1). It
            # travels inside the result: a receipt's own fields stay outcome, result, replayed (F-I8A-04).
            out = {**out, "result": {**out["result"],
                                     "retrieval_configuration": self.daemon.instance.cfg.retrieval_configuration,
                                     "retrieval_ordering": self.daemon.instance.cfg.retrieval_ordering}}
        return out

    def op_capture_direct(self, args: dict) -> dict:
        inst = self.daemon.instance
        file_type = args.get("file_type")
        if "file_bytes" in args or "file_type" in args:
            if ("text" in args or args.get("input_modes") is not None
                    or file_type not in capture.FILE_TYPES or not isinstance(args.get("file_bytes"), str)):
                raise UpmsError("capture_rejected", reason="file_type")
            encoded = args["file_bytes"]
            if len(encoded) > 4 * ((capture.MAX_FILE_BYTES + 2) // 3):
                raise UpmsError("capture_rejected", reason="too_large")
            try:
                text = base64.b64decode(encoded, validate=True)
            except (ValueError, binascii.Error):
                raise UpmsError("capture_rejected", reason="file_encoding") from None
        else:
            text = _text_bytes(args.get("text"))
        modes = args.get("input_modes")
        runs = None
        if modes is not None:
            if not isinstance(modes, list) or not all(
                    isinstance(m, list) and len(m) == 3 and isinstance(m[0], int) and isinstance(m[1], int)
                    and isinstance(m[2], str) for m in modes):
                raise UpmsError("capture_rejected", reason="input_mode_marks")
            runs = [capture.ClassRun(a, b, c) for a, b, c in modes]
        scope = args.get("scope")
        if scope is None:
            scope = self._home_scope()
        if not is_id(scope):
            raise UpmsError("not_found_or_unauthorized")
        decl = args.get("declarations")
        msg = args.get("source_message_id")
        if msg is not None and not _short(msg):
            raise UpmsError("capture_rejected", reason="source_message_id")
        tz = args.get("time_zone")
        if tz is not None and not _short(tz):
            raise UpmsError("capture_rejected", reason="time_zone")
        r = capture.capture_direct(inst.committer, inst.store, principal=self.owner, request_id=_request(args),
                                   scope=scope, text=text, input_modes=runs, file_type=file_type,
                                   source_message_id=msg, declarations=decl, time_zone=tz,
                                   hook=inst.failpoints.hit)
        return _commit_result(r)

    def _capture_turn_caller(self, args):
        inst = self.daemon.instance
        if inst.cfg.capture_adapter_principal is None or self.transmitter != inst.cfg.capture_adapter_principal:
            raise UpmsError("forbidden", reason="capture_adapter")
        session = args.get("session_id")
        if not is_id(session):
            raise UpmsError("not_found_or_unauthorized")
        try:
            with reads.read_snapshot(inst.core_conninfo) as conn:
                owned = conn.execute(
                    "SELECT 1 FROM canonical.session WHERE tenant_id = %s AND session_id = %s AND principal_id = %s",
                    (inst.cfg.tenant, session, self.owner)).fetchone()
        except psycopg.Error as error:
            if not is_outage(error):
                raise
            raise UpmsError("release_unavailable") from None
        if owned is None:
            raise UpmsError("not_found_or_unauthorized")
        return authz.Caller(self.owner, session)

    def _capture_turn_input(self, args):
        inst = self.daemon.instance
        if inst.cfg.capture_adapter_principal is None or self.transmitter != inst.cfg.capture_adapter_principal:
            raise UpmsError("forbidden", reason="capture_adapter")
        if set(args) - {"request_id", "session_id", "role", "text", "marks", "declarations", "frame",
                        "source_message_id"}:
            raise UpmsError("plan_invalid", reason="argument")
        session_id, message_id = args.get("session_id"), args.get("source_message_id")
        if not is_id(session_id):
            raise UpmsError("not_found_or_unauthorized")
        if message_id is not None and not _short(message_id):
            raise UpmsError("capture_rejected", reason="source_message_id")
        if args.get("role") in ("user", "tool") and "declarations" in args:
            raise UpmsError("capture_rejected", reason="declaration_speaker")
        turn = {"role": args.get("role"), "request_id": _request(args), "text": _text_bytes(args.get("text")),
                "marks": capture.parse_marks(args.get("marks", [])), "declarations": args.get("declarations"),
                "frame": args.get("frame", {}), "source_message_id": message_id}
        capture.turn_class(turn["role"], turn["marks"])
        capture.parse_frame(turn["frame"])
        return session_id, turn

    def op_capture_turn(self, args: dict) -> dict:
        inst = self.daemon.instance
        session_id, turn = self._capture_turn_input(args)
        r = capture.capture_turn(inst.committer, inst.store, principal=self.owner, session_id=session_id,
                                 transmitter=self.transmitter, scope=self._home_scope(),
                                 hook=inst.failpoints.hit, **turn)
        return _commit_result(r)

    def op_set_session_grant(self, args: dict) -> dict:
        rid = _request(args)
        state = {k: v for k, v in args.items() if k != "request_id"}
        state.setdefault("scope_id", self._home_scope())
        return self._logged_control("set_session_grant", "session_grant", rid, state, self.transmitter)

    def _scope_control(self, args, op, operation):
        inst = self._backup_owner()
        if inst.logged is None:
            raise UpmsError("unsupported_in_slice")
        state = {k: v for k, v in args.items() if k != "request_id"}
        return self._logged_control(op, operation, _request(args), state)

    def _logged_control(self, op, operation, request, state, transmitter=None):
        inst = self.daemon.instance

        def finish(result):
            if cutoff := result.result.get("barrier_cutoff"):
                release.wait_for_senders(inst.committer, cutoff)

        try:
            result = inst.logged.run(
                principal=self.owner, request_id=request, operation=operation, args=state,
                transmitter=transmitter, watch_fence=True, finish=finish)
            receipt = _commit_result(result)
        except UpmsError as error:
            if operation == "permission_revision" and error.code in ("forbidden", "not_found_or_unauthorized"):
                return self._surrendered(op, request, state, error)
            if error.code not in ("pending", "barrier_deadline_failed", "payload_unavailable", "replica_unavailable",
                                  "recovery_log_unavailable"):
                raise
            return self._refusal(authz.Caller(self.owner), op, error, None, bare=True)
        return self._acknowledged(op, receipt, validate=inst.logged.receipt_check(
            self.owner, request, operation, state, result, transmitter))

    def _surrendered(self, op, request, state, refusal):
        """The refusal, or the bare acknowledgment of the owner's own change that took their ``manage`` (§14.2)."""
        validate = self.daemon.instance.logged.surrendered(self.owner, request, state)
        if validate is None:
            raise refusal
        return self._acknowledged(op, {"outcome": "committed"}, validate=validate)

    def op_set_permissions(self, args):
        return self._scope_control(args, "set_permissions", "permission_revision")

    def op_set_scope_config(self, args):
        return self._scope_control(args, "set_scope_config", "scope_config")

    def op_add_restriction_tag(self, args):
        inst = self._backup_owner()
        request = _request(args)
        if set(args) - {"request_id"} != {"target", "tag", "confirmation_token"}:
            raise UpmsError("plan_invalid", reason="question_confirmation_required")
        try:
            consent = tokens.verify(inst.server_key, args["confirmation_token"], kind="restriction_tag_confirmation",
                                    tenant=inst.cfg.tenant, principal=self.owner).extra
        except UpmsError:
            raise UpmsError("plan_invalid", reason="question_confirmation_required") from None
        return self._logged_control("add_restriction_tag", "restriction_tag", request,
                                    {"target": args["target"], "tag": args["tag"], "consent": consent})

    def op_restriction_tag_question(self, args):
        inst = self._backup_owner()
        if set(args) != {"target", "tag"}:
            raise UpmsError("plan_invalid", reason="restriction_tag")
        handler = inst.logged.handlers["restriction_tag"]
        with reads.read_snapshot(inst.core_conninfo) as conn:
            consent, last = handler.question(conn, inst.cfg.tenant, self.owner, args)
        return {**args, "warning": handler.WARNING + " " + last, "confirmation_token": tokens.issue(
            inst.server_key, kind="restriction_tag_confirmation", tenant=inst.cfg.tenant,
            principal=self.owner, scopes=[], position=0, extra=consent)}

    def op_config_apply(self, args: dict) -> dict:
        """Apply the file ``upmsd`` loaded, and only if it is the file the owner supplied: a
        changed file needs a restart with it first (F-I8A-02)."""
        inst = self.daemon.instance
        digest = args.get("digest")
        if not (isinstance(digest, str) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest)):
            raise UpmsError("plan_invalid", reason="digest")
        if digest != inst.cfg.digest:
            raise UpmsError("forbidden", reason="configuration_restart_required")
        r = config.apply(inst.committer, inst.cfg, owner=self.owner, transmitter=self.transmitter,
                         request_id=_request(args))
        self.daemon.recheck_configuration()
        return _commit_result(r)


    # -------------------------------------------------- 8b: agent-facing results
    def _caller(self) -> authz.Caller:
        if self.session_id is None:
            raise UpmsError("forbidden", reason="session_required")
        if self.daemon.instance.delivery is None:
            raise UpmsError("release_unavailable")             # nothing can be sized (I-74)
        return authz.Caller(self.owner, self.session_id)

    def _home_scope(self) -> str:
        if self._home is None:
            inst = self.daemon.instance
            with connect(inst.core_conninfo, autocommit=True) as c:
                self._home = inst.committer.result_scope_for(c, self.owner, None)
        return self._home

    def _acknowledge(self, *, opening_ref=None, form="acknowledge", **reply):
        """The reply once its size-only entry stands (§13.1). If any step to it fails, what was done stands and nothing
        else is said; only a time that ended goes back to the caller, who may still name it (§15)."""
        inst = self.daemon.instance
        replica = inst.replica
        if replica is not None and replica.gated:
            seen = replica.current()
            if seen is None or not (seen.standby and seen.keys):
                raise UpmsError("release_unavailable")
        try:
            if opening_ref is not None:
                reply.update(opening_ref=opening_ref, connection_id=self.connection_id, process_id=str(self.peer.pid))
            return getattr(inst.delivery, form)(home_scope=self._home_scope(), **reply)
        except (release.RetryReply, crypto.LeaseEnded, delivery._Injected):
            raise
        except Exception as error:  # noqa: BLE001: content-free
            if getattr(error, "code", None) in ("forbidden", "not_found_or_unauthorized"):
                raise                           # the caller has no right left, and that is all it learns (§14.2)
            if isinstance(error, delivery.EnvelopeTooLarge) and (form, reply["operation"]) == ("acknowledge", "explain_access"):
                raise                           # which has a shorter form
            _log("reply_unrecorded", kind=type(error).__name__)
            raise UpmsError("release_unavailable") from None

    def _refusal(self, caller: authz.Caller, operation: str, e: UpmsError, task_ref,
                 max_content=None, *, bare=False) -> dict:
        """A refusal to an agent session is an envelope with its own size-only entry (§10.10)."""
        if (isinstance(e, crypto.LeaseEnded) or e.code == "payload_unavailable" and "request_id" not in e.fields
                and e.fields.get("reason") in ("kms", "key")):
            e = crypto.late(e)
        if e.code in UNACCOUNTED_ERRORS:
            raise e
        validate = getattr(e, "_validate_reply", None)
        if e.code == "barrier_deadline_failed" and operation != "suppress":
            e = UpmsError(e.code)
            bare = True
        try:
            task_ref = _budget_task(task_ref)
        except UpmsError:
            task_ref = None
        try:
            out = self._acknowledge(caller=caller, operation=operation, task_ref=task_ref, error=e.to_dict(),
                                    max_content=max_content, bare=bare, validate=validate,
                                    opening_ref=getattr(e, "_opening_ref", None), answer=getattr(e, "answer", False))
        except crypto.LeaseEnded as late:
            return self._refusal(caller, operation, late, task_ref, max_content, bare=bare)
        if bare:
            self._accounted = e                 # its entry stands: the reply path writes no second one
            raise e
        barrier_times.mark("refused", e.code)
        return self._give(out)

    def _closed_refusal(self, caller, operation, args, error, *, bare=False):
        """Record the refusal with the restore's committer, serialized with its replay (§18)."""
        inst, lock = self.daemon.instance, self.daemon.restore_lock
        if inst.delivery is None or not lock.acquire(timeout=release.BARRIER_DEADLINE_SECONDS):
            raise UpmsError("release_unavailable")
        try:
            if inst.restore_pending is None:
                raise UpmsError("release_unavailable")
            inst.committer.restoring = True
            try:
                inst.committer.acquire()
                return self._refusal(caller, operation, error, args.get("task_ref"), bare=bare)
            finally:
                inst.committer.close()
                inst.committer.restoring = False
        except (UpmsError, CommitterBusy, psycopg.Error) as refused:
            if refused is error:             # a bare refusal whose entry committed
                raise
            raise UpmsError("release_unavailable") from None
        finally:
            lock.release()

    def op_save_note(self, args: dict) -> dict:
        return self._save_agent_text(args, "save_note")

    def op_add_rendering(self, args: dict) -> dict:
        return self._save_agent_text(args, "add_rendering")

    def op_save_checkpoint(self, args: dict) -> dict:
        inst = self.daemon.instance
        agent = self.transmitter_name == "mcp"
        caller = self._caller() if agent else authz.Caller(self.owner)
        if inst.delivery is None:
            raise UpmsError("release_unavailable")
        bound = None
        try:
            bound = _content_bound(args)
            scope = args.get("scope")
            if not is_id(scope):
                scope = self._home_scope()
            arguments = {k: v for k, v in args.items() if k not in ("request_id", "max_content")}
            r = capture.save_checkpoint(
                inst.committer, inst.store, principal=caller.principal, session_id=caller.session_id,
                request_id=_request(args), scope=scope, arguments=arguments, hook=inst.failpoints.hit)
        except UpmsError as e:
            return self._refusal(caller, "save_checkpoint", e, None, bound)
        # The authored task reference belongs to the payload. The receipt carries no content.
        declarations = args.get("declarations")
        return self._capture_ack(caller, "save_checkpoint", r, declarations, None, bound)

    def _save_agent_text(self, args: dict, operation: str) -> dict:
        from . import rendering

        inst, caller = self.daemon.instance, self._caller()
        task_ref = args.get("task_ref")
        adding_rendering = operation == "add_rendering"
        content_args = ({"of_revision", "of_span", "edits", "context_drawn_on"} if adding_rendering
                        else {"text", "parts"})
        try:
            if set(args) - (content_args | {"request_id", "marks", "declarations", "task_ref", "scope"}):
                raise UpmsError("plan_invalid", reason="argument")
            _budget_task(task_ref)              # before the write: its answer is accounted to this task
            if adding_rendering:
                edit = rendering.parse(args.get("of_revision"), args.get("of_span"), args.get("edits"),
                                       args.get("context_drawn_on", []))
                text, marks = "", args.get("marks", [])
            else:
                text, marks = note_text(args)
            marks = capture.parse_marks(marks)
            decl = args.get("declarations")
            scope = args.get("scope") or self._home_scope()
            if not is_id(scope):
                raise UpmsError("not_found_or_unauthorized")
            write = capture.add_rendering if adding_rendering else capture.save_note
            content = {"edit": edit} if adding_rendering else {"text": _text_bytes(text)}
            r = write(inst.committer, inst.store, principal=self.owner, session_id=self.session_id,
                      request_id=_request(args), scope=scope, **content,
                      marks=marks, declarations=decl,
                      hook=inst.failpoints.hit)
        except UpmsError as e:
            return self._refusal(caller, operation, e, task_ref)
        return self._capture_ack(caller, operation, r, decl, task_ref)

    def _capture_ack(self, caller, operation, r, decl, task_ref, max_content=None):
        if r.outcome == "committed" and "revision_id" not in r.result and "error" not in r.result:
            return self._refusal(caller, operation, UpmsError("payload_unavailable", reason="result"),
                                 task_ref, max_content)
        if r.outcome != "committed" or "error" in r.result:
            return self._refusal(caller, operation, _refusal_in(r.result), task_ref, max_content)
        # Writes echo nothing: identities, status and counts (§10.10).
        # Older checkpoint receipts can carry a count of private placement rows.
        ack = {"revision_id": r.result["revision_id"],
               "spans": None if operation == "save_checkpoint" else r.result.get("spans"),
               "source_classes": r.result.get("source_classes"), "declarations": len(decl or []),
               "replayed": r.replayed}
        try:
            return self._acknowledge(caller=caller, operation=operation, task_ref=task_ref,
                                     max_content=max_content, result=ack).frame()
        except crypto.LeaseEnded as late:
            return self._refusal(caller, operation, late, task_ref, max_content)

    def op_record_coordination(self, args: dict) -> dict:
        return self._coordinate(args, "record_coordination")

    def op_close_coordination(self, args: dict) -> dict:
        return self._coordinate(args, "close_coordination")

    def _coordinate(self, args: dict, operation: str) -> dict:
        inst = self.daemon.instance
        caller = self._caller() if self.transmitter_name == "mcp" else authz.Caller(self.owner)
        if inst.delivery is None:
            raise UpmsError("release_unavailable")
        task, bound = None, None
        try:
            bound = _content_bound(args)
            task = _budget_task(args.get("task_ref"))

            def deliver(offer_id=None, by_reference=False):
                return self._give(coordination.offer_result(
                    inst.delivery, inst.server_key, caller, self.connection_id, str(self.peer.pid), offer_id,
                    task_ref=task, max_content=bound, continuation=args.get("continuation_token"),
                    by_reference=by_reference))

            if operation == "record_coordination" and "offer_ref" in args:
                if set(args) - {"offer_ref", "task_ref", "max_content", "continuation_token"}:
                    raise UpmsError("plan_invalid", reason="argument")
                return deliver(args["offer_ref"], by_reference=True)
            if args.get("detail") not in (None, *reads.LAYERS):
                raise UpmsError("plan_invalid", reason="detail")
            delivery_context = {"request_id", "max_content", "task_ref", "detail", "continuation_token"}
            logical = {k: v for k, v in args.items() if k not in delivery_context}
            scope = logical.get("scope", self._home_scope())
            if not is_id(scope):
                raise UpmsError("not_found_or_unauthorized")
            if operation == "record_coordination" and args.get("continuation_token") is not None and not logical:
                return deliver()
            if logical.get("restriction_tags", []) != [] and caller.session_id is None:
                raise UpmsError("plan_invalid", reason="question_confirmation_required")
            write = coordination.record if operation == "record_coordination" else coordination.close
            admission = {"processing": self.daemon.processing} if operation == "record_coordination" else {}
            result = write(inst.committer, caller, scope, _request(args), logical, self.transmitter, **admission)
            if "error" in result.result:
                raise _refusal_in(result.result)
            if "offer" in result.result:
                return deliver(result.result_id)
            if "revision_id" not in result.result and "result_content_deleted" not in result.result:
                raise UpmsError("payload_unavailable", reason="result")
            return self._acknowledge(
                caller=caller, operation=operation, task_ref=task,
                max_content=bound, result={**result.result, "replayed": result.replayed}).frame()
        except UpmsError as error:
            return self._refusal(caller, operation, error, task, bound)

    def _give(self, out):
        if out.right_id is not None:
            self.rights.add(out.right_id)
        return out.frame()

    def op_correct(self, args: dict) -> dict:
        return self._lifecycle(args, "correct")

    def op_redact(self, args: dict) -> dict:
        return self._lifecycle(args, "redact")

    def op_suppress(self, args: dict) -> dict:
        return self._lifecycle(args, "suppress")

    def op_lift_suppression(self, args: dict) -> dict:
        return self._lifecycle(args, "lift_suppression")

    def _lifecycle(self, args, operation):
        inst = self.daemon.instance
        caller = self._caller() if self.transmitter_name == "mcp" else authz.Caller(self.owner)
        if inst.delivery is None:
            raise UpmsError("release_unavailable")
        task, bound = None, None
        try:
            task, bound = _budget_task(args.get("task_ref")), _content_bound(args)
            if args.get("detail") not in (None, *reads.LAYERS):
                raise UpmsError("plan_invalid", reason="detail")
            context = {"request_id", "max_content", "task_ref", "detail", "continuation_token"}
            logical = {k: v for k, v in args.items() if k not in context}
            if "actor_session" in logical:
                raise UpmsError("plan_invalid", reason="argument")
            identity = _request(args)
            try:
                canonical.dumps(logical)
            except (TypeError, ValueError, UnicodeError):
                raise UpmsError("capture_rejected", reason="argument") from None
            if operation in ("correct", "redact"):
                kind = "correction" if operation == "correct" else "redaction"
                state = {**logical, "actor_session": caller.session_id}
                result = inst.logged.run(principal=caller.principal, request_id=identity, operation=kind,
                                         args=state, watch_fence=True,
                                         finish=inst.logged.handlers[kind].finish)
                validate = inst.logged.receipt_check(caller.principal, identity, kind, state, result)
            else:
                validate = None
                result = lifecycle.set_suppression(inst.committer, caller, operation, identity, logical)
                cutoff = result.result.get("barrier_cutoff")
                if cutoff is not None:
                    if not result.replayed:
                        barrier_times.mark("committed")
                    release.wait_for_senders(inst.committer, cutoff, proactive_only=True,
                                             before_position=result.result.get("proactive_cutoff_position"))
                    barrier_times.mark("cleared")
            receipt = {k: v for k, v in result.result.items()
                       if k not in ("barrier_cutoff", "proactive_cutoff_position")}
            opening_ref = receipt.get("revision_id") if receipt.pop("_opening_required", False) else None
            if "error" in receipt:
                raise _refusal_in(receipt)
            if operation == "redact":
                receipt["search_words_notice"] = deletion.SEARCH_WORDS
            return self._give(self._acknowledge(
                caller=caller, operation=operation, task_ref=task, max_content=bound,
                result={**receipt, "replayed": result.replayed}, validate=validate, opening_ref=opening_ref))
        except delivery._Injected:
            return self._refusal(caller, operation, UpmsError("payload_unavailable", reason="interrupted"),
                                 task, bound)
        except UpmsError as error:
            return self._refusal(caller, operation, error, task, bound)

    def op_delete_preview(self, args: dict) -> dict:
        return self._deletion(args, "delete_preview")

    def op_delete_confirm(self, args: dict) -> dict:
        return self._deletion(args, "delete_confirm")

    def op_cancel_deletion(self, args: dict) -> dict:
        return self._deletion(args, "cancel_deletion")

    def op_deletion_status(self, args: dict) -> dict:
        return self._deletion(args, "deletion_status")

    def op_deletion_attest(self, args: dict) -> dict:
        if args.get("kind") == "attest_copy":
            self._backup_reauthenticate(args)
            args = {k: v for k, v in args.items() if k not in {"credential", "reason"}}
        return self._deletion(args, "deletion_attest")

    def op_deletion_outside_question(self, args: dict) -> dict:
        inst = self.daemon.instance
        identity = args.get("deletion_id")
        if not (args == {"waiting": True} or set(args) == {"deletion_id"} and is_id(identity)):
            raise UpmsError("plan_invalid", reason="argument")
        return deletion.outside_questions(inst.logged, inst.server_key, self.owner, identity)

    def op_deletion_outside_answer(self, args: dict) -> dict:
        inst = self.daemon.instance
        if (set(args) != {"confirmation_token", "answer"} or args["answer"] not in ("yes", "retry")):
            raise UpmsError("plan_invalid", reason="question_confirmation_required")
        return deletion.outside_answers(inst.logged, inst.server_key, self.owner, args["confirmation_token"],
                                        retry=args["answer"] == "retry")

    def _deletion(self, args, operation):
        inst = self.daemon.instance
        caller = self._caller() if self.transmitter_name == "mcp" else authz.Caller(self.owner)
        if inst.delivery is None:
            raise UpmsError("release_unavailable")
        task, bound = None, None
        try:
            task, bound = _budget_task(args.get("task_ref")), _content_bound(args)
            home = self._home_scope()
            page_fields = {"max_content", "task_ref", "continuation_token", "detail"}
            if operation == "delete_preview" and "preview_ref" in args:
                if set(args) - (page_fields | {"preview_ref"}):
                    raise UpmsError("plan_invalid", reason="argument")
                if args.get("detail") not in (None, *reads.LAYERS):
                    raise UpmsError("plan_invalid", reason="detail")
                return self._give(deletion.referenced_preview(
                    inst.delivery, inst.server_key, caller, home, self.connection_id,
                    str(self.peer.pid), args))
            fields = {k: v for k, v in args.items() if k not in page_fields | {"request_id"}}
            try:
                canonical.dumps(fields)
            except (ValueError, TypeError, UnicodeError):
                raise UpmsError("plan_invalid", reason="argument") from None
            if operation == "deletion_status" and set(fields) <= {"deletion_id", "fresh_preview"}:
                return self._give(deletion.status_page(
                    inst.delivery, inst.server_key, caller, home, self.connection_id,
                    str(self.peer.pid), args))
            request = _request(args)
            historical = False
            kind = None
            if operation == "delete_preview" and set(fields) == {"targets"}:
                result = deletion.preview(inst.committer, caller, home, request, fields)
            elif operation == "delete_confirm" and set(fields) == {"confirmation_token"}:
                with reads.read_snapshot(inst.core_conninfo) as conn:
                    selected = deletion.historical_confirmation(conn, inst.logged, caller, request)
                    historical = selected is not None
                    if selected is None:
                        selected = deletion.confirmation(conn, inst.server_key, inst.cfg.tenant, caller,
                                                         fields["confirmation_token"], request_id=request)
                kind = "deletion_schedule" if selected["bulk"] else "deletion_barrier"
                state = {**selected, **fields, "actor_session": caller.session_id}

                def finish(result):
                    if result.result.get("status") == "requested":
                        result.result["status"] = deletion.finish(inst.logged, result.result["deletion_id"])
                        deletion.seal_pending_receipt(inst.logged, result.result_id, caller=caller, request_id=request)

                result = inst.logged.run(principal=caller.principal, request_id=request, operation=kind,
                                         args=state,
                                         watch_fence=kind == "deletion_barrier", finish=finish)
            elif operation == "cancel_deletion" and set(fields) == {"deletion_id"} and is_id(fields["deletion_id"]):
                kind, state = "deletion_cancel", {**fields, "actor_session": caller.session_id}
                result = inst.logged.run(principal=caller.principal, request_id=request, operation=kind, args=state)
            elif operation == "deletion_attest" and fields.get("kind") == deletion.OUTSIDE_KIND:
                raise UpmsError("plan_invalid", reason="question_confirmation_required")
            elif operation == "deletion_attest" and fields.get("kind") == "attest_copy":
                kind, state = "attestation", fields
                result = inst.logged.run(principal=caller.principal, request_id=request, operation=kind, args=state)
            else:
                raise UpmsError("plan_invalid", reason="argument")
            if result.result.get("preview") or result.result.get("fresh_preview"):
                page = deletion.preview_page(
                    inst.delivery, inst.server_key, caller, home, self.connection_id,
                    str(self.peer.pid), args, operation, result.result_id, historical=historical,
                    prior_token=result.result.get("confirmation_token"))
                if page is None:                # its content was deleted since
                    raise UpmsError("payload_unavailable", reason="result")
                return self._give(page)
            receipt = dict(result.result)
            if "error" in receipt:
                receipt.pop("fresh_preview", None)
                raise _refusal_in(receipt)
            validate = inst.logged.receipt_check(caller.principal, request, kind, state, result) if kind else None
            identity = receipt.get("deletion_id") or fields.get("deletion_id")
            created = receipt.get("created", ())
            if identity is None and "result_missing_since_restore" in receipt and len(created) == 1:
                identity = created[0]
            if kind in ("deletion_schedule", "deletion_barrier", "deletion_cancel") and is_id(identity):
                with reads.read_snapshot(inst.core_conninfo) as conn:
                    restricted = deletion.restricted_receipt(conn, inst.cfg.tenant, caller, identity)
                if restricted:
                    return self._give(deletion.receipt_page(
                        inst.delivery, inst.server_key, caller, home, self.connection_id, str(self.peer.pid),
                        operation, args, {**receipt, "deletion_id": identity, "replayed": result.replayed},
                        restricted, validate))
            return self._acknowledge(caller=caller, operation=operation, task_ref=task, max_content=bound,
                                     result={**receipt, "replayed": result.replayed}, validate=validate).frame()
        except UpmsError as error:
            return self._refusal(caller, operation, error, task, bound)

    def op_get_history(self, args: dict) -> dict:
        return self._inspect(args, "get_history")

    def op_get_evidence(self, args: dict) -> dict:
        return self._inspect(args, "get_evidence")

    def _inspect(self, args, operation):
        inst = self.daemon.instance
        caller = self._caller() if self.transmitter_name == "mcp" else authz.Caller(self.owner)
        if inst.delivery is None:
            raise UpmsError("release_unavailable")
        task, bound = None, None
        try:
            task, bound = _budget_task(args.get("task_ref")), _content_bound(args)
            return self._give(history.get(
                inst.delivery, inst.store, inst.server_key, caller=caller, connection_id=self.connection_id,
                process_id=self.process_id, args=args, home_scope=self._home_scope(), operation=operation))
        except UpmsError as error:
            return self._refusal(caller, operation, error, task, bound)

    def op_get_overview(self, args: dict) -> dict:
        return self._view(args, "get_overview")

    def op_get_context(self, args: dict) -> dict:
        return self._view(args, "get_context")

    def op_search(self, args: dict) -> dict:
        """``search`` (D4 §§10.1–10.5): eligibility first, every answer through §13."""
        inst = self.daemon.instance
        caller = self._caller() if self.transmitter_name == "mcp" else authz.Caller(self.owner)
        if inst.delivery is None:
            raise UpmsError("release_unavailable")
        task, bound = None, None
        try:
            task = _budget_task(args.get("task_ref"))
            bound = _content_bound(args)
            out = retrieval.search(inst.delivery, inst.index_jobs, inst.server_key, caller=caller,
                                   connection_id=self.connection_id, process_id=self.process_id, args=args,
                                   home_scope=self._home_scope(), processing=self.daemon.processing,
                                   configuration=inst.cfg.retrieval_configuration,
                                   ordering=inst.cfg.retrieval_ordering)
            return self._give(out)
        except UpmsError as error:
            return self._refusal(caller, "search", error, task, bound)

    def op_approve(self, args: dict) -> dict:

        if args.keys() != {"approval_ref"}:
            raise UpmsError("plan_invalid", reason="approval_ref")
        if self.daemon.instance.delivery is None:
            raise UpmsError("release_unavailable")
        return escalation.approve(self.daemon.instance.delivery, self.owner, args["approval_ref"])

    def op_discover(self, args: dict) -> dict:
        """``discover`` (D4 §10.7): counts over the eligible population, recorded as a plan."""
        from . import discover
        inst = self.daemon.instance
        caller = self._caller() if self.transmitter_name == "mcp" else authz.Caller(self.owner)
        if inst.delivery is None:
            raise UpmsError("release_unavailable")
        task, bound = None, None
        try:
            task = _budget_task(args.get("task_ref"))
            bound = _content_bound(args)
            out = discover.discover(inst.delivery, inst.server_key, caller=caller, connection_id=self.connection_id,
                                    process_id=self.process_id, args=args, home_scope=self._home_scope())
            return self._give(out)
        except UpmsError as error:
            return self._refusal(caller, "discover", error, task, bound)

    def _view(self, args: dict, operation: str) -> dict:
        inst = self.daemon.instance
        caller = self._caller() if self.transmitter_name == "mcp" else authz.Caller(self.owner)
        if inst.delivery is None:
            raise UpmsError("release_unavailable")
        task, bound = None, None
        try:
            task = _budget_task(args.get("task_ref"))
            bound = _content_bound(args)
            out = overview.get(inst.delivery, inst.store, inst.server_key, caller=caller,
                               connection_id=self.connection_id, process_id=self.process_id, args=args,
                               home_scope=self._home_scope(), operation=operation, jobs=inst.index_jobs,
                               processing=self.daemon.processing, configuration=inst.cfg.retrieval_configuration,
                               ordering=inst.cfg.retrieval_ordering)
            return self._give(out)
        except UpmsError as error:
            return self._refusal(caller, operation, error, task, bound)

    def op_explain_access(self, args: dict) -> dict:
        inst = self.daemon.instance
        agent = self.transmitter_name == "mcp"
        recipient = self._caller() if agent else authz.Caller(self.owner)
        if inst.delivery is None:
            raise UpmsError("release_unavailable")
        target, task = args.get("target"), None
        maximum = None
        try:
            allowed = {"target", "detail", "task_ref", "max_content"}
            if not agent:
                allowed.add("session_id")
            if set(args) - allowed:
                raise UpmsError("plan_invalid", reason="argument")
            task = _budget_task(args.get("task_ref"))
            inspected = recipient if agent else authz.Caller(self.owner, args.get("session_id"))
            if inspected.session_id is not None and not is_id(inspected.session_id):
                raise UpmsError("not_found_or_unauthorized")
            if target is not None and not is_id(target):
                raise UpmsError("not_found_or_unauthorized")
            requested = args.get("detail")
            if requested is not None and requested not in reads.LAYERS:
                raise UpmsError("plan_invalid", reason="detail")
            detail = reads.served_layer(requested, ("index", "full"), "index")
            maximum = _content_bound(args)
            with reads.read_snapshot(inst.core_conninfo) as conn:
                result, _ = authz.explain(conn, inspected, self._home_scope(), target, detail)
            return self._acknowledge(
                caller=recipient, operation="explain_access",
                task_ref=task, max_content=maximum, detail=detail, result=result).frame()
        except delivery.EnvelopeTooLarge:
            next_args = {"target": target, "detail": "index"}
            if task is not None:
                next_args["task_ref"] = task
            remaining = inst.delivery.remaining(recipient, inst.delivery.allowance(recipient, task))
            return self._acknowledge(
                form="envelope_only", caller=recipient, operation="explain_access",
                class_limit=0, max_content=maximum, remaining=remaining, counts={},
                next_calls=[{"tool": "upms_explain_access", "args": next_args,
                             "estimated_content_ref": 0}] if detail != "index" else [],
                recovery_unavailable="page_over_limits" if detail == "index" else None,
                task_ref=task).frame()
        except UpmsError as e:
            return self._refusal(recipient, "explain_access", e, task, maximum)

    def op_expand(self, args: dict) -> dict:
        inst = self.daemon.instance
        caller = self._caller() if self.transmitter_name == "mcp" else authz.Caller(self.owner)
        if inst.delivery is None:
            raise UpmsError("release_unavailable")
        try:
            reads.check_args(args)
            _budget_task(args.get("task_ref"))
            revision = args.get("revision")
            is_coordination = False
            if is_id(revision):
                with reads.read_snapshot(inst.core_conninfo) as conn:
                    is_coordination = authz.readable(conn, caller, revision) and conn.execute(
                        "SELECT 1 FROM canonical.coordination WHERE tenant_id = %s AND revision_id = %s",
                        (inst.cfg.tenant, revision)).fetchone() is not None
            if is_coordination:
                if args.get("chunk") is not None and args.get("span") is not None:
                    raise UpmsError("plan_invalid", reason="span_and_chunk")
                fields = {k: args[k] for k in ("detail", "task_ref", "max_content", "min_position") if k in args}
                fields["continuation_token"] = args.get("continuation")      # a page of the record's sources
                out = overview.get(inst.delivery, inst.store, inst.server_key, caller=caller,
                                   connection_id=self.connection_id, process_id=self.process_id, args=fields,
                                   home_scope=self._home_scope(), operation="expand", revision=revision)
            else:
                out = reads.expand(inst.delivery, inst.store, inst.server_key, caller=caller,
                                   connection_id=self.connection_id, process_id=self.process_id, args=args,
                                   home_scope=self._home_scope())
        except UpmsError as e:
            return self._refusal(caller, "expand", e, args.get("task_ref"))
        if out.right_id is not None:
            self.rights.add(out.right_id)
        return out.frame()

    def op_index_schedule(self, args: dict) -> dict:
        lane = args.get("lane")
        ends, since, until = args.get("ends", []), args.get("since"), args.get("until")
        processing = self.daemon.processing
        now = processing.clock()
        if (set(args) - {"lane", "ends", "since", "until"} or lane not in (None, "ordinary", "sweep")
                or not isinstance(ends, list) or (since is None) != (until is None)
                or since is None and ends or lane is None and since is not None
                or since is not None and (type(since) not in (int, float) or type(until) not in (int, float)
                                          or not 0 <= since <= until <= now)
                or any(not isinstance(end, list) or len(end) != 3 or not is_id(end[2])
                       or type(end[0]) not in (int, float) or not since <= end[0] <= until
                       or end[1] not in resources.Processing.WORKER_ENDS for end in ends)):
            raise UpmsError("plan_invalid", reason="index_trigger")
        if lane == "ordinary":
            self.indexing_deferred = False
        jobs = self.daemon.instance.index_jobs
        if lane is None:
            return {"work": [job for tier in VERSIONS for job in jobs.schedule(tier=tier)]}
        processing.asked(lane, ends, since or 0, until or 0)
        with connect(jobs.committer.conninfo, autocommit=True) as c:
            held = purge.held_scopes(c, jobs.tenant)
            selected = jobs.lane(jobs.work(conn=c), lane, held=held)
        processing.purge_scopes(held)
        processing.assignment(lane, selected[0]["scope"] if selected else None)
        return {"work": [{k: v for k, v in job.items() if k not in ("oldest", "requested")} for job in selected]}

    def op_index_begin(self, args: dict) -> dict:
        scope, mode = args.get("scope"), args.get("mode")
        tier = args.get("tier", "E1")
        lane = args.get("lane")
        scheduled = args.get("scheduled", False)
        # The worker names its attempt, so it can account for one whose answer it never got.
        attempt = args.get("attempt")
        version = args.get("embedding_version", self.daemon.instance.index_jobs.served.number)
        if (set(args) - {"scope", "mode", "tier", "lane", "embedding_version", "scheduled", "attempt"}
                or not is_id(scope) or not is_id(attempt)
                or type(scheduled) is not bool or (scheduled and lane is None)
                or mode not in MODES or tier not in tuple(VERSIONS) or lane not in (None, "ordinary", "sweep")
                or (lane == "sweep" and mode == "merge") or (tier == "A" and lane is None)
                or ("embedding_version" in args and (tier != "A" or type(version) is not int
                                                     or version not in embedding.VERSIONS))):
            raise UpmsError("plan_invalid", reason="index_job")
        if self.index_job is not None:
            raise UpmsError("revision_conflict", reason="index_job_active")
        jobs = self.daemon.instance.index_jobs
        processing = self.daemon.processing
        if lane is not None:
            processing.assignment(lane, scope)
            # A capture may finish between two requests in the same pass.
            # Keep refused indexing ahead of embedding until the next schedule (§16).
            if lane == "ordinary" and tier == "A" and self.indexing_deferred:
                raise UpmsError("processing_deferred", reason="capture_priority")
            try:
                processing.enter(lane, phase="lock_wait")
            except UpmsError as error:
                if tier != "A" and error.fields.get("reason") == "capture_priority":
                    self.indexing_deferred = True
                raise
            self.index_lane = (lane, processing.clock())
        try:
            self.index_lock = connect(jobs.committer.conninfo, autocommit=True)
            lock = worker_lock(jobs.tenant, scope, tier + "/daemon")
            if not self.index_lock.execute("SELECT pg_try_advisory_lock(%s)", (lock,)).fetchone()[0]:
                raise UpmsError("processing_deferred", reason="worker_lock")
            self.index_job = jobs.begin(scope, mode, tier, version, due=scheduled, sweep=lane == "sweep",
                                        acquired=lambda: processing.transition(lane, lane),
                                        register=lambda txn, job: self._register_attempt(txn, job, attempt))
            self.index_attempt = attempt
        except BaseException as error:
            reason = error.fields.get("reason") if isinstance(error, UpmsError) else None
            phase = {"purge_priority": "deferred", "worker_lock": "lock_wait"}.get(reason, "idle")
            self._leave_index_lane(next_phase=phase)
            raise
        return self.index_job.descriptor()

    def _register_attempt(self, txn, job, attempt):
        release.register_worker(txn, attempt=attempt, segment=job.segment.identity, process_id=self.process_id,
                                scope=job.segment.scope, epoch=job.barrier)

    def _end_attempt(self):
        """The worker's use of its leases ended with the stage, before it publishes or gives up.
        False where a barrier revoked them: that waits for ``index_dropped``."""
        if self.index_attempt is not None and release.end_worker(
                self.daemon.instance.committer, self.index_attempt, self.process_id):
            self.index_attempt = None
        return self.index_attempt is None

    def op_index_revoked(self, args):
        held = args.get("held", {})
        if set(args) - {"held"} or not isinstance(held, dict) or not all(
                is_id(attempt) and isinstance(leases, list) and leases and all(type(n) is int for n in leases)
                and max(leases) == leases[0]
                for attempt, leases in held.items()):
            raise UpmsError("plan_invalid", reason="index_job")
        inst = self.daemon.instance
        if "held" in args:          # only ever about the attempts of the process that says it
            inst.committer.worker_held[self.process_id] = {
                attempt: (received, frozenset(live)) for attempt, (received, *live) in held.items()}
        with connect(inst.core_conninfo, autocommit=True) as c:
            return {"attempts": release.revoked_workers(c, inst.committer, self.process_id)}

    def op_index_dropped(self, args):
        """The worker holds none of the attempt's leases, and nothing that depends on them, any more
        (§13.2): for one it lost the connection of, or for the barrier ``epoch`` that revoked it."""
        attempt, epoch, leases = args.get("attempt"), args.get("epoch"), args.get("leases")
        if (not is_id(attempt) or set(args) not in ({"attempt"}, {"attempt", "epoch", "leases"})
                or "epoch" in args and not (type(epoch) is type(leases) is int)):
            raise UpmsError("plan_invalid", reason="index_job")
        committer = self.daemon.instance.committer
        if "epoch" not in args:
            return {"ended": release.end_worker(committer, attempt, self.process_id)}
        release.worker_dropped(committer, attempt, self.process_id, epoch=epoch, leases=leases)
        return {"ended": True}

    def _leave_index_lane(self, *, next_phase="idle"):
        if self.index_lock is not None:
            self.index_lock.close()
            self.index_lock = None
        if self.index_lane is not None:
            lane, started = self.index_lane
            self.index_lane = None
            processing = self.daemon.processing
            processing.leave(lane, processing.clock() - started, next_phase=next_phase)
            processing.asked()

    def op_index_blocked(self, args):
        scope, tier, lane = args.get("scope"), args.get("tier"), args.get("lane")
        if not is_id(scope) or tier not in VERSIONS or lane not in ("ordinary", "sweep"):
            raise UpmsError("plan_invalid", reason="index_job")
        self.daemon.processing.assignment(lane, scope)
        self.daemon.processing.refused(lane, "lock_wait")
        return {}

    def _check_index_lease(self, job):
        lock = worker_lock(self.daemon.instance.index_jobs.tenant, job.segment.scope, job.segment.tier + "/daemon")
        session = self.index_lock
        try:
            held = session and session.execute(
                "SELECT 1 FROM pg_locks WHERE locktype = 'advisory' AND pid = pg_backend_pid()"
                " AND classid::bigint = %s AND objid::bigint = %s AND objsubid = 1 AND granted",
                ((lock >> 32) & 0xffffffff, lock & 0xffffffff)).fetchone()
        except psycopg.Error as error:
            if is_outage(error) or not session.closed:
                raise
            held = None                         # this program closed the session, and the lease went with it
        if held is None:
            raise UpmsError("revision_conflict", reason="index_lease")

    def op_index_key(self, args: dict) -> dict:
        job, unit = self.index_job, args.get("unit")
        prior = args.get("prior")
        if (job is None or set(args) - {"unit", "prior"} or (unit is not None and not is_id(unit))
                or (prior is not None and (unit is not None or not is_id(prior)))):
            raise UpmsError("forbidden", reason="index_attempt")
        jobs = self.daemon.instance.index_jobs
        numbers = []
        lease = jobs.lease(job, unit, prior=prior, register=lambda current, key: numbers.append(
            release.register_lease(jobs.committer, self.index_attempt, self.process_id, current, key)))
        return {"key": lease.use(jobs.clock).hex(), "deadline": lease.deadline, "lease": numbers[0]}

    def op_index_fields(self, args: dict) -> dict:
        job, unit = self.index_job, args.get("unit")
        if (job is None or set(args) - {"unit", "offset"}
                or (not is_id(unit) and not (unit is None and job.segment.tier in ("A", "E2")))):
            raise UpmsError("forbidden", reason="index_attempt")
        offset = args.get("offset", 0)
        if type(offset) is not int or offset < 0:
            raise UpmsError("plan_invalid", reason="index_fields_offset")
        fields = self.daemon.instance.index_jobs.input_fields(job, unit, offset)
        crypto.admit()                          # the read has ended since they were opened
        return fields

    def op_index_stage(self, args: dict) -> dict:
        need = args.get("bytes")
        if self.index_job is None or set(args) != {"bytes"} or type(need) is not int or not 0 < need < 2**63:
            raise UpmsError("forbidden", reason="index_attempt")
        job = self.index_job
        self._check_index_lease(job)
        jobs = self.daemon.instance.index_jobs
        try:
            self.index_staging.enter_context(jobs.admit_staging(need))
        except UpmsError as error:
            if error.code == "disk_reserve":
                jobs.committer.internal(lambda txn: jobs.discard_batch(txn, job.segment.scope, job.segment.tier), apart=True)
            raise
        return {}

    def op_index_publish(self, args: dict) -> dict:
        job = self.index_job
        continuation = args.get("continuation")
        if (job is None or set(args) - {"skipped", "failed", "deferred", "continuation"} or
                any(not isinstance(items, list) or any(
                    not isinstance(item, list) or len(item) != (3 if name == "failed" else 2) or not is_id(item[0])
                    or type(item[1]) is not int or item[1] < 0
                    or (name == "failed" and (not isinstance(item[2], str) or item[2] not in RETRY_REASONS))
                    for item in items)
                    for name, items in args.items() if name != "continuation")
                or (continuation is not None and (not isinstance(continuation, list) or len(continuation) not in (3, 4)
                    or not is_id(continuation[0]) or any(type(n) is not int or n < 0 for n in continuation[1:])))
                or ({"skipped", "continuation"} & args.keys() and job.segment.tier != "A")):
            raise UpmsError("forbidden", reason="index_attempt")
        self.index_job = None
        self.index_staging.close()
        try:
            self._end_attempt()
            self._check_index_lease(job)
            if job.segment.tier == "A":
                self.daemon.instance.failpoints.hit("processing.after_input_before_outcome")
            processing = self.daemon.processing
            lane = self.index_lane[0] if self.index_lane is not None else None
            processing.transition(lane, "lock_wait")
            def acquired():
                self._check_index_lease(job)
                processing.transition(lane, lane)
            state = self.daemon.instance.index_jobs.publish(job, **args, acquired=acquired)
            return {"state": state}
        finally:
            self._leave_index_lane()

    def op_index_abort(self, args: dict) -> dict:
        if args:
            raise UpmsError("plan_invalid", reason="index_job")
        self.index_job = None
        self.index_staging.close()
        self._leave_index_lane()
        return {"ended": self._end_attempt()}

    def op_rebuild(self, args: dict) -> dict:
        rid = args.get("request_id")
        tier = args.get("tier")
        if tier not in tuple(VERSIONS) or not is_id(rid) or set(args) - {"tier", "request_id", "status"}:
            raise UpmsError("plan_invalid", reason="rebuild")
        if type(args.get("status", False)) is not bool:
            raise UpmsError("plan_invalid", reason="rebuild")
        jobs = self.daemon.instance.index_jobs
        scope = self._home_scope()
        if not args.get("status", False):
            jobs.queue(scope, rid, tier)
        return {"state": jobs.request_status(scope, rid, tier)}

    def _own_right(self, args: dict) -> str:
        right = args.get("right_id")
        if right not in self.rights:
            raise UpmsError("not_found_or_unauthorized")       # only a right this connection was handed
        return right

    def op_begin_send(self, args: dict) -> dict:
        right = self._own_right(args)
        try:
            release.begin_send(self.daemon.instance.committer, right)
        except UpmsError as e:
            self.rights.discard(right)
            raise UpmsError(e.code) from None
        return {"state": "sending"}

    def op_end_send(self, args: dict) -> dict:
        right = self._own_right(args)
        release.end_send(self.daemon.instance.committer, right)
        self.rights.discard(right)
        return {"state": "sent"}

    def closed(self) -> None:
        """The connection is gone (§13.2): a right still sending is uncertain until the process
        is seen to exit, then aborted; a right handed over but never begun is cancelled."""
        job, self.index_job = self.index_job, None
        # A stop of upmsd and a connection lost by a worker that goes on are no sign of a bad input.
        if job is not None and not self.daemon.stopping() and self._peer_exited() and not self.daemon.stopping():
            try:
                self.daemon.instance.index_jobs.abandoned(job)
            except Exception as e:  # noqa: BLE001: content-free; the next attempt takes the same batch
                _log("index_job_unsettled", kind=type(e).__name__)
        self.index_staging.close()
        self._leave_index_lane()
        committer = self.daemon.instance.committer
        uncertain = []
        for right in sorted(self.rights):
            try:
                with connect(committer.conninfo, autocommit=True) as c:
                    state = c.execute("SELECT state FROM canonical.release_right WHERE right_id = %s"
                                      " AND tenant_id = %s", (right, committer.tenant_id)).fetchone()
                if state is None:
                    continue
                if state[0] == "sending":
                    release.connection_lost(committer, right)
                    uncertain.append(right)
                elif state[0] in release.OPEN_STATES:
                    release.cancel(committer, right)
            except Exception as e:  # noqa: BLE001: content-free; the right stays blocking
                _log("right_unsettled", kind=type(e).__name__)
        self.rights.clear()
        if uncertain and self.process is not None and self.process.bound:
            threading.Thread(target=self._abort_on_exit, args=(uncertain,), daemon=True).start()
            return
        if uncertain:
            # No handle bound to the peer: no exit can be observed, so the rights stay uncertain.
            _log("right_uncertain_unobservable", rights=len(uncertain))
        if self.process is not None:
            self.process.close()

    def _peer_exited(self) -> bool:
        """Whether the peer's process has ended. One that is ending closes its connections first."""
        if self.process is not None:
            self.process.wait(self.EXIT_SECONDS)
        return process_exited(self.process_id)

    def _abort_on_exit(self, rights: list[str]) -> None:
        try:
            self.process.wait()
            for right in rights:
                release.process_exited(self.daemon.instance.committer, right)
        except Exception as e:  # noqa: BLE001
            _log("right_unsettled", kind=type(e).__name__)
        finally:
            self.process.close()


_ORIGIN = {"own": "M", "relayed": "R", "external": "X"}


CAPTURE_WRITES = ("capture_direct", "capture_turn", "save_note", "save_checkpoint", "add_rendering")
LIFECYCLE_WRITES = ("correct", "redact", "suppress", "lift_suppression")


def _check_wire_depth(value: object, remaining: int = 64) -> None:
    """Bound JSON containers before a handler traverses or serializes the request."""
    if isinstance(value, dict):
        children = value.values()
    elif isinstance(value, list):
        children = value
    else:
        return
    if not remaining:
        raise UpmsError("plan_invalid", reason="argument")
    for child in children:
        _check_wire_depth(child, remaining - 1)


def _check_wire_args(operation: str, args: dict) -> None:
    """Refuse values outside the canonical argument domain before handing them to operations."""
    try:
        canonical.dumps(args)
    except UnicodeEncodeError:
        _budget_task(args.get("task_ref"))
        if operation in (*CAPTURE_WRITES, "record_coordination", "close_coordination"):
            raise UpmsError("capture_rejected", reason="invalid_utf8") from None
        raise UpmsError("plan_invalid", reason="invalid_utf8") from None
    except TypeError:
        if "declarations" in args and operation in (*CAPTURE_WRITES, "record_coordination", "close_coordination"):
            try:
                canonical.dumps(args["declarations"])
            except (TypeError, UnicodeEncodeError, RecursionError):
                raise UpmsError("capture_rejected", reason="declaration_kind") from None
        raise UpmsError("plan_invalid", reason="argument") from None
    except RecursionError:
        raise UpmsError("plan_invalid", reason="argument") from None


def _utf8(text: str) -> bool:
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def _text_bytes(value: object) -> bytes:
    if not isinstance(value, str):
        raise UpmsError("capture_rejected", reason="text")
    try:
        return value.encode("utf-8")
    except UnicodeEncodeError:
        raise UpmsError("capture_rejected", reason="invalid_utf8") from None


def _content_bound(args):
    value = args.get("max_content")
    if value is not None and (type(value) is not int or not 0 <= value <= 1 << 30):
        raise UpmsError("plan_invalid", reason="max_content")
    return value


def note_text(args: dict) -> tuple[object, object]:
    """A note's text and byte marks: ``text`` (with ``marks``, default none), or ``parts``, each
    ``{text, origin}`` with origin ``own``, ``relayed`` or ``external``, joined with a mark for
    each part not in the agent's own words (``upms_save_note``'s form, §19)."""
    if ("text" in args) == ("parts" in args) or ("parts" in args and "marks" in args):
        raise UpmsError("plan_invalid", reason="text_or_parts")
    if "text" in args:
        return args["text"], args.get("marks", [])
    parts = args["parts"]
    if not isinstance(parts, list) or not parts:
        raise UpmsError("plan_invalid", reason="parts")
    text, marks, at = [], [], 0
    for p in parts:
        if not isinstance(p, dict) or not isinstance(p.get("text"), str) or p.get("origin") not in tuple(_ORIGIN) \
                or set(p) - {"text", "origin"}:
            raise UpmsError("plan_invalid", reason="parts")
        n = len(_text_bytes(p["text"]))
        if _ORIGIN[p["origin"]] != "M" and n:
            marks.append([at, at + n, _ORIGIN[p["origin"]]])
        text.append(p["text"])
        at += n
    return "".join(text), marks


def _short(v: object) -> bool:
    return isinstance(v, str) and 0 < len(v) <= MAX_TEXT_FIELD and "\x00" not in v


def _request(args: dict) -> str:
    rid = args.get("request_id")
    if not is_id(rid):
        raise UpmsError("plan_invalid", reason="request_id")
    return rid


def _commit_result(r: CommitResult) -> dict:
    """A receipt: the outcome and the result's identities. The commit position is a consistency
    value and leaves ``upmsd`` only as an opaque token (§5.1; F-I8A-04)."""
    crypto.admit()                              # an answer that is finished here (D4 §15)
    return {"outcome": r.outcome, "result": r.result, "replayed": r.replayed}


# §13.1 classifies successful replies and their admission when nothing can be sized.
RESTORE_CONTROLS = ("restore_acknowledge", "restore_attest_continuity")
# Controls that write the log and answer without an envelope: an outage before their entry is accounted for (§14.2).
LOG_WRITERS = ("set_session_grant", "set_permissions", "set_scope_config", "add_restriction_tag", "backup_config_set",
               "deletion_outside_answer")
OWNER_REAUTHENTICATED = (*RESTORE_CONTROLS, "restore_resolve", "restore_review", "restore_prepare_live",
                         "backup_config_set", "backup_reconcile", "backup_kit")
UNACCOUNTED_ERRORS = ("release_unavailable", "release_revoked", "fenced")
ENVELOPES = frozenset({
    "save_note", "save_checkpoint", "explain_access", "add_rendering", "expand", "correct", "suppress",
    "lift_suppression", "redact", "delete_preview", "delete_confirm", "cancel_deletion", "deletion_status",
    "deletion_attest", "get_history", "get_evidence", "record_coordination", "close_coordination",
    "get_overview", "get_context", "search", "discover",
})
SELF_ACCOUNTED = ENVELOPES | {"set_session_grant", "set_permissions", "set_scope_config", "add_restriction_tag"}
RECEIPTS = ("capture_direct", "capture_turn", "session_open", "config_apply", "approve", "rebuild",
            *RESTORE_CONTROLS, "restore_resolve", "restore_review", "restore_repair_payloads", "restore_prepare_live",
            "backup_config_set", "backup_run", "backup_reconcile", "backup_kit", "deletion_outside_question",
            "scope_key_rotate", "index_key_rotate", "deletion_outside_answer")


def _bare_entry(op, args):
    if op == "backup_inventory":
        return args.get("rescan") is True
    return op in RECEIPTS and not (op == "rebuild" and args.get("status") is True)


def _refusal_in(result: dict) -> UpmsError:
    """The refusal that an opened result holds. It goes out in the time of any other answer (D4 §15)."""
    error = UpmsError(result["error"], **{k: v for k, v in result.items() if k != "error"})
    error.answer = True
    return error


OPERATIONS = {
    "status": (("cli",), Connection.op_status),
    "hostcheck": (("cli",), Connection.op_hostcheck),
    "explain_capture": (("cli",), Connection.op_explain_capture),
    "restore_acknowledge": (("cli",), Connection.op_restore_acknowledge),
    "restore_attest_continuity": (("cli",), Connection.op_restore_attest_continuity),
    "restore_resolve": (("cli",), Connection.op_restore_resolve),
    "restore_review": (("cli",), Connection.op_restore_review),
    "restore_repair_payloads": (("cli",), Connection.op_restore_repair_payloads),
    "restore_prepare_live": (("cli",), Connection.op_restore_prepare_live),
    "backup_status": (("cli",), Connection.op_backup_status),
    "backup_inventory": (("cli",), Connection.op_backup_inventory),
    "backup_run": (("cli",), Connection.op_backup_run),
    "backup_reconcile": (("cli",), Connection.op_backup_reconcile),
    "backup_kit": (("cli",), Connection.op_backup_kit),
    "backup_config_set": (("cli",), Connection.op_backup_config_set),
    "scope_key_rotate": (("cli",), Connection.op_scope_key_rotate),
    "index_key_rotate": (("cli",), Connection.op_index_key_rotate),
    "ping": (TRANSMITTERS, Connection.op_ping),
    "index_schedule": (("indexer",), Connection.op_index_schedule),
    "index_begin": (("indexer",), Connection.op_index_begin),
    "index_key": (("indexer",), Connection.op_index_key),
    "index_blocked": (("indexer",), Connection.op_index_blocked),
    "index_fields": (("indexer",), Connection.op_index_fields),
    "index_stage": (("indexer",), Connection.op_index_stage),
    "index_publish": (("indexer",), Connection.op_index_publish),
    "index_abort": (("indexer",), Connection.op_index_abort),
    "index_revoked": (("indexer",), Connection.op_index_revoked),
    "index_dropped": (("indexer",), Connection.op_index_dropped),
    "rebuild": (("cli",), Connection.op_rebuild),
    "session_open": (("mcp",), Connection.op_session_open),
    "capture_direct": (("cli",), Connection.op_capture_direct),
    "capture_turn": (("capture",), Connection.op_capture_turn),
    "set_session_grant": (("cli",), Connection.op_set_session_grant),
    "set_permissions": (("cli",), Connection.op_set_permissions),
    "set_scope_config": (("cli",), Connection.op_set_scope_config),
    "add_restriction_tag": (("cli",), Connection.op_add_restriction_tag),
    "restriction_tag_question": (("cli",), Connection.op_restriction_tag_question),
    "config_apply": (("cli",), Connection.op_config_apply),
    "save_note": (("mcp",), Connection.op_save_note),
    "save_checkpoint": (("cli", "mcp"), Connection.op_save_checkpoint),
    "explain_access": (("cli", "mcp"), Connection.op_explain_access),
    "add_rendering": (("mcp",), Connection.op_add_rendering),
    "expand": (TRANSMITTERS, Connection.op_expand),
    "correct": (TRANSMITTERS, Connection.op_correct),
    "suppress": (TRANSMITTERS, Connection.op_suppress),
    "lift_suppression": (TRANSMITTERS, Connection.op_lift_suppression),
    "redact": (TRANSMITTERS, Connection.op_redact),
    "delete_preview": (TRANSMITTERS, Connection.op_delete_preview),
    "delete_confirm": (TRANSMITTERS, Connection.op_delete_confirm),
    "cancel_deletion": (TRANSMITTERS, Connection.op_cancel_deletion),
    "deletion_status": (TRANSMITTERS, Connection.op_deletion_status),
    "deletion_attest": (("cli",), Connection.op_deletion_attest),
    "deletion_outside_question": (("cli",), Connection.op_deletion_outside_question),
    "deletion_outside_answer": (("cli",), Connection.op_deletion_outside_answer),
    "get_history": (TRANSMITTERS, Connection.op_get_history),
    "get_evidence": (TRANSMITTERS, Connection.op_get_evidence),
    "record_coordination": (TRANSMITTERS, Connection.op_record_coordination),
    "close_coordination": (TRANSMITTERS, Connection.op_close_coordination),
    "get_overview": (TRANSMITTERS, Connection.op_get_overview),
    "get_context": (TRANSMITTERS, Connection.op_get_context),
    "search": (TRANSMITTERS, Connection.op_search),
    "approve": (("cli",), Connection.op_approve),
    "discover": (TRANSMITTERS, Connection.op_discover),
    "begin_send": (TRANSMITTERS, Connection.op_begin_send),
    "end_send": (TRANSMITTERS, Connection.op_end_send),
}


# ------------------------------------------------------------------ the server

def _start_thread(target, *args):
    # Pass the endpoint acquisitions, never the startup lifecycle route.
    thread = threading.Thread(target=copy_context().run, args=(target, *args), daemon=True)
    thread.start()
    return thread


@contextmanager
def _stop_signals(server):
    """SIGTERM and SIGINT stop ``server``, whichever thread the kernel gives them to.

    Python runs a handler only in the main thread, and that thread waits in ``accept``. So the
    handlers do nothing. Python writes the signal's number to the wakeup descriptor in the thread
    that received it, and a thread of our own reads it and stops the server."""
    wakened, wake = socket.socketpair()
    wake.setblocking(False)

    def stop():
        with wakened:
            while number := wakened.recv(1):
                if number[0] == signal.SIGTERM:
                    server.terminate()
                elif number[0] == signal.SIGINT:
                    server.shutdown()

    with wake:
        previous = signal.set_wakeup_fd(wake.fileno())       # before the handlers: none is missed
        try:
            for number in (signal.SIGTERM, signal.SIGINT):
                signal.signal(number, lambda signum, frame: None)
            _start_thread(stop)
            yield
        finally:
            signal.set_wakeup_fd(previous)


class Daemon:
    def __init__(self, instance: Instance, *, owner_uid: int | None = None) -> None:
        self.instance = instance
        self.owner_uid = os.geteuid() if owner_uid is None else owner_uid
        self._configured = False
        self._lock = threading.Lock()
        self._listener: socket.socket | None = None
        self._stop = threading.Event()
        self._shutdown = threading.Lock()
        self._terminating = threading.Event()
        self.exit_status = 0
        self.host_checks = hostcheck.HostChecks(instance.cfg.data_dir, _log)
        self.processing = resources.Processing()
        instance.committer.opening_turn = opening.Turns()
        self._window_lock = threading.Lock()
        self._reported_windows = 0
        self.restore_lock = threading.Lock()
        self.restore_replacement_ready = threading.Event()
        self._admission = threading.Lock()
        self._active_requests = 0
        self._quiescing = False

    def quiesce_for_restore(self):
        with self._admission:
            if self._quiescing or self._active_requests != 1:
                raise UpmsError("restore_incomplete", reason="active_requests")
            self._quiescing = True

    def stopping(self) -> bool:
        return self._stop.is_set() or self._terminating.is_set()

    def cancel_quiesce(self):
        with self._admission:
            self._quiescing = False

    def dispatch(self, conn, frame):
        rid = request_id(frame)               # a frame without a well-formed ID cannot be answered (M5)
        with self._admission:
            # Read together, the fence first: no request gets the quiescing answer once fenced (M5).
            if self.instance.fenced.is_set():
                return {"id": rid, "error": "fenced"}
            quiescing = self._quiescing
            if not quiescing:
                self._active_requests += 1
        if quiescing:
            op, args = frame.get("op"), frame.get("args", {})
            if conn._agent_accounts(op):
                return {"id": rid, "error": "release_unavailable"}
            if op == "capture_turn" and conn.transmitter_name == "capture" and isinstance(args, dict):
                try:
                    conn._capture_turn_caller(args)
                except UpmsError as error:
                    return {"id": rid, **error.to_dict()}
                return {"id": rid, "error": "release_unavailable"}
            return {"id": rid, "error": "restore_incomplete", "reason": "replacing_instance"}
        try:
            op = frame.get("op")
            args = frame.get("args")
            launch = (op in ("backup_run", "restore_repair_payloads", "restore_prepare_live")
                      or op == "backup_reconcile" and (not isinstance(args, dict) or args.get("none") is not True)
                      or op == "backup_inventory" and isinstance(args, dict) and args.get("rescan") is True)
            transaction = (gateb_entry.Transaction.LAUNCH if launch else gateb_entry.Transaction.IN_PROCESS)
            try:
                with gateb_entry.admit(self.instance.cfg, transaction):
                    reply = conn.handle(frame)
            except UpmsError as error:
                transmitter = getattr(conn, "transmitter_name", None)
                if error.code == "schema_unsupported" and (
                        conn._agent_accounts(op)
                        or transmitter == "capture" and op == "capture_turn" and isinstance(args, dict)
                        and is_id(args.get("session_id"))):
                    # Storage admission itself failed, so it cannot authorize a refusal entry.
                    error = UpmsError("release_unavailable")
                return {"id": rid, **error.to_dict()}
            return reply
        finally:
            with self._admission:
                self._active_requests -= 1

    def hand_over(self, conn, wfile, answer, job=None) -> None:
        """Only a complete frame is a reply. After a partial handoff the peer must see EOF. What is given for ``job``
        goes out only while the job and its time still stand, asked again after each wait (Amendment 21, D4 §15)."""
        data = encode_frame(answer)
        try:
            fd = wfile.fileno()
        except OSError:                                 # in-memory protocol fixtures
            fd = None
        partial = False

        @contextmanager
        def admit():
            nonlocal partial
            if job is not None:                 # not inside: its session asks for the same turn
                self.instance.index_jobs._check_barrier(conn.index_lock, job)
            with self.instance.while_serving():
                if job is not None:
                    crypto.admit()
                yield
                partial = True

        with socket.socket(fileno=os.dup(fd)) if fd is not None else nullcontext() as sock:
            try:
                if sock is None:
                    with admit():
                        wfile.write(data)
                else:
                    send_frame(sock, data, admit)
            except UpmsError as refusal:
                if partial:
                    raise ProtocolError("refused in a frame") from None
                # Only a content-free failure can cross the fence.
                error = {"error": "fenced"} if job is None else refusal.to_dict()
                if answer.get("error") == "release_unavailable":
                    error = {"error": "release_unavailable"}
                refused = encode_frame({**({"id": answer["id"]} if "id" in answer else {}), **error})
                if sock is None:
                    wfile.write(refused)
                else:
                    send_frame(sock, refused, nullcontext)

    def configured(self) -> bool:
        return self._configured

    def recheck_configuration(self) -> None:
        with self._lock:
            self._configured = self.instance.configuration_applied()

    # -------------------------------------------------- the socket
    def bind(self) -> None:
        path = self.instance.cfg.socket
        d = os.path.dirname(path)
        os.makedirs(d, mode=0o700, exist_ok=True)
        st = os.lstat(d)
        if not stat.S_ISDIR(st.st_mode) or st.st_uid != self.owner_uid or stat.S_IMODE(st.st_mode) != 0o700:
            raise RuntimeError("the socket's directory must be this user's, mode 0700")
        try:
            if stat.S_ISSOCK(os.lstat(path).st_mode):
                os.unlink(path)                                   # a stale socket of an earlier run
            else:
                raise RuntimeError("the socket path exists and is not a socket")
        except FileNotFoundError:
            pass
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        old = os.umask(0o177)
        try:
            s.bind(path)
        finally:
            os.umask(old)
        os.chmod(path, 0o600)
        s.listen(16)
        self._listener = s

    def serve_forever(self) -> None:
        assert self._listener is not None
        self.host_checks.start()
        _start_thread(self._watch_serving)
        _start_thread(self._watch_registry)
        _start_thread(self._monitor_disk)
        _start_thread(self._monitor_processing)
        if self.instance.restore_pending is None:
            self.start_workers()
        else:
            _log("restore_waiting")
        while not self._stop.is_set():
            try:
                sock, _ = self._listener.accept()
            except OSError:
                if self._stop.is_set():
                    break
                raise
            _start_thread(self._serve_socket, sock)

    WATCH_SECONDS = 1.0

    def _watch_serving(self):
        """M5: a lost serving session stops the daemon, with exit status ``FENCED_EXIT``.

        Requests and commits find the loss themselves; this notices it without one, at its next
        poll (``WATCH_SECONDS``). That bound is liveness only: no upgrade can start while this
        process holds the runtime lock, and none migrates the server it was admitted on (M1, M4)."""
        refused = {}
        while not self._stop.wait(self.WATCH_SECONDS):
            if self.instance.fenced.is_set():
                break
            try:
                with gateb_entry.admit(self.instance.cfg):
                    self.instance.require_serving(registry=False)
            except UpmsError as error:
                if error.code == "schema_unsupported":
                    refused = {"reason": error.fields.get("reason")}   # a name without content (``refusal``)
                    break
                if self._stop.is_set() or not self.instance.fenced.is_set():
                    return                       # stopping: the session was released, not lost
                break
        else:
            return
        _log("fenced", **refused)
        self.exit_status = FENCED_EXIT
        self.shutdown()

    DRAIN_SECONDS = 5.0

    def _watch_registry(self):
        """§5.4: once a check has found another registry, ``upmsd`` exits. The requests it had admitted
        end first, so that a refused entry gets its void receipt where the store can hold one; the next
        admitted start decides every other entry (§14.2)."""
        self.instance.committer.unfit.wait()
        deadline = time.monotonic() + self.DRAIN_SECONDS
        while self._active_requests and time.monotonic() < deadline and not self._stop.wait(0.02):
            pass
        if self._stop.is_set():
            return                                    # stopping already
        _log("schema_unsupported")
        self.exit_status = UNFIT_EXIT
        self.shutdown()

    @gateb_entry.guarded(lambda self, result: self.instance.cfg)
    def restore_opened(self, result):
        if result["state"] == "open":
            self.instance.start()
            self.start_workers()

    @gateb_entry.guarded(lambda self: self.instance.cfg)
    def start_workers(self):
        self.recheck_configuration()
        _log("serving", configured=self._configured)
        _start_thread(self._expire_staging)
        _start_thread(self._expire_staging, True)
        _start_thread(self._publish_payloads)
        _start_thread(self._project_hubs)
        _start_thread(self._refresh_segments)
        _start_thread(self._detect_deferred_languages)
        _start_thread(self._open_replacements)
        if hasattr(self.instance.committer, "label_model"):
            _start_thread(self._embed_labels)
        if self.instance.purge is not None:
            _start_thread(self._purge_deletions)
        if self.instance.archives is not None:
            _start_thread(self._maintenance)
            _start_thread(self._maintenance, True)
            _start_thread(self._rotate_keys)
        if self.instance.replica is not None:
            _start_thread(self._retry_replica)
            if self.instance.replica.backups is not None:
                _start_thread(self._replica_backups)

    def _detect_deferred_languages(self):
        while not self._stop.wait(0.5):
            try:
                inst = self.instance
                with gateb_entry.admit(inst.cfg), inst.committer.key_cache.attempt():
                    deferred_language.run_once(inst.index_jobs, self.processing, inst.failpoints.hit)
            except (psycopg.Error, UpmsError) as error:
                _log("language_detection_deferred", kind=type(error).__name__)

    def _open_replacements(self):
        after, retries = 0, {}
        while not self._stop.is_set():
            try:
                inst = self.instance
                with gateb_entry.admit(inst.cfg):
                    after, tried = opening.poll(inst, self.processing, retries, after)
                    if tried:
                        continue
            except (psycopg.Error, UpmsError, delivery._Injected) as error:
                _log("replacement_opening_deferred", kind=type(error).__name__)
            self._stop.wait(0.5)

    @gateb_entry.guarded(lambda self: self.instance.cfg)
    def _embed_labels_once(self):
        inst = self.instance
        return label_index.run_once(inst.committer, inst.committer.label_model, self.processing, inst.failpoints.hit)

    def _embed_labels(self):
        while not self._stop.wait(0.5):
            try:
                self._embed_labels_once()
            except (psycopg.Error, UpmsError) as error:
                _log("label_embedding_deferred", kind=type(error).__name__)

    def _monitor_disk(self) -> None:
        prior = None
        while not self._stop.is_set():
            try:
                with gateb_entry.admit(self.instance.cfg):
                    self.instance.committer.disk.refresh()
                    state = self.instance.committer.disk.status()["state"]
                    if state != prior:
                        _log("disk_admission", state=state)
                        prior = state
            except UpmsError as error:
                _log("disk_refresh_retry", kind=type(error).__name__)
            self._stop.wait(resources.DISK_INTERVAL)

    def _monitor_processing(self):
        while not self._stop.wait(self.processing.WINDOW_SECONDS):
            self._processing_windows()

    def _purge_deletions(self) -> None:
        prior_error = None
        while not self._stop.wait(purge.TICK_INTERVAL):
            try:
                inst = self.instance
                with (gateb_entry.admit(inst.cfg),
                      connect(inst.core_conninfo, autocommit=True) as conn):
                    self.processing.purge_scopes(purge.held_scopes(conn, inst.cfg.tenant))
                    inst.purge.tick(retry_delay=purge.RETRY_DELAY)
                    self.processing.purge_scopes(purge.held_scopes(conn, inst.cfg.tenant))
            except Exception as error:
                diagnostic = purge.error_diagnostic(error)
                if diagnostic != prior_error:
                    _log("purge_retry", **diagnostic)
                prior_error = diagnostic
                if self._stop.wait(1):
                    return
            else:
                prior_error = None

    def _refresh_segments(self):
        while not self._stop.wait(1):
            try:
                with gateb_entry.admit(self.instance.cfg):
                    self.instance.index_jobs.refresh_segments()
            except (UpmsError, psycopg.Error) as error:
                _log("segment_refresh_retry", kind=type(error).__name__)

    def _project_hubs(self) -> None:
        from . import referents
        from .outbox import Blocked

        declaration_cursor = None
        declaration_retry = 0.0
        while not self._stop.wait(0.25):
            try:
                with gateb_entry.admit(self.instance.cfg):
                    self.instance.index_outbox.drain_ready(128)
            except (Blocked, UpmsError, psycopg.Error) as error:
                _log("index_delivery_retry", kind=type(error).__name__)
            try:
                with gateb_entry.admit(self.instance.cfg):
                    self.instance.projection.run(limit=128)
                    if time.monotonic() >= declaration_retry:
                        with self.instance.committer.reading():
                            declaration_cursor = referents.backfill(self.instance.committer, declaration_cursor)
                        if declaration_cursor is None:
                            declaration_retry = time.monotonic() + 60
            except (Blocked, UpmsError, psycopg.Error) as error:
                _log("projection_retry", kind=type(error).__name__)
                if self._stop.wait(1):
                    return

    def _publish_payloads(self):
        logged = self.instance.logged
        retry_at = {}
        while not self._stop.is_set():
            logged.publication_ready.wait(1)
            logged.publication_ready.clear()
            if self._stop.is_set():
                return
            waiting, now = logged._unpublished(), time.monotonic()
            retry_at = {rev: at for rev, at in retry_at.items() if rev in waiting and at > now}
            due = waiting - retry_at.keys()
            if due:
                try:
                    with gateb_entry.admit(self.instance.cfg):
                        logged.publish_waiting(due)
                except Exception as error:
                    _log("publication_failed", kind=type(error).__name__)
                retry_at.update(dict.fromkeys(due & logged._unpublished(), time.monotonic() + 30))

    def _expire_staging(self, recheck=False) -> None:
        """The clean-ups, or in a loop of its own the check of repaired texts, which no clean-up holds up (F-B48-10)."""
        while not self._stop.wait(STAGING_EXPIRY_SECONDS // 12):
            for work in (lambda: self.instance.recheck_repairs(),) if recheck else (
                    lambda: capture.expire_uncommitted(self.instance.committer, self.instance.store),
                    lambda: lifecycle.expire_stages(self.instance.logged),
                    lambda: trim_pg_log(self.instance.cfg)):
                try:                            # none waits for another one's fault (F-RP52-01)
                    with gateb_entry.admit(self.instance.cfg):
                        work()
                except (OSError, UpmsError, LogError, psycopg.Error) as error:
                    _log("staging_cleanup_failed", kind=type(error).__name__)

    def _retry_replica(self):
        while not self._stop.wait(1):
            try:
                with gateb_entry.admit(self.instance.cfg):
                    self.instance.retry_replica()
            except LogError as error:
                self.instance.replica.startup_replay = True
                if isinstance(error, PositionConflict):
                    _log("replica_log_conflict")
                    return
                _log("replica_retry", kind=type(error).__name__)
            except (OSError, ObjectUnavailable, UpmsError, psycopg.Error) as error:
                self.instance._record_mirror()
                failed = self.instance.replica.mirror_failure
                _log("replica_retry", kind=type(error).__name__, **({"mirror": failed} if failed else {}))

    def _maintenance(self, observe=False):
        archives = self.instance.archives
        wake = archives.observe_wake if observe else self._stop
        while not self._stop.is_set():
            if observe:
                wake.clear()
            if self.configured():
                try:
                    if observe:
                        archives.check_protection()
                    else:
                        archives.publish_disable_markers()
                        archives.tick()
                except Exception as error:
                    named = getattr(error, "fields", {})        # which key of a backup is damaged: no content
                    _log("archive_check" if observe else "archive_retry", kind=type(error).__name__,
                         **{name: named[field] for name, field in
                            (("part", "part"), ("key_kind", "kind"), ("key_id", "key_id")) if field in named})
            wake.wait(15)

    def _replica_backups(self):
        replica = self.instance.replica
        while not self._stop.is_set():
            if self.configured() and not replica.startup_replay:
                try:
                    with gateb_entry.admit(self.instance.cfg, gateb_entry.Transaction.LAUNCH):
                        replica.backups.tick(self.instance)
                except Exception as error:
                    _log("replica_backup_retry", kind=type(error).__name__)
            self._stop.wait(15)

    def _rotate_keys(self):
        while not self._stop.is_set():
            if self.configured():
                try:
                    self.instance.archives.rotate_due()
                except (UpmsError, OSError, psycopg.Error) as error:
                    _log("rotation_retry", kind=type(error).__name__)
            self._stop.wait(60)

    def terminate(self):
        if self._terminating.is_set():
            return
        self._terminating.set()

        def finish():
            try:
                if self.configured() and self.instance.archives is not None:
                    self.instance.archives.orderly_shutdown()
            except (UpmsError, OSError, psycopg.Error) as error:
                _log("shutdown_archive", kind=type(error).__name__)
            finally:
                self.shutdown()

        _start_thread(finish)

    def _processing_windows(self, *, partial=False):
        processing = self.processing
        with self._window_lock:
            now = processing.clock()
            start = processing.started + self._reported_windows * processing.WINDOW_SECONDS
            end = start + processing.WINDOW_SECONDS
            if now >= end:
                self._reported_windows = int((now - processing.started) // processing.WINDOW_SECONDS)
                end = processing.started + self._reported_windows * processing.WINDOW_SECONDS
                _log("processing_window", partial=False, **processing.window(end=end))
                start = end
            if partial and now > start:
                _log("processing_window", partial=True, **processing.window(end=now, start=start))

    def shutdown(self) -> None:
        """Stop serving. A second caller waits until the first has finished."""
        with self._shutdown:
            self.host_checks.close()
            try:
                if not self._stop.is_set():
                    self._stop.set()
                    self._processing_windows(partial=True)
            finally:
                if self._listener is not None:
                    try:
                        self._listener.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass
                    self._listener.close()
                    try:
                        os.unlink(self.instance.cfg.socket)
                    except FileNotFoundError:
                        pass

    def _serve_socket(self, sock: socket.socket) -> None:
        with sock:
            try:
                peer = peer_credentials(sock)
            except OSError:
                return
            if peer.uid != self.owner_uid:
                _log("refused_peer")                             # refused before any read (§3.2)
                return
            rfile, wfile = sock.makefile("rb"), sock.makefile("wb")
            conn = Connection(self, peer, process=ProcessHandle.of(sock, peer.pid),
                              _process_id=process_identity(peer.pid))
            try:
                self.serve(conn, rfile, wfile)
            finally:
                rfile.close()
                wfile.close()

    def serve(self, conn: Connection, rfile, wfile) -> None:
        """One connection: ``hello``, then requests until the peer closes."""
        try:
            first = read_frame(rfile)
            if first is None:
                return
            try:
                greeting = conn.hello(first)
                tokenizer_notice = getattr(self.instance, "tokenizer_notice", None)
                if conn.transmitter_name == "cli" and (tokenizer_notice or self.host_checks.has_notices()):
                    with (gateb_entry.admit(self.instance.cfg),
                          reads.read_snapshot(self.instance.core_conninfo) as snapshot):
                        is_owner = conn.owner == backup._owner(snapshot, self.instance.cfg.tenant)
                    if is_owner:
                        notices = self.host_checks.take_notices()
                        if tokenizer_notice:
                            notices = [*notices, tokenizer_notice]
                        if notices:
                            greeting["hostcheck_notices"] = notices
                self.hand_over(conn, wfile, {"result": greeting})
            except (UpmsError, psycopg.Error) as error:
                if isinstance(error, psycopg.Error):
                    try:
                        error = conn._database_error(error)
                    except UpmsError as refused:
                        error = refused
                named = error.code == "fenced" or (
                    error.code == "schema_unsupported" and error.fields.get("reason") == "worker_build_mismatch") or (
                    error.code == "payload_unavailable" and error.fields.get("reason") == "database")
                reply = error.to_dict() if named else {"error": "unauthenticated"}
                self.hand_over(conn, wfile, reply)
                return
            while True:
                frame = read_frame(rfile, declared_files=conn.transmitter_name == "cli")
                if frame is None:
                    return
                job = conn.index_job if frame.get("op") in ("index_key", "index_fields") else None
                # What a worker is given is held here too, until the reply is out (§13.2).
                with nullcontext() if job is None else self.instance.committer.holding({job.segment.scope}, job.attempt):
                    try:
                        result = self.dispatch(conn, frame)
                    except (ProtocolError, delivery._Injected):
                        raise
                    except Exception as error:
                        # Workers and send owners must treat a lost answer as an unknown outcome.
                        if conn.transmitter_name == "indexer" or frame.get("op") in ("begin_send", "end_send"):
                            raise
                        _log_exception("internal_error", error)
                        result = {"id": request_id(frame), "error": "release_unavailable"}
                    try:
                        self.hand_over(conn, wfile, result, job if "result" in result else None)
                    finally:
                        prepared = frame.get("op") == "restore_prepare_live" and "result" in result
                        del result
                        if prepared and self.restore_replacement_ready.is_set():
                            self.shutdown()
                if conn._close_after_reply:
                    return
        except ProtocolError:
            _log("protocol_error")
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:  # noqa: BLE001: content-free, then close
            _log_exception("internal_error", e)
        finally:
            if conn.owner is not None or conn.transmitter_name == "indexer":
                conn.closed()
            elif conn.process is not None:
                conn.process.close()


# ------------------------------------------------------------------ PostgreSQL

def pg_running(cfg: config.Config, *, timeout: float | None = None) -> bool:
    r = subprocess.run([os.path.join(cfg.pg_bin, "pg_ctl"), "-D", cfg.pg_data, "status"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout)
    return r.returncode == 0


PG_LOG_DAYS = 14
# The server's log holds no payload by configuration (D4 §12.6): a DETAIL, a CONTEXT or a STATEMENT can carry
# a value or a whole row. Its times are in UTC, which ``trim_pg_log`` reads.
PG_LOG_SETTINGS = {"log_error_verbosity": "terse", "log_min_error_statement": "panic", "log_timezone": "UTC"}
_PG_LOG_TIME = re.compile(rb"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\.\d{3} ")


def _pg_log_time(line: bytes) -> datetime | None:
    try:
        return datetime.strptime(_PG_LOG_TIME.match(line)[1].decode(), "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None                     # the rest of a longer message, or no line of the server


def trim_pg_log(cfg: config.Config, now: datetime | None = None) -> None:
    """Keep the last 14 days of the server's log (core §14.2), once its first line is a day older than that.

    The rest moves to the front of the same file: the server holds it open for appending, and the layout check
    of a stopped instance admits this one name. Of what a running server writes here, only a line between the
    last read and the cut can be lost."""
    before = (now or datetime.now(timezone.utc)) - timedelta(days=PG_LOG_DAYS)
    try:
        fd = os.open(os.path.join(cfg.data_dir, "pg.log"), os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    except FileNotFoundError:
        return
    with os.fdopen(fd, "rb") as log:
        first = next(filter(None, map(_pg_log_time, log)), None)
        if first is None or first >= before - timedelta(days=1):
            return
        log.seek(0)
        start = 0
        for line in log:
            if (at := _pg_log_time(line)) is not None and at >= before:
                break
            start += len(line)
        end = 0
        while chunk := os.pread(fd, 1 << 20, start + end):
            end += os.pwrite(fd, chunk, end)
        os.ftruncate(fd, end)


def pg_start(cfg: config.Config, *, extra_options="") -> None:
    """Start the instance's cluster on its socket only (no TCP listener; profile §3.1)."""
    os.makedirs(cfg.pg_socket_dir, mode=0o700, exist_ok=True)
    sock_dir = os.lstat(cfg.pg_socket_dir)
    if not stat.S_ISDIR(sock_dir.st_mode) or sock_dir.st_uid != os.geteuid() or sock_dir.st_mode & 0o077:
        raise UpmsError("forbidden", reason="pg_socket_directory")
    opts = (f"-c listen_addresses='' -c unix_socket_directories={cfg.pg_socket_dir} -c wal_level=replica"
            " -c synchronous_commit=on -c fsync=on " + " ".join(f"-c {k}={v}" for k, v in PG_LOG_SETTINGS.items())
            + (" " + extra_options if extra_options else ""))
    with suppress(OSError):
        trim_pg_log(cfg)
    subprocess.run([os.path.join(cfg.pg_bin, "pg_ctl"), "-D", cfg.pg_data, "-w", "-l",
                    os.path.join(cfg.data_dir, "pg.log"), "-o", opts, "start"],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def pg_stop(cfg: config.Config) -> None:
    subprocess.run([os.path.join(cfg.pg_bin, "pg_ctl"), "-D", cfg.pg_data, "-w", "-m", "fast", "stop"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def pg_listening_socket(cfg: config.Config) -> str | None:
    """The socket directory the cluster's server listens on, from ``postmaster.pid`` (its fifth
    line), or None without that file. Meaningful only while ``pg_running``."""
    try:
        with open(os.path.join(cfg.pg_data, "postmaster.pid"), encoding="utf-8") as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        return None
    return lines[4] if len(lines) > 4 else ""


PG_STATUS_SECONDS = 30


def pg_status(cfg: config.Config, *, timeout: float = PG_STATUS_SECONDS, pg_data: str | None = None,
              pass_fds: tuple[int, ...] = ()) -> str:
    """``running`` (``pg_ctl status`` 0) or ``stopped`` (3); any other exit, such as 4 for a data
    directory that cannot be read, or no answer in time, is not a run state (contract 0.4, F8)."""
    try:
        r = subprocess.run([os.path.join(cfg.pg_bin, "pg_ctl"), "-D", pg_data or cfg.pg_data, "status"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout, pass_fds=pass_fds)
    except (OSError, subprocess.TimeoutExpired):
        raise UpmsError("unsupported_in_slice", reason="cluster_status_unknown") from None
    if r.returncode in (0, 3):
        return "running" if r.returncode == 0 else "stopped"
    raise UpmsError("unsupported_in_slice", reason="cluster_status_unknown")


LAUNCH_RECORD = "upgrade-launch.json"


def _sync_directory(path: str) -> None:
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def read_launch_record(cfg: config.Config) -> dict | None:
    """The record of an upgrade that has not published (contract 0.4, M3), or None. It proves nothing
    about any server. One that cannot be opened, read or parsed counts as present: an empty record."""
    try:
        fd = os.open(os.path.join(cfg.data_dir, LAUNCH_RECORD), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    except OSError:
        return {}
    try:
        with os.fdopen(fd, "rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                return {}
            data = f.read(65537)
            if len(data) > 65536:
                return {}
            record = json.loads(data)
    except (OSError, ValueError, RecursionError):
        return {}
    return record if isinstance(record, dict) else {}


def write_launch_record(cfg: config.Config, record: dict) -> None:
    """Replace the launch record durably: written, synced, renamed, and the directory synced."""
    path = os.path.join(cfg.data_dir, LAUNCH_RECORD)
    fd = os.open(path + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(record, f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(path + ".tmp", path)
    _sync_directory(cfg.data_dir)


def require_no_launch_record(cfg: config.Config, *, allow_missing_directory=False) -> None:
    """Establish durable journal absence before ordinary service or replacement."""
    upgrade_custody.require_absent(cfg)
    recovery.require_no_source_stage(cfg.data_dir)
    upgrade_mark.require_none(cfg)
    if read_launch_record(cfg) is not None:
        raise UpmsError("schema_unsupported", reason="maintenance")
    try:
        os.lstat(os.path.join(cfg.data_dir, LAUNCH_RECORD + ".tmp"))
    except FileNotFoundError:
        try:
            _sync_directory(cfg.data_dir)
        except FileNotFoundError:
            if not allow_missing_directory:
                raise UpmsError("schema_unsupported", reason="maintenance") from None
        except OSError:
            raise UpmsError("schema_unsupported", reason="maintenance") from None
    except OSError:
        raise UpmsError("schema_unsupported", reason="maintenance") from None
    else:
        raise UpmsError("schema_unsupported", reason="maintenance")


def _service_cluster_running(cfg: config.Config) -> bool:
    """Check admission under the runtime lease, before sweeping or starting anything."""
    require_no_launch_record(cfg)
    running = pg_status(cfg) == "running"
    if running and pg_listening_socket(cfg) != cfg.pg_socket_dir:
        raise UpmsError("schema_unsupported", reason="maintenance")
    return running


@contextmanager
def runtime_acquisition(cfg, *, blocking=False, suffix=".lease"):
    endpoint = Path(cfg.socket).absolute()
    with ExitStack() as held:
        try:
            root = gateb_entry._paths().run.parent
            if gateb_entry._uses_successor_locks(root):
                namespace = gateb_entry._lock_namespace(root)
                acquisition = held.enter_context(gateb_b0d_lock.acquire(
                    namespace, actor="S", mode="exclusive", scope=suffix,
                    target=gateb_b0d_lock.endpoint_key(endpoint)))
            else:
                acquisition = held.enter_context(gateb_lock.acquire(
                    endpoint.parent, endpoint, actor="S", mode="exclusive", scope=suffix,
                    blocking=blocking))
        except BlockingIOError:
            raise UpmsError("restore_incomplete", reason="instance_running") from None
        except gateb_b0d_lock.Held as error:
            if str(error) == "b0d_lock_busy":
                raise UpmsError("restore_incomplete", reason="instance_running") from None
            raise UpmsError("forbidden", reason="runtime_directory") from None
        except (OSError, gateb_lock.LockUnavailable):
            raise UpmsError("forbidden", reason="runtime_directory") from None
        yield acquisition


@contextmanager
def runtime_lock(cfg, *, blocking=False, suffix=".lease"):
    """The configured endpoint lease, passed to legacy children where required."""
    with runtime_acquisition(cfg, blocking=blocking, suffix=suffix) as acquisition:
        if acquisition.protocol == gateb_b0d_lock.PROTOCOL:
            raise gateb_entry.refusal("protected_transaction_held_by_b0d")
        try:
            fd = acquisition._legacy_child_fd()
        except BlockingIOError:
            raise UpmsError("restore_incomplete", reason="instance_running") from None
        except (OSError, gateb_lock.LockUnavailable):
            raise UpmsError("forbidden", reason="runtime_directory") from None
        yield fd


def endpoint_acquisitions(cfg, stack):
    cutover = stack.enter_context(runtime_acquisition(cfg, suffix=".cutover"))
    lease = stack.enter_context(runtime_acquisition(cfg))
    return cutover, lease


def _bootstrap_lock_key(tenant_id: str) -> int:
    # A bootstrap's own advisory lock (class 0x5549 = "UI"), apart from the committer's (0x5550).
    import zlib
    return (0x5549 << 32) | zlib.crc32(tenant_id.encode("utf-8"))


def bootstrap(cfg: config.Config, *, quota_bytes: int, core_conninfo: str | None = None) -> None:
    """``upms init``'s canonical and key-store work, done in the core process (§3.1, §3.2;
    F-I8A-03): create the key store with the recovery-log key, the tenant with its
    credentials (the server key in the key store, each secret in a file of mode 0600), and
    commit the configuration file as revision 1, attributed to the owner through ``cli``.
    The database exists and its schema is migrated, by the bootstrap superuser (§5.4).

    New instances only. Admission changes nothing persistent and never takes over a holder
    (F-I8AR-01, F-I8AS-01). Holding the bootstrap lock, which serializes bootstraps (a second
    is refused, not queued), it refuses:
    - a live instance: one whose committer lock is held, its lease expired or not, found by
      a try-lock released at once, never by the committer's takeover;
    - a database holding any principal;
    - an existing key store, claimed by exclusive creation.
    Only an admitted bootstrap writes the log key and enters the committer's ordinary
    acquisition, provisioning and revision 1. A refusal takes and releases advisory locks
    and writes nothing. A bootstrap that fails after its claim is not resumed: the operator
    removes that new instance and runs init again."""
    import secrets
    from .committer import _lock_key
    conninfo = core_conninfo or cfg.core_conninfo()
    with psycopg.connect(conninfo, autocommit=True) as gate:
        if not gate.execute("SELECT pg_try_advisory_lock(%s)", (_bootstrap_lock_key(cfg.tenant),)).fetchone()[0]:
            raise CommitterBusy(cfg.tenant)          # another bootstrap is running
        held = not gate.execute("SELECT pg_try_advisory_lock(%s)", (_lock_key(cfg.tenant),)).fetchone()[0]
        if not held:
            gate.execute("SELECT pg_advisory_unlock(%s)", (_lock_key(cfg.tenant),))
        else:
            raise CommitterBusy(cfg.tenant)          # a live upmsd holds the instance
        if gate.execute("SELECT EXISTS (SELECT 1 FROM canonical.principal)").fetchone()[0]:
            raise UpmsError("plan_invalid", reason="already_provisioned")
        try:
            kms = crypto.LocalKeyStore.create_new(cfg.key_store)
        except FileExistsError:
            raise UpmsError("plan_invalid", reason="already_provisioned") from None
        log_key = secrets.token_bytes(32)
        kms.put_secret(LOG_KEY_SECRET, log_key)
        committer = Committer(conninfo, cfg.tenant, kms, derive_request_key(log_key))
        committer.acquire()
        try:
            ids = credentials.provision(committer, kms,
                                        credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir),
                                        quota_bytes=quota_bytes, embedding_enabled=cfg.embedding_model_dir is not None)
            r = config.apply(committer, cfg, owner=ids["owner"], transmitter=ids["services"]["cli"],
                             request_id=new_id())
            if r.outcome != "committed":
                raise RuntimeError("the configuration revision did not commit")
        finally:
            committer.close()


def _secondary_path(locator):
    if locator is None:
        return None
    lane = mount_io.Mount()
    try:
        lane.call(gateb_entry.require_off_scratch, locator, short=True)
    except mount_io.Unavailable:
        # A timed-out observation admits no mount. Recheck before the first use.
        pass
    return lane


def main(argv: list[str] | None = None) -> int:
    from .terminal import ArgumentParser

    ap = ArgumentParser(prog="upmsd")
    ap.add_argument("--config", required=True, help="the instance's configuration file")
    ap.add_argument("--bootstrap", action="store_true", help="provision a new instance, then exit (upms init)")
    ap.add_argument("--restore-job", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
    ap.add_argument("--upgrade-look", nargs="+", metavar="PATH", help=argparse.SUPPRESS)
    ap.add_argument("--quota-bytes", type=int, default=config.DEFAULT_SCOPE_QUOTA,
                    help="with --bootstrap, how much the first scope may store")
    ap.add_argument("--test-replica", nargs=3, metavar=("PG_SOCKET", "LOG_SOCKET", "KMS_FILE"),
                    help="bind the local second-cluster fixture to an already configured primary")
    ap.add_argument("--test-replica-mirror", help="bind the fixture's secondary ciphertext directory")
    ap.add_argument("--test-replica-core-only", action="store_true", help="select the 15a core-only fixture")
    ap.add_argument("--test-replica-backups", nargs=2, metavar=("SECONDARY_DIR", "PRIMARY_WAL_SPOOL"),
                    help="bind the fixture's encrypted physical backup and completed-WAL paths")
    args = ap.parse_args(argv)
    if args.test_replica_mirror and not args.test_replica:
        ap.error("--test-replica-mirror requires --test-replica")
    if args.test_replica_core_only and (not args.test_replica or args.test_replica_mirror):
        ap.error("--test-replica-core-only requires --test-replica without a mirror")
    if args.test_replica and not (args.test_replica_mirror or args.test_replica_core_only):
        ap.error("--test-replica requires --test-replica-mirror or --test-replica-core-only")
    if args.test_replica_backups and not args.test_replica_mirror:
        ap.error("--test-replica-backups requires --test-replica-mirror")
    try:
        disable_dumps()
    except (OSError, RuntimeError, ValueError, AttributeError):
        _log("crash_dump_protection_unavailable")
        return 2
    try:
        cfg = config.load(args.config)
    except (OSError, config.ConfigError) as e:
        print(f"upmsd: invalid configuration: {delivery.escape(str(e))}", file=sys.stderr)
        return 2
    if args.restore_job is not None:
        from .restore_command import main as restore_main

        return restore_main(cfg, args.restore_job)
    if args.upgrade_look is not None:
        from .upgrade_fallback import main as look_main

        return look_main(cfg, args.upgrade_look)
    from .restore_command import sweep_staging, sweep_test_jobs

    try:
        with ExitStack() as cutover_scope, ExitStack() as running, ExitStack() as startup:
            entry, _ = startup.enter_context(gateb_entry.endpoint_route(cfg))
            gateb_entry.require_off_scratch(*filter(None, (
                *(args.test_replica or ())[2:], *(args.test_replica_backups or ())[1:])))
            mirror_io = _secondary_path(args.test_replica_mirror)
            repository_io = _secondary_path(args.test_replica_backups[0] if args.test_replica_backups else None)
            if entry is None:
                startup.close()
            cutover = cutover_scope.enter_context(runtime_acquisition(cfg, suffix=".cutover"))
            lease = running.enter_context(runtime_acquisition(cfg))
            if entry is None:
                with gateb_entry.admit(cfg, gateb_entry.Transaction.LAUNCH):
                    postgres_running = _service_cluster_running(cfg)
                try:
                    with backup_work.exclusive(cfg.data_dir):
                        sweep_staging(cfg)
                        sweep_test_jobs(cfg)
                except (OSError, UpmsError):
                    _log("staging_cleanup_pending", reason="backup_work_restore")
                cutover_scope.close()
                startup.enter_context(gateb_entry.admit(
                    cfg, gateb_entry.Transaction.IN_PROCESS if postgres_running else gateb_entry.Transaction.LAUNCH))
            else:
                entry.endpoint_locks = cutover, lease
                entry.reconcile_automatic()
                postgres_running = _enrolled_postmaster(cfg)
                entry.ordinary(gateb_entry.Transaction.IN_PROCESS if postgres_running
                               else gateb_entry.Transaction.LAUNCH)
                require_no_launch_record(cfg)
                running.enter_context(gateb_entry.endpoint_scope(cfg, (cutover, lease)))
            return _run_instance(cfg, args, postgres_running=postgres_running, startup=startup,
                                 mirror_io=mirror_io, repository_io=repository_io)
    except (LogError, CopyUnavailable) as error:
        print(f"upmsd: startup_refused code={restore_diagnostic(log_refusal(error))}", file=sys.stderr, flush=True)
        return 3
    except UpmsError as error:
        print(f"upmsd: startup_refused code={restore_diagnostic(error)}", file=sys.stderr, flush=True)
        return 3


def _enrolled_postmaster(cfg):
    """Classify attachment without starting a PostgreSQL status child."""
    try:
        fd = os.open(os.path.join(cfg.pg_data, "postmaster.pid"),
                     os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    except FileNotFoundError:
        return False
    except OSError:
        raise gateb_entry.refusal("target_allocation_unproved") from None
    with os.fdopen(fd, "rb") as pidfile:
        info = os.fstat(pidfile.fileno())
        if stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid():
            lines = pidfile.read(4096).splitlines()
            try:
                pid = int(lines[0])
                if (pid > 1 and os.fsdecode(lines[4]) == cfg.pg_socket_dir
                        and os.path.samefile(f"/proc/{pid}/cwd", cfg.pg_data)
                        and os.path.samefile(os.fsdecode(lines[1]), cfg.pg_data)):
                    return True
            except (IndexError, OSError, ValueError):
                pass
    raise gateb_entry.refusal("target_allocation_unproved")


def _run_instance(cfg, args, *, postgres_running, startup=None, mirror_io=None, repository_io=None):
    started_pg = False
    try:
        # A cluster this run starts, or tried to start, is asked to stop on every exit: a start
        # that failed or timed out included, since pg_ctl may leave the server starting
        # (F-I8AR-02). The stop itself can fail; then the operator inspects the cluster.
        if not postgres_running:
            started_pg = True
            pg_start(cfg)
        if args.bootstrap:
            try:
                bootstrap(cfg, quota_bytes=args.quota_bytes)
            except UpmsError as e:
                print(f"upmsd: bootstrap refused: {e.code} {e.fields}", file=sys.stderr)
                return 3
            except CommitterBusy:
                print("upmsd: bootstrap refused: the instance is live or being bootstrapped", file=sys.stderr)
                return 3
            print("upmsd: bootstrapped", flush=True)
            return 0
        fp = delivery.Failpoints.parse(os.environ.get("UPMS_TEST_FAILPOINTS"),
                                       log=lambda name: _log("failpoint", name=name))
        if fp.armed:
            _log("failpoints_armed", names=",".join(sorted(fp.armed)))
        sizer = None
        if os.environ.get("UPMS_TEST_SIZER") == "stand-in":
            sizer = refsize.StandInTokens()
            _log("sizer", identity=sizer.identity)
        replica = None
        if args.test_replica:
            from psycopg.conninfo import make_conninfo
            from .replica import Core, Standby
            from .replica_log import LogClient

            pg_socket, log_socket, kms_file = args.test_replica
            conninfo = make_conninfo(host=pg_socket, dbname=cfg.database, user="upms_core")
            backups = None
            if args.test_replica_backups:
                from .replica_backup import Repository

                root, spool_dir = args.test_replica_backups
                replication_dsn = make_conninfo(host=cfg.pg_socket_dir, dbname=cfg.database, user="upms_backup")
                backups = Repository(root=root, spool_dir=spool_dir, replication_dsn=replication_dsn, io=repository_io)
            replica = Core(Standby(conninfo), LogClient(log_socket), crypto.LocalKeyStore(kms_file, create=False),
                           mirror_path=args.test_replica_mirror, backups=backups, mirror_io=mirror_io)
        inst = Instance(cfg, failpoints=fp, sizer=sizer, replica=replica)
        try:
            inst.start()
            inst.committer.disk.refresh()
            inst.committer.disk.require_startup()
            d = Daemon(inst)
            d.bind()
            if startup is not None:
                startup.close()
            with _stop_signals(d):
                try:
                    d.serve_forever()
                finally:
                    d.shutdown()                  # another thread may still be stopping
                return d.exit_status
        finally:
            inst.close()
    finally:
        if started_pg:
            pg_stop(cfg)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        _log_exception("startup_error", error)
        raise SystemExit(3) from None
