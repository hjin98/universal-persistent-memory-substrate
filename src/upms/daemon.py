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
tenant's human user and the transmitter's a ``cli`` or ``mcp`` service principal. Any failure
is ``unauthenticated`` and nothing else, and the connection closes.

The session-capture adapter uses the same greeting only when the applied configuration names
its service principal. That principal can call ``capture_turn``; the binding is absent in
the MCP-only profile.

**Capture and access operations:**

- ``ping``;
- ``session_open`` (§4.3), only through ``mcp``, once per connection, under the configured
  session binding (profile §3.2: conservative, D-177);
- ``capture_direct`` (§8.1), only through ``cli``: the owner's direct entry, with no session;
- ``config_apply`` (§17), only through ``cli``: the owner's direct entry of the configuration
  file ``upmsd`` was started with;
- ``save_note`` (§8.1, §8.4) and ``expand`` (§10.8), only through ``mcp`` and only in the
  connection's session. Each answer is an agent-facing result (``delivery``): the rendered
  envelope, the content if any, and for content the release right; every refusal of these
  operations is itself a size-accounted envelope, except ``release_unavailable`` and
  ``release_revoked``;
- ``save_checkpoint`` through ``cli`` or an open MCP session, with a size-accounted receipt;
- ``capture_turn`` through the configured adapter, for an existing owner session;
- ``set_session_grant`` through ``cli``, and ``explain_access`` through either front end;
- ``begin_send`` and ``end_send`` (§13.2), only through ``mcp``, for a right this connection
  was handed.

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
import json
import os
import select
import signal
import socket
import stat
import struct
import subprocess
import sys
import threading
import time
from contextlib import ExitStack, contextmanager
from contextvars import copy_context
from pathlib import Path
from dataclasses import dataclass, field

import psycopg

from . import label_index
from . import embedding
from . import authz, capture, config, coordination, credentials, crypto, delivery, overview, reads, refsize
from . import gateb_b0d_lock, gateb_entry, gateb_lock, hostcheck, mirror, resources
from . import archive_ops, backup, canonical, deletion, history, keys, lifecycle, outbox, purge, release, sessions
from . import reconcile as archive_reconcile
from . import search as retrieval
from . import upgrade_custody
from .committer import CommitResult, Committer, CommitterBusy, derive_request_key
from .db import migrate
from .errors import UpmsError, restore_diagnostic
from .ids import is_id, new_id
from .index_jobs import MODES, REBUILD_QUEUE_LIMIT, RETRY_REASONS, VERSIONS, IndexJobs, Job, worker_lock
from .logged import LoggedOperations
from .objectstore import ObjectStore, ObjectUnavailable, STAGING_EXPIRY_SECONDS
from .process import disable_dumps
from .protocol import ProtocolError, read_frame, request_id, write_frame
from .recovery_log import (CopyUnavailable, FileLogCopy, LogError, PositionConflict, RecoveryLog,
                           read_frames, reconcile, refusal as log_refusal)
from .restore import LOG_KEY_SECRET, handlers, status as restore_status
from . import restore as recovery

TRANSMITTERS = ("cli", "mcp")
MAX_TEXT_FIELD = 256          # integration names, builds, session keys


# The exit status of a daemon whose serving session was lost (contract 0.2, M5); distinct from 2
# (invalid configuration) and 3 (start refused). A supervisor restarts it; the restart passes M4 again.
FENCED_EXIT = 4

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
        self.core_conninfo = core_conninfo or cfg.core_conninfo()
        self.kms = kms if kms is not None else crypto.LocalKeyStore(cfg.key_store, create=False)
        log_key = self.kms.get_secret(LOG_KEY_SECRET)
        if log_key is None:
            raise UpmsError("unauthenticated")          # an instance without its log key is not ours
        self.committer = Committer(self.core_conninfo, cfg.tenant, self.kms, derive_request_key(log_key),
                                   data_dir=cfg.data_dir)
        self.committer.disk = resources.Disk(cfg.data_dir, cfg.allocation_bytes)
        self.replica = self.committer.replica = replica
        self.committer.replica_protection = self.protection if replica is not None else None
        self._log_key = log_key
        self.logged: LoggedOperations | None = None
        self.purge: purge.Controller | None = None
        self.archives: archive_ops.ArchiveOperations | None = None
        self.backup_config_lock = threading.Lock()
        self._replica_retry_lock = threading.Lock()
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
        # Reference tokens from the pinned encoding file; without it no agent-facing result can be
        # sized, so none is released (reading I-74).
        if sizer is None:
            try:
                sizer = refsize.ReferenceTokens(refsize.default_path(cfg.data_dir))
            except refsize.TokenizerUnavailable:
                _log("tokenizer_unavailable")
        self.sizer = sizer
        if self.replica is not None:
            self.replica.hook = self.failpoints.hit
        self.delivery = (delivery.Delivery(self.committer, sizer, self.failpoints,
                                           allowance=cfg.task_content_ref, engine_ms=cfg.task_engine_ms)
                         if sizer is not None else None)
        self.payload_repairs: dict[str, str] = {}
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
        # A commit checks only that the serving session is alive: the registry is checked when a
        # request is admitted and, for a logged entry, again in its authorization phase, where a
        # lost registry is a typed void receipt (I-3), not a fence (M6).
        self.committer.serving_check = lambda: self.require_serving(registry=False)
        self._recover_payloads = True
        self.restore_pending = None
        self.restored = False

    @property
    def server_key(self) -> bytes:
        """The token key (§5.1), provisioned before this instance starts."""
        return self._server_key if self._server_key is not None else credentials.server_key(self.kms)

    def require_serving(self, *, registry: bool = True) -> None:
        """D4 §5.4 at the serving boundary: the serving session is alive and, unless ``registry`` is
        false, its registry is this code's. A session found lost, by a failed check or already
        closed, fences the instance for good (M5); one released on purpose is not serving."""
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
            except psycopg.Error:
                self._lose()
                raise UpmsError("fenced") from None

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
            self.hold_serving()
        try:
            self._start()
        except BaseException:
            if not held:
                self.release_serving()
            raise

    def hold_serving(self) -> None:
        """§5.4 at admission (M4): open the serving session and check the registry on it."""
        with self._serving_mutex:
            if self.fenced.is_set() or self._serving_state == "lost":
                raise UpmsError("fenced")             # a fenced instance is never admitted again (M5)
            if self._serving_state == "held":
                if self._serving is None or self._serving.closed:
                    self._lose()                      # held and gone: lost, not reopened
                raise UpmsError("fenced")             # one serving session per instance
            self._serving = migrate.serve(self.core_conninfo)
            self._serving_state = "held"

    def release_serving(self) -> None:
        """End the serving session on purpose (the instance stops serving); not a fence."""
        with self._serving_mutex:
            if self._serving is not None:
                self._serving.close()
                self._serving = None
            if self._serving_state == "held":
                self._serving_state = "released"

    def _start(self) -> None:
        with psycopg.connect(self.core_conninfo, autocommit=True) as c:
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
                if error.code != "recovery_log_unavailable":
                    raise
                _log("restore_replay_pending", code=restore_diagnostic(error))
                self.restore_pending = rid
                return
            except CopyUnavailable as error:
                _log("restore_replay_pending", code=restore_diagnostic(log_refusal(error)))
                self.restore_pending = rid
                return
        self.committer.acquire()
        if pending is None:
            self.authenticator.start(self.places, hook=self.failpoints.hit)
        local = FileLogCopy.open_local(self.cfg.local_log)
        with psycopg.connect(self.core_conninfo, autocommit=True) as conn:
            cfg = backup.current_config(conn, self.cfg.tenant)
            restored = conn.execute("SELECT restore_id FROM upms_meta.restore_state WHERE tenant_id = %s"
                                    " AND state = 'open' ORDER BY started_at DESC LIMIT 1",
                                    (self.cfg.tenant,)).fetchone()
        self.restored = restored is not None
        if cfg and cfg["replica_enabled"] and self.replica is None and self.restored:
            from .replica import Core

            remote = recovery.restore_remote(self.core_conninfo, self.cfg.tenant, restored[0])
            self.replica = self.committer.replica = Core(None, remote, None)
            self.committer.replica_protection = self.protection
        remote = None
        if self.replica is not None:
            self.replica.startup_replay = True
        if cfg and cfg["replica_enabled"]:
            if self.replica is None:
                raise UpmsError("plan_invalid", reason="replica_unconfigured")
            try:
                if self.replica.log_copy is None:
                    # A recovered source can prove the prefix while leaving the
                    # replacement instance without an off-site endpoint.
                    raise CopyUnavailable
                reconcile(self._log_key, local, self.replica.log_copy)
                remote = self.replica.log_copy
            except CopyUnavailable:
                raw = local.raw()
                frames, end = read_frames(raw)
                with psycopg.connect(self.core_conninfo, autocommit=True) as conn:
                    recorded = conn.execute(
                        "SELECT coalesce(max(log_position), 0) FROM canonical.idempotency WHERE tenant_id = %s",
                        (self.cfg.tenant,)).fetchone()[0]
                if not frames or end != len(raw) or len(frames) < recorded:
                    raise LogError("cannot reconcile a missing or torn local log without the off-site copy",
                                   reason="invalid_local_prefix") from None
                self.replica.startup_pending = True
        else:
            reconcile(self._log_key, local, None)
        self.logged = LoggedOperations(self.committer, RecoveryLog(self._log_key, local, remote),
                                       handlers(self.cfg.tenant, committer=self.committer,
                                                store=self.store, hook=lambda name: self.failpoints.hit(name)),
                                       hook=self.failpoints.hit)
        self._server_key = credentials.server_key(self.kms)
        if self.replica is None:
            self.complete_key_destructions()
            self.logged.resolve_unresolved()
        else:
            try:
                self.retry_replica()
            except (CopyUnavailable, crypto.KmsUnavailable):
                if not self.replica.active:
                    raise
            except UpmsError as error:
                if not self.replica.active or error.code not in ("replica_unavailable", "recovery_log_unavailable"):
                    raise
        self.purge = purge.Controller(self.logged, self.index_jobs, self.store, log=_log,
                                     hook=lambda name: self.failpoints.hit(name))
        if self.replica is None:
            self.recover_payloads()
        with psycopg.connect(self.core_conninfo, autocommit=True) as conn:
            recovery_principal = conn.execute(
                "SELECT principal_id FROM canonical.principal WHERE tenant_id = %s AND service_name = 'recovery'",
                (self.cfg.tenant,)).fetchone()[0]
        self.archives = archive_ops.ArchiveOperations(self, recovery_principal, log=_log)
        self.restore_pending = None

    def complete_key_destructions(self):
        keys.complete_destructions(self.committer)

    def recover_payloads(self):
        lifecycle.expire_stages(self.logged)
        self.payload_repairs = capture.recover_publishes(self.committer, self.store)
        self._recover_payloads = False

    def retry_replica(self):
        with self._replica_retry_lock:
            self.logged.retry_replica()
            if self._recover_payloads:
                self.complete_key_destructions()
                self.recover_payloads()
            self.replica.startup_replay = False
            if mirror.pending_copy(self.committer) is not None:
                with self.committer._commit_lock, psycopg.connect(self.core_conninfo, autocommit=True) as conn:
                    secondary = mirror.pending_copy(self.committer)
                    if secondary is None:
                        return
                    current = mirror.current(conn, self.cfg.tenant, secondary)
                    if not current:
                        self.payload_repairs = capture.recover_publishes(self.committer, self.store)
                        mirror.purge(secondary, mirror.tombstones(conn, self.cfg.tenant))
                        current = mirror.current(conn, self.cfg.tenant, secondary)
                    if current:
                        purge.resynchronized(self.committer, verify=lambda: self.replica.status(
                            conn, self.cfg.tenant, self.logged.log, self.kms) == "core_synchronized")

    def protection(self, conn, now=None):
        from .restore_command import restore_custody

        core = None if self.replica is None else self.replica.status(conn, self.cfg.tenant, self.logged.log, self.kms)
        synchronized = False
        if self.replica is not None and self.replica.mirror is not None and core == "core_synchronized":
            synchronized = mirror.current(conn, self.cfg.tenant, self.replica.mirror)
            if not synchronized:
                core = "resynchronizing"
        result = backup.protection(conn, self.cfg.tenant, now=now, replica_core=core,
                                   replica_synchronized=synchronized)
        custody = restore_custody(self.cfg.data_dir)
        if custody:
            result["restore_custody"] = custody
        return result

    def configuration_applied(self) -> bool:
        with psycopg.connect(self.core_conninfo, autocommit=True) as c:
            row = config.latest_revision(c, self.cfg.tenant)
        return row is not None and row[1] == self.cfg.digest

    def close(self) -> None:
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
    index_lane: tuple[str, float] | None = field(default=None, repr=False)
    index_lock: psycopg.Connection | None = field(default=None, repr=False)
    index_staging: ExitStack = field(default_factory=ExitStack, repr=False)
    _kit_public: tuple | None = field(default=None, repr=False)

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
        with psycopg.connect(inst.core_conninfo, autocommit=True) as c:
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
        inst = self.daemon.instance
        try:
            if set(frame) != {"op", "credential"}:
                raise ValueError
            principal = inst.authenticator.authenticate(bytes.fromhex(frame["credential"]))
        except (ValueError, TypeError):
            raise UpmsError("unauthenticated") from None
        with psycopg.connect(inst.core_conninfo, autocommit=True) as c:
            if c.execute("SELECT service_name FROM canonical.principal WHERE tenant_id = %s AND principal_id = %s",
                         (inst.cfg.tenant, principal)).fetchone() != ("indexer",):
                raise UpmsError("unauthenticated")
        self.transmitter, self.transmitter_name = principal, "indexer"
        return {"transmitter": "indexer"}

    # -------------------------------------------------- requests
    def handle(self, frame: dict) -> dict:
        """One request frame's answer. ``ProtocolError`` closes the connection."""
        rid = request_id(frame)
        op, args = frame.get("op"), frame.get("args", {})
        inst = self.daemon.instance
        restore_operation = op in ("restore_acknowledge", "restore_attest_continuity", "restore_resolve")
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
            if op == "hostcheck":
                return {"id": rid, "result": fn(self, args)}
            if pending is not None and op not in ("status", "restore_acknowledge", "restore_attest_continuity"):
                with reads.read_snapshot(self.daemon.instance.core_conninfo) as conn:
                    status = restore_status(conn, self.daemon.instance.cfg.tenant)
                raise UpmsError("restore_unproven", **status.get("restore_unproven", {"restore_id": pending}))
            if pending is None and op not in ("ping", "config_apply") and not self.daemon.configured():
                raise UpmsError("forbidden", reason="configuration_unapplied")
            replica = self.daemon.instance.replica
            if (replica is not None and replica.startup_replay
                    and op not in ("ping", "status", "backup_status", "backup_config_set")
                    and not (op == "backup_inventory" and args.get("rescan", False) is False)):
                if replica.log_conflicted:
                    raise PositionConflict("replica log requires recovery")
                if inst.restored:
                    if replica.log_copy is None or replica.startup_pending:
                        reason = "not_configured" if replica.log_copy is None else "unreachable"
                        raise UpmsError("recovery_log_unavailable", pending=True, copy="offsite", reason=reason)
                    if replica.active and not replica.kms_ready:
                        reason = ("replacement_standby_required" if replica.standby is None
                                  else "secondary_kms_unavailable")
                        raise UpmsError("replica_unavailable", reason=reason)
                    copy = "offsite" if inst.logged is not None and inst.logged.log.pending else "local"
                    raise UpmsError("recovery_log_unavailable", pending=True, copy=copy, reason="copy_pending")
                raise UpmsError("recovery_log_unavailable", pending=True)
            task = args.get("task_ref") if isinstance(args, dict) else None
            if (self.transmitter_name == "mcp" and isinstance(task, str) and inst is not None
                    and inst.delivery is not None and not delivery.task_ref_fits(inst.delivery.sizer, task)):
                # Every agent operation: a reference whose JSON string exceeds the bound could not ride
                # in a next call inside the envelope (SC-I11AR6-01, F-I11AR6-02).
                return {"id": rid, "result": self._refusal(self._caller(), op,
                                                           UpmsError("plan_invalid", reason="task_ref"), None)}
            if op in ("capture_direct", "capture_turn", "save_note", "save_checkpoint",
                      "add_rendering"):
                with self.daemon.processing.capture():
                    return {"id": rid, "result": fn(self, args)}
            from . import escalation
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
            current = escalation.arguments.set(args)
            capability = escalation.grant.set(approved)
            try:
                return {"id": rid, "result": fn(self, args)}
            finally:
                escalation.grant.reset(capability)
                escalation.arguments.reset(current)
        except PositionConflict as error:
            if inst.restored or restore_operation:
                return {"id": rid, **log_refusal(error).to_dict()}
            return {"id": rid, "error": "recovery_log_unavailable", "reason": "log_conflict"}
        except (LogError, CopyUnavailable) as error:
            if inst.restored or restore_operation:
                return {"id": rid, **log_refusal(error).to_dict()}
            raise
        except UpmsError as e:
            fields = e.to_dict()
            if (e.code == "recovery_log_unavailable" and "copy" not in fields
                    and (inst.restored or restore_operation)):
                fields.update(copy="offsite", reason="unreachable")
            return {"id": rid, **fields}
        except (psycopg.OperationalError, psycopg.InterfaceError):
            # Database work of an admitted request failed. If the serving session is lost (the server
            # went away), the answer is typed on this live connection (M5): an agent session gets
            # ``release_unavailable`` (I-78), any other client ``fenced``. Otherwise, as before.
            try:
                inst.require_serving(registry=False)
            except UpmsError:
                if inst.fenced.is_set():
                    return {"id": rid, "error": "release_unavailable" if self.transmitter_name == "mcp" else "fenced"}
            raise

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
            work = inst.index_jobs.work(conn=conn)
            result["queue_depth"] = {"index": len(work), "explicit_rebuilds": queued}
            result["processing"] = self.daemon.processing.status()
            result["processing"]["deferred"] = (queued >= REBUILD_QUEUE_LIMIT
                                                 or bool(work) and result["disk"]["state"] == "disk_reserve"
                                                 or result["processing"]["index_in_flight"] == 2
                                                 or bool(work) and result["processing"]["capture_in_flight"] > 0)
            result["coverage"] = {"unindexed_spans": {
                tier: inst.index_jobs.unprocessed_spans(conn, tier) for tier in VERSIONS}}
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
            result["scheduled_deletions"] = deletion.scheduled(conn, tenant)
            result["integration_defects"] = {"missing_declarations": conn.execute(
                "SELECT count(*) FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
                " WHERE e.tenant_id = %s AND e.witness_principal = %s"
                " AND channel = 'captured_turn' AND declarations_state = 'missing'"
                " AND 'M' = ANY(r.source_classes)",
                (tenant, self.owner)).fetchone()[0]}
            repairs = inst.payload_repairs
            revisions = conn.execute(
                "SELECT revision_id FROM canonical.event WHERE tenant_id = %s AND witness_principal = %s"
                " AND revision_id = ANY(%s) ORDER BY revision_id", (tenant, self.owner, list(repairs)))
            result["payload_repairs"] = []
            for revision, in revisions:
                unit, digest, _ = capture.parse_payload_ref(repairs[revision])
                try:
                    inst.store.get(unit, digest)
                except ObjectUnavailable:
                    result["payload_repairs"].append({"revision_id": revision, "state": "payload_unavailable"})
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
        reply = recovery.resolve(inst.logged, auth=inst.authenticator, owner_credential=bytes.fromhex(args["credential"]),
                                 position=position, choice=choice, request_id=request)
        preview = reply.pop("reissue_confirmation", None)
        if preview is not None:
            page = deletion.preview_page(
                inst.delivery, inst.server_key, authz.Caller(self.owner), preview["scope"], self.connection_id,
                str(self.peer.pid), {"preview_ref": preview["preview_ref"]}, "delete_preview",
                preview["preview_ref"], preview)
            reply["reissue_confirmation"] = {"request_id": preview["request_id"],
                                             "preview_ref": preview["preview_ref"], "page": self._give(page)}
        return {k: _commit_result(v) if isinstance(v, CommitResult) else v for k, v in reply.items()}

    def op_restore_review(self, args):
        inst = self._backup_reauthenticate(args)
        scope = args.get("scope")
        if not is_id(scope):
            raise UpmsError("plan_invalid", reason="review_arguments")
        if set(args) == {"scope", "credential", "reason"}:
            with reads.read_snapshot(inst.core_conninfo) as conn:
                if conn.execute("SELECT 1 FROM canonical.scope WHERE tenant_id = %s AND scope_id = %s",
                                (inst.cfg.tenant, scope)).fetchone() is None:
                    raise UpmsError("not_found_or_unauthorized")
                return recovery.review_items(conn, scope)
        fields = {k: v for k, v in args.items() if k not in ("scope", "credential", "reason", "request_id")}
        if set(fields) - {"language_binding"} != {"restore_id", "eligible_processors", "entries", "default_session_grant"}:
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
            status["triggers"] = archive_ops.trigger_status(conn, inst.cfg.tenant, backup._now())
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
        except archive_ops.Cancelled:
            raise UpmsError("archive_failed", reason="target_unavailable", detail="interrupted") from None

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
        with inst.backup_config_lock:
            with reads.read_snapshot(inst.core_conninfo) as conn:
                cfg = backup.current_config(conn, inst.cfg.tenant)
            prior = cfg or {"revision_no": 0, "targets": [], "replica_enabled": False,
                            "recovery_public_key": None, "signing_public_key": None}
            expected = args.get("expected_revision", prior["revision_no"])
            targets = args.get("targets", prior["targets"])
            recovery, signing = prior["recovery_public_key"], prior["signing_public_key"]
            if "confirmation" in args:
                if self._kit_public is None or args["confirmation"] != self._kit_public[2]:
                    raise UpmsError("plan_invalid", reason="kit_not_confirmed")
                recovery, signing = self._kit_public[:2]
            result = inst.logged.run(principal=self.owner, request_id=_request(args), operation="backup_config",
                                     args={"expected_revision": expected, "targets": targets,
                                           "replica_enabled": args.get("replica_enabled", prior["replica_enabled"]),
                                           "recovery_public_key": recovery, "signing_public_key": signing})
            out = dict(result.result)
            if "error" in out:
                raise UpmsError(out.pop("error"), **out)
            if inst.replica is not None and not inst.replica.active and inst.replica.startup_replay:
                # Complete the local-only startup pass before acknowledging the
                # owner's disable. Immediate follow-up requests must see the new mode.
                inst.retry_replica()
            if "confirmation" in args:
                self._kit_public = None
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
            with psycopg.connect(inst.core_conninfo, autocommit=True) as c:
                scope = inst.committer.result_scope_for(c, self.owner, None)
        if not is_id(scope):
            raise UpmsError("not_found_or_unauthorized")
        decl = args.get("declarations")
        if decl is not None and not (isinstance(decl, list) and all(isinstance(d, dict) for d in decl)):
            raise UpmsError("capture_rejected", reason="declaration_kind")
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

    def op_capture_turn(self, args: dict) -> dict:
        inst = self.daemon.instance
        if inst.cfg.capture_adapter_principal is None or self.transmitter != inst.cfg.capture_adapter_principal:
            raise UpmsError("forbidden", reason="capture_adapter")
        if set(args) - {"request_id", "session_id", "role", "text", "marks", "declarations", "frame",
                        "source_message_id"}:
            raise UpmsError("plan_invalid", reason="argument")
        session_id, message_id = args.get("session_id"), args.get("source_message_id")
        if not is_id(session_id):
            raise UpmsError("not_found_or_unauthorized")
        if message_id is not None and (not _short(message_id) or "\x00" in message_id):
            raise UpmsError("capture_rejected", reason="source_message_id")
        if args.get("role") in ("user", "tool") and "declarations" in args:
            raise UpmsError("capture_rejected", reason="declaration_speaker")
        r = capture.capture_turn(
            inst.committer, inst.store, principal=self.owner, session_id=session_id, transmitter=self.transmitter,
            role=args.get("role"), request_id=_request(args), scope=self._home_scope(),
            text=_text_bytes(args.get("text")), marks=capture.parse_marks(args.get("marks", [])),
            declarations=capture.parse_declarations(args), frame=args.get("frame", {}), source_message_id=message_id,
            hook=inst.failpoints.hit)
        return _commit_result(r)

    def op_set_session_grant(self, args: dict) -> dict:
        inst = self.daemon.instance
        rid = _request(args)
        state = {k: v for k, v in args.items() if k != "request_id"}
        state.setdefault("scope_id", self._home_scope())
        r = inst.logged.run(principal=self.owner, request_id=rid, operation="session_grant",
                            args=state, transmitter=self.transmitter)
        cutoff = r.result.get("barrier_cutoff")
        if cutoff is not None:
            release.wait_for_senders(inst.committer, cutoff)
        return _commit_result(r)

    def _scope_control(self, args, operation):
        inst = self._backup_owner()
        if inst.logged is None:
            raise UpmsError("unsupported_in_slice")
        state = {k: v for k, v in args.items() if k != "request_id"}
        return _commit_result(inst.logged.run(principal=self.owner, request_id=_request(args),
                                              operation=operation, args=state))

    def op_set_permissions(self, args):
        return self._scope_control(args, "permission_revision")

    def op_set_scope_config(self, args):
        return self._scope_control(args, "scope_config")

    def op_add_restriction_tag(self, args):
        return self._scope_control(args, "restriction_tag")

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
            with psycopg.connect(inst.core_conninfo, autocommit=True) as c:
                self._home = inst.committer.result_scope_for(c, self.owner, None)
        return self._home

    def _refusal(self, caller: authz.Caller, operation: str, e: UpmsError, task_ref,
                 max_content=None) -> dict:
        """A refusal to an agent session is an envelope with its own size-only entry (§10.10)."""
        if e.code == "replica_unavailable" and operation in (
                "save_note", "save_checkpoint", "add_rendering", "capture_turn"):
            raise e
        if e.code in ("release_unavailable", "release_revoked"):
            raise UpmsError(e.code)
        return self.daemon.instance.delivery.acknowledge(
            caller=caller, operation=operation, home_scope=self._home_scope(),
            task_ref=task_ref if isinstance(task_ref, str) and 0 < len(task_ref) <= 128 else None,
            error=e.to_dict(), max_content=max_content).frame()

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
            if task_ref is not None and not (isinstance(task_ref, str) and 0 < len(task_ref) <= 128):
                raise UpmsError("plan_invalid", reason="task_ref")
            if adding_rendering:
                edit = rendering.parse(args.get("of_revision"), args.get("of_span"), args.get("edits"),
                                       args.get("context_drawn_on", []))
                text, marks = "", args.get("marks", [])
            else:
                text, marks = note_text(args)
            if not isinstance(text, str):
                raise UpmsError("capture_rejected", reason="text")
            if not isinstance(marks, list) or not all(
                    isinstance(m, list) and len(m) == 3 and type(m[0]) is int and type(m[1]) is int
                    and isinstance(m[2], str) for m in marks):
                raise UpmsError("capture_rejected", reason="input_mode_marks")
            decl = args.get("declarations")
            if decl is not None and not (isinstance(decl, list) and all(isinstance(d, dict) for d in decl)):
                raise UpmsError("capture_rejected", reason="declaration_kind")
            scope = args.get("scope") or self._home_scope()
            if not is_id(scope):
                raise UpmsError("not_found_or_unauthorized")
            write = capture.add_rendering if adding_rendering else capture.save_note
            content = {"edit": edit} if adding_rendering else {"text": text.encode("utf-8")}
            r = write(inst.committer, inst.store, principal=self.owner, session_id=self.session_id,
                      request_id=_request(args), scope=scope, **content,
                      marks=[capture.ClassRun(a, b, c) for a, b, c in marks], declarations=decl,
                      hook=inst.failpoints.hit)
        except UpmsError as e:
            return self._refusal(caller, operation, e, task_ref)
        return self._capture_ack(caller, operation, r, decl, task_ref)

    def _capture_ack(self, caller, operation, r, decl, task_ref, max_content=None):
        if r.outcome == "committed" and "revision_id" not in r.result and "error" not in r.result:
            return self._refusal(caller, operation, UpmsError("payload_unavailable", reason="result"),
                                 task_ref, max_content)
        if r.outcome != "committed" or "error" in r.result:
            return self._refusal(caller, operation, UpmsError(r.result["error"], **{
                k: v for k, v in r.result.items() if k != "error"}), task_ref, max_content)
        # Writes echo nothing: identities, status and counts (§10.10).
        ack = {"revision_id": r.result["revision_id"], "spans": r.result.get("spans"),
               "source_classes": r.result.get("source_classes"), "declarations": len(decl or []),
               "replayed": r.replayed}
        return self.daemon.instance.delivery.acknowledge(caller=caller, operation=operation,
                home_scope=self._home_scope(), task_ref=task_ref, max_content=max_content, result=ack).frame()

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
            if operation == "record_coordination" and "offer_ref" in args:
                if set(args) - {"offer_ref", "task_ref", "max_content", "continuation_token"}:
                    raise UpmsError("plan_invalid", reason="argument")
                result = coordination.referenced_offer(inst.committer, caller, args["offer_ref"])
                return self._give(coordination.offer_result(
                    inst.delivery, inst.server_key, caller, self.connection_id, str(self.peer.pid), result,
                    scope=result.result["offer"]["scope"], task_ref=task, max_content=bound,
                    continuation=args.get("continuation_token"), by_reference=True))
            if args.get("detail") not in (None, *reads.LAYERS):
                raise UpmsError("plan_invalid", reason="detail")
            delivery_context = {"request_id", "max_content", "task_ref", "detail", "continuation_token"}
            logical = {k: v for k, v in args.items() if k not in delivery_context}
            scope = logical.get("scope", self._home_scope())
            if not is_id(scope):
                raise UpmsError("not_found_or_unauthorized")
            continuation = args.get("continuation_token")
            if operation == "record_coordination" and continuation is not None and not logical:
                result = coordination.continued_offer(inst.committer, inst.server_key, caller, continuation)
                scope = result.result["offer"]["scope"]
            else:
                write = coordination.record if operation == "record_coordination" else coordination.close
                admission = {"processing": self.daemon.processing} if operation == "record_coordination" else {}
                result = write(inst.committer, caller, scope, _request(args), logical, self.transmitter, **admission)
            if "error" in result.result:
                error = result.result
                raise UpmsError(error["error"], **{k: v for k, v in error.items() if k != "error"})
            if "offer" in result.result:
                out = coordination.offer_result(
                    inst.delivery, inst.server_key, caller, self.connection_id, str(self.peer.pid), result,
                    scope=scope, task_ref=task, max_content=bound, continuation=args.get("continuation_token"))
                return self._give(out)
            if "revision_id" not in result.result and "result_content_deleted" not in result.result:
                raise UpmsError("payload_unavailable", reason="result")
            return inst.delivery.acknowledge(
                caller=caller, operation=operation, home_scope=self._home_scope(), task_ref=task,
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
                result = inst.logged.run(principal=caller.principal, request_id=identity, operation=kind,
                                         args={**logical, "actor_session": caller.session_id})
                inst.logged.handlers[kind].finish(result)
            else:
                result = lifecycle.set_suppression(inst.committer, caller, operation, identity, logical)
                cutoff = result.result.get("barrier_cutoff")
                if cutoff is not None:
                    release.wait_for_senders(inst.committer, cutoff, proactive_only=True,
                                             before_position=result.result.get("proactive_cutoff_position"))
            receipt = {k: v for k, v in result.result.items()
                       if k not in ("barrier_cutoff", "proactive_cutoff_position")}
            if "error" in receipt:
                raise UpmsError(receipt.pop("error"), **receipt)
            return inst.delivery.acknowledge(
                caller=caller, operation=operation, home_scope=self._home_scope(), task_ref=task,
                max_content=bound, result={**receipt, "replayed": result.replayed}).frame()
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
                result = inst.logged.run(principal=caller.principal, request_id=request, operation=kind,
                                         args={**selected, **fields, "actor_session": caller.session_id})
            elif operation == "cancel_deletion" and set(fields) == {"deletion_id"} and is_id(fields["deletion_id"]):
                result = inst.logged.run(principal=caller.principal, request_id=request,
                                         operation="deletion_cancel",
                                         args={**fields, "actor_session": caller.session_id})
            elif operation == "deletion_attest" and fields.get("kind") in (
                    "attest_copy", "attest_no_outside_copies"):
                result = inst.logged.run(principal=caller.principal, request_id=request,
                                         operation="attestation", args=fields)
            else:
                raise UpmsError("plan_invalid", reason="argument")
            document = result.result.get("preview") or result.result.get("fresh_preview")
            if document is not None:
                return self._give(deletion.preview_page(
                    inst.delivery, inst.server_key, caller, home, self.connection_id,
                    str(self.peer.pid), args, operation, result.result_id, document,
                    changed="fresh_preview" in result.result, historical=historical,
                    prior_token=result.result.get("confirmation_token")))
            receipt = dict(result.result)
            if "error" in receipt:
                code = receipt.pop("error")
                receipt.pop("fresh_preview", None)
                raise UpmsError(code, **receipt)
            if operation == "delete_confirm" and receipt.get("status") == "requested":
                deletion.finish(inst.logged, receipt["deletion_id"])
                deletion.seal_pending_receipt(inst.committer, result.result_id)
                receipt["status"] = "serving_blocked"
            return inst.delivery.acknowledge(
                caller=caller, operation=operation, home_scope=home, task_ref=task,
                max_content=bound, result={**receipt, "replayed": result.replayed}).frame()
        except crypto.KmsUnavailable:
            return self._refusal(caller, operation, UpmsError("payload_unavailable", reason="kms"), task, bound)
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
                process_id=str(self.peer.pid), args=args, home_scope=self._home_scope(), operation=operation))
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
                                   connection_id=self.connection_id, process_id=str(self.peer.pid), args=args,
                                   home_scope=self._home_scope(), processing=self.daemon.processing,
                                   configuration=inst.cfg.retrieval_configuration,
                                   ordering=inst.cfg.retrieval_ordering)
            return self._give(out)
        except UpmsError as error:
            return self._refusal(caller, "search", error, task, bound)

    def op_approve(self, args: dict) -> dict:
        from . import escalation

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
                                    process_id=str(self.peer.pid), args=args, home_scope=self._home_scope())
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
                               connection_id=self.connection_id, process_id=str(self.peer.pid), args=args,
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
            return inst.delivery.acknowledge(
                caller=recipient, operation="explain_access", home_scope=self._home_scope(),
                task_ref=task, max_content=maximum, detail=detail, result=result).frame()
        except delivery.EnvelopeTooLarge:
            next_args = {"target": target, "detail": "index"}
            if task is not None:
                next_args["task_ref"] = task
            remaining = inst.delivery.remaining(recipient, inst.delivery.allowance(recipient, task))
            return inst.delivery.envelope_only(
                caller=recipient, operation="explain_access", home_scope=self._home_scope(),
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
            revision = args.get("revision")
            is_coordination = False
            if args.get("continuation") is None and is_id(revision):
                with reads.read_snapshot(inst.core_conninfo) as conn:
                    is_coordination = authz.readable(conn, caller, revision) and conn.execute(
                        "SELECT 1 FROM canonical.coordination WHERE tenant_id = %s AND revision_id = %s",
                        (inst.cfg.tenant, revision)).fetchone() is not None
            if is_coordination:
                fields = {k: args[k] for k in ("detail", "task_ref", "max_content") if k in args}
                out = overview.get(inst.delivery, inst.store, inst.server_key, caller=caller,
                                   connection_id=self.connection_id, process_id=str(self.peer.pid), args=fields,
                                   home_scope=self._home_scope(), operation="expand", revision=revision)
            else:
                out = reads.expand(inst.delivery, inst.store, inst.server_key, caller=caller,
                                   connection_id=self.connection_id, process_id=str(self.peer.pid), args=args,
                                   home_scope=self._home_scope())
        except UpmsError as e:
            return self._refusal(caller, "expand", e, args.get("task_ref"))
        if out.right_id is not None:
            self.rights.add(out.right_id)
        return out.frame()

    def op_index_schedule(self, args: dict) -> dict:
        lane = args.get("lane")
        if set(args) - {"lane"} or lane not in (None, "ordinary", "sweep"):
            raise UpmsError("plan_invalid", reason="index_trigger")
        jobs = self.daemon.instance.index_jobs
        if lane is None:
            return {"work": [job for tier in VERSIONS for job in jobs.schedule(tier=tier)]}
        with psycopg.connect(jobs.committer.conninfo, autocommit=True) as c:
            held = purge.held_scopes(c, jobs.tenant)
            selected = jobs.lane(jobs.work(conn=c), lane, held=held)
        processing = self.daemon.processing
        processing.purge_scopes(held)
        processing.assignment(lane, selected[0]["scope"] if selected else None)
        return {"work": [{k: v for k, v in job.items() if k not in ("oldest", "pending_spans", "requested")} for job in selected]}

    def op_index_begin(self, args: dict) -> dict:
        scope, mode = args.get("scope"), args.get("mode")
        tier = args.get("tier", "E1")
        lane = args.get("lane")
        scheduled = args.get("scheduled", False)
        version = args.get("embedding_version", self.daemon.instance.index_jobs.served.number)
        if (set(args) - {"scope", "mode", "tier", "lane", "embedding_version", "scheduled"} or not is_id(scope)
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
            processing.enter(lane, phase="lock_wait")
            self.index_lane = (lane, processing.clock())
        try:
            self.index_lock = psycopg.connect(jobs.committer.conninfo, autocommit=True)
            lock = worker_lock(jobs.tenant, scope, tier + "/daemon")
            if not self.index_lock.execute("SELECT pg_try_advisory_lock(%s)", (lock,)).fetchone()[0]:
                raise UpmsError("processing_deferred", reason="worker_lock")
            self.index_job = jobs.begin(scope, mode, tier, version, due=scheduled, sweep=lane == "sweep",
                                        acquired=lambda: processing.transition(lane, lane))
        except BaseException as error:
            reason = error.fields.get("reason") if isinstance(error, UpmsError) else None
            phase = {"purge_priority": "deferred", "worker_lock": "lock_wait"}.get(reason, "idle")
            self._leave_index_lane(next_phase=phase)
            raise
        return self.index_job.descriptor()

    def _leave_index_lane(self, *, next_phase="idle"):
        if self.index_lock is not None:
            self.index_lock.close()
            self.index_lock = None
        if self.index_lane is not None:
            lane, started = self.index_lane
            self.index_lane = None
            processing = self.daemon.processing
            processing.leave(lane, processing.clock() - started, next_phase=next_phase)

    def op_index_blocked(self, args):
        scope, tier, lane = args.get("scope"), args.get("tier"), args.get("lane")
        if not is_id(scope) or tier not in VERSIONS or lane not in ("ordinary", "sweep"):
            raise UpmsError("plan_invalid", reason="index_job")
        self.daemon.processing.assignment(lane, scope)
        self.daemon.processing.refused(lane, "lock_wait")
        return {}

    def _check_index_lease(self, job):
        try:
            lock = worker_lock(self.daemon.instance.index_jobs.tenant, job.segment.scope,
                               job.segment.tier + "/daemon")
            held = self.index_lock.execute(
                "SELECT 1 FROM pg_locks WHERE locktype = 'advisory' AND pid = pg_backend_pid()"
                " AND classid::bigint = %s AND objid::bigint = %s AND objsubid = 1 AND granted",
                ((lock >> 32) & 0xffffffff, lock & 0xffffffff)).fetchone()
        except (AttributeError, psycopg.Error):
            held = None
        if held is None:
            raise UpmsError("revision_conflict", reason="index_lease")

    def op_index_key(self, args: dict) -> dict:
        job, unit = self.index_job, args.get("unit")
        prior = args.get("prior")
        if (job is None or set(args) - {"unit", "prior"} or (unit is not None and not is_id(unit))
                or (prior is not None and (unit is not None or not is_id(prior)))):
            raise UpmsError("forbidden", reason="index_attempt")
        jobs = self.daemon.instance.index_jobs
        lease = jobs.lease(job, unit, prior=prior)
        return {"key": lease.use(jobs.clock).hex(), "deadline": lease.deadline}

    def op_index_fields(self, args: dict) -> dict:
        job, unit = self.index_job, args.get("unit")
        if (job is None or set(args) - {"unit", "offset"}
                or (not is_id(unit) and not (unit is None and job.segment.tier in ("A", "E2")))):
            raise UpmsError("forbidden", reason="index_attempt")
        offset = args.get("offset", 0)
        if type(offset) is not int or offset < 0:
            raise UpmsError("plan_invalid", reason="index_fields_offset")
        return self.daemon.instance.index_jobs.input_fields(job, unit, offset)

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
                jobs.committer.internal(lambda txn: jobs.discard_batch(txn, job.segment.scope, job.segment.tier))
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
        return {}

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
        self.index_staging.close()
        self._leave_index_lane()
        committer = self.daemon.instance.committer
        uncertain = []
        for right in sorted(self.rights):
            try:
                with psycopg.connect(committer.conninfo, autocommit=True) as c:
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


def _text_bytes(value: object) -> bytes:
    if not isinstance(value, str):
        raise UpmsError("capture_rejected", reason="text")
    try:
        return value.encode("utf-8")
    except UnicodeEncodeError:
        raise UpmsError("capture_rejected", reason="invalid_utf8") from None



def _budget_task(value):
    if value is not None:
        if not isinstance(value, str) or not 1 <= len(value) <= 128 or "\x00" in value:
            raise UpmsError("plan_invalid", reason="task_ref")
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            raise UpmsError("plan_invalid", reason="task_ref") from None
    return value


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
        if not isinstance(p, dict) or not isinstance(p.get("text"), str) or p.get("origin") not in _ORIGIN \
                or set(p) - {"text", "origin"}:
            raise UpmsError("plan_invalid", reason="parts")
        n = len(p["text"].encode("utf-8"))
        if _ORIGIN[p["origin"]] != "M" and n:
            marks.append([at, at + n, _ORIGIN[p["origin"]]])
        text.append(p["text"])
        at += n
    return "".join(text), marks


def _short(v: object) -> bool:
    return isinstance(v, str) and 0 < len(v) <= MAX_TEXT_FIELD


def _request(args: dict) -> str:
    rid = args.get("request_id")
    if not is_id(rid):
        raise UpmsError("plan_invalid", reason="request_id")
    return rid


def _commit_result(r: CommitResult) -> dict:
    """A receipt: the outcome and the result's identities. The commit position is a consistency
    value and leaves ``upmsd`` only as an opaque token (§5.1; F-I8A-04)."""
    return {"outcome": r.outcome, "result": r.result, "replayed": r.replayed}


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
    "rebuild": (("cli",), Connection.op_rebuild),
    "session_open": (("mcp",), Connection.op_session_open),
    "capture_direct": (("cli",), Connection.op_capture_direct),
    "capture_turn": (("capture",), Connection.op_capture_turn),
    "set_session_grant": (("cli",), Connection.op_set_session_grant),
    "set_permissions": (("cli",), Connection.op_set_permissions),
    "set_scope_config": (("cli",), Connection.op_set_scope_config),
    "add_restriction_tag": (("cli",), Connection.op_add_restriction_tag),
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

    def cancel_quiesce(self):
        with self._admission:
            self._quiescing = False

    def dispatch(self, conn, frame):
        rid = request_id(frame)               # a frame without a well-formed ID cannot be answered (M5)
        with self._admission:
            # Read together, the fence first: no request gets the quiescing answer once fenced (M5).
            if self.instance.fenced.is_set():
                return {"id": rid, "error": "fenced"}
            if self._quiescing:
                return {"id": rid, "error": "restore_incomplete", "reason": "replacing_instance"}
            self._active_requests += 1
        try:
            op = frame.get("op")
            args = frame.get("args")
            launch = (op in ("backup_run", "restore_repair_payloads", "restore_prepare_live")
                      or op == "backup_reconcile" and (not isinstance(args, dict) or args.get("none") is not True)
                      or op == "backup_inventory" and isinstance(args, dict) and args.get("rescan") is True)
            transaction = (gateb_entry.Transaction.LAUNCH if launch else gateb_entry.Transaction.IN_PROCESS)
            try:
                with gateb_entry.admit(self.instance.cfg, transaction):
                    return conn.handle(frame)
            except UpmsError as error:
                return {"id": rid, **error.to_dict()}
        finally:
            with self._admission:
                self._active_requests -= 1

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
        _start_thread(self._project_hubs)
        _start_thread(self._refresh_segments)
        _start_thread(self._detect_deferred_languages)
        if hasattr(self.instance.committer, "label_model"):
            _start_thread(self._embed_labels)
        if self.instance.purge is not None:
            _start_thread(self._purge_deletions)
        if self.instance.archives is not None:
            _start_thread(self._maintenance)
            _start_thread(self._rotate_keys)
        if self.instance.replica is not None:
            _start_thread(self._retry_replica)
            if self.instance.replica.backups is not None:
                _start_thread(self._replica_backups)

    def _detect_deferred_languages(self):
        from . import deferred_language

        while not self._stop.wait(0.5):
            try:
                inst = self.instance
                with gateb_entry.admit(inst.cfg):
                    deferred_language.run_once(inst.index_jobs, self.processing, inst.failpoints.hit)
            except (psycopg.Error, UpmsError) as error:
                _log("language_detection_deferred", kind=type(error).__name__)

    @gateb_entry.guarded(lambda self: self.instance.cfg)
    def _embed_labels_once(self):
        inst = self.instance
        return label_index.run_once(inst.committer, inst.committer.label_model, self.processing,
                                    inst.failpoints.hit)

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
                      psycopg.connect(inst.core_conninfo, autocommit=True) as conn):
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
        while not self._stop.wait(0.25):
            try:
                with gateb_entry.admit(self.instance.cfg):
                    self.instance.index_outbox.drain_ready(128)
            except (Blocked, UpmsError, psycopg.Error) as error:
                _log("index_delivery_retry", kind=type(error).__name__)
            try:
                with gateb_entry.admit(self.instance.cfg):
                    self.instance.projection.run(limit=128)
                    declaration_cursor = referents.backfill(self.instance.committer, declaration_cursor)
            except (Blocked, UpmsError, psycopg.Error) as error:
                _log("projection_retry", kind=type(error).__name__)
                if self._stop.wait(1):
                    return

    def _expire_staging(self) -> None:
        while not self._stop.wait(STAGING_EXPIRY_SECONDS // 12):
            try:
                with gateb_entry.admit(self.instance.cfg):
                    capture.expire_uncommitted(self.instance.committer, self.instance.store)
                    lifecycle.expire_stages(self.instance.logged)
            except (OSError, UpmsError, psycopg.Error) as error:
                _log("staging_cleanup_failed", kind=type(error).__name__)

    def _retry_replica(self):
        while not self._stop.wait(1):
            try:
                with gateb_entry.admit(self.instance.cfg):
                    self.instance.retry_replica()
            except (CopyUnavailable, crypto.KmsUnavailable, UpmsError, psycopg.Error) as error:
                _log("replica_retry", kind=type(error).__name__)
            except LogError:
                self.instance.replica.startup_replay = True
                _log("replica_log_conflict")
                return

    def _maintenance(self):
        while not self._stop.is_set():
            if self.configured():
                try:
                    self.instance.archives.publish_disable_markers()
                    self.instance.archives.tick()
                except Exception as error:
                    _log("archive_retry", kind=type(error).__name__)
            self._stop.wait(15)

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
            conn = Connection(self, peer, process=ProcessHandle.of(sock, peer.pid))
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
                if conn.transmitter_name == "cli" and self.host_checks.has_notices():
                    with (gateb_entry.admit(self.instance.cfg),
                          reads.read_snapshot(self.instance.core_conninfo) as snapshot):
                        is_owner = conn.owner == backup._owner(snapshot, self.instance.cfg.tenant)
                    if is_owner and (notices := self.host_checks.take_notices()):
                        greeting["hostcheck_notices"] = notices
                write_frame(wfile, {"result": greeting})
            except UpmsError as error:
                # A fenced instance says so, for both hello forms (M5); any other failure says nothing.
                write_frame(wfile, {"error": "fenced" if error.code == "fenced" else "unauthenticated"})
                return
            while True:
                frame = read_frame(rfile, declared_files=conn.transmitter_name == "cli")
                if frame is None:
                    return
                result = self.dispatch(conn, frame)
                try:
                    write_frame(wfile, result)
                finally:
                    if (frame.get("op") == "restore_prepare_live" and "result" in result
                            and self.restore_replacement_ready.is_set()):
                        self.shutdown()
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


def pg_start(cfg: config.Config, *, extra_options="") -> None:
    """Start the instance's cluster on its socket only (no TCP listener; profile §3.1)."""
    os.makedirs(cfg.pg_socket_dir, mode=0o700, exist_ok=True)
    sock_dir = os.lstat(cfg.pg_socket_dir)
    if not stat.S_ISDIR(sock_dir.st_mode) or sock_dir.st_uid != os.geteuid() or sock_dir.st_mode & 0o077:
        raise UpmsError("forbidden", reason="pg_socket_directory")
    opts = (f"-c listen_addresses='' -c unix_socket_directories={cfg.pg_socket_dir} -c wal_level=replica"
            " -c synchronous_commit=on -c fsync=on" + (" " + extra_options if extra_options else ""))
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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="upmsd")
    ap.add_argument("--config", required=True)
    ap.add_argument("--bootstrap", action="store_true", help="provision a new instance, then exit (upms init)")
    ap.add_argument("--restore-job", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
    ap.add_argument("--quota-bytes", type=int, default=config.DEFAULT_SCOPE_QUOTA)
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
        print(f"upmsd: invalid configuration: {e}", file=sys.stderr)
        return 2
    if args.restore_job is not None:
        from .restore_command import main as restore_main

        return restore_main(cfg, args.restore_job)
    from .restore_command import sweep_staging, sweep_test_jobs

    try:
        with ExitStack() as cutover_scope, ExitStack() as running, ExitStack() as startup:
            entry, _ = startup.enter_context(gateb_entry.endpoint_route(cfg))
            gateb_entry.require_off_scratch(*filter(None, (
                args.test_replica_mirror, *(args.test_replica or ())[2:], *(args.test_replica_backups or ()))))
            if entry is None:
                startup.close()
            cutover = cutover_scope.enter_context(runtime_acquisition(cfg, suffix=".cutover"))
            lease = running.enter_context(runtime_acquisition(cfg))
            if entry is None:
                with gateb_entry.admit(cfg, gateb_entry.Transaction.LAUNCH):
                    postgres_running = _service_cluster_running(cfg)
                sweep_staging(cfg)
                sweep_test_jobs(cfg)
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
            return _run_instance(cfg, args, postgres_running=postgres_running, startup=startup)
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


def _run_instance(cfg, args, *, postgres_running, startup=None):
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
                backups = Repository(root=root, spool_dir=spool_dir, replication_dsn=replication_dsn)
            replica = Core(Standby(conninfo), LogClient(log_socket), crypto.LocalKeyStore(kms_file, create=False),
                           mirror=ObjectStore(args.test_replica_mirror) if args.test_replica_mirror else None,
                           backups=backups)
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
