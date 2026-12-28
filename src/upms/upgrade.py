"""``upms --config PATH upgrade`` (D4 §5.4, Amendment 8, D-219): the pending migrations of an existing
instance, in one transaction on a private server that is this process's own child.

With ``upmsd``, every worker and ``upms-backup`` stopped and the cluster stopped:

1. Take the runtime locks without waiting (``instance_busy``), pin the stopped cluster, and refuse a
   synchronous standby, a routed or foreign configuration, and any custody of Gate B. Nothing is started
   or written before this.
2. Start ``postgres`` as a child (``Server``) on a private socket that admits only the bootstrap
   superuser. The child inherits the locks, so they are held while any process of that server lives, and
   the kernel tells it to shut down when this process ends, however it ends.
3. Decide an earlier attempt's mark, check the plan, look at the fallback with the owner's recovery key,
   and let the owner confirm. Then write the mark, make every step, compare, commit and remove the mark
   (``upgrade_in_place.py``, ``upgrade_fallback.py``, ``upgrade_mark.py``).
4. Stop the child, verify the stop, remove the private directory, and report.

Every refusal is ``schema_unsupported`` with a ``reason``; one after step 1 also names its ``stage`` and
``maintenance``, ``stopped`` or ``unverified``. Only the mark keeps an instance closed: an attempt that
ended without one leaves nothing that a start would mind. The private directory's name is made from the
instance's endpoint, so the next attempt removes what a crash left there and nobody else's.

This process signals its own child and nothing else: no other server is ever stopped. An instance
that is enrolled for Gate B is refused before all this (``gate_b``).
"""
from __future__ import annotations

import ctypes
import getpass
import hashlib
import os
import re
import secrets
import shutil
import signal
import socket
import stat
import struct
import subprocess
import time
from contextlib import ExitStack, contextmanager, suppress
from dataclasses import replace

import psycopg

from . import config, daemon, gateb_entry, gateb_first_write, gateb_lock, gateb_protocol, restore, upgrade_custody
from . import upgrade_in_place
from .db import migrate
from .errors import UpmsError
from .gateb_adapter import Reconciliation, Target, Transaction
from .gateb_b3_workload import MAINTENANCE_SETTINGS, SOURCE_SETTINGS, check_source_settings, postgres_conninfo
from .gateb_protocol import Action, Outcome
from .ids import new_id

START_SECONDS = 60
STOP_SECONDS = 60
UNIX_PATH_MAX = 107                 # sun_path holds 108 bytes, the terminating NUL included
PRIVATE = "upgrade-"                # a private directory's name starts so, directly under the runtime directory
_PR_SET_PDEATHSIG = 1
_SYNC = "synchronous_standby_names"
_MAINTENANCE_SETTINGS = MAINTENANCE_SETTINGS


def _refuse(reason: str) -> UpmsError:
    return UpmsError("unsupported_in_slice", reason=reason)


def _interrupted(stage: str, **fields) -> UpmsError:
    return UpmsError("schema_unsupported", reason="upgrade_interrupted", stage=stage, **fields)


def capture_role_identity(live, pg, identifier):
    """Bind capture to the role containing the held PostgreSQL child."""
    try:
        role = os.fstat(live)
        child = os.fstat(pg)
        if (role.st_dev == child.st_dev
                and os.path.samestat(child, os.stat("pg", dir_fd=live, follow_symlinks=False))
                and os.path.samestat(role, os.stat("..", dir_fd=pg, follow_symlinks=False))):
            return {"device": role.st_dev, "inode": role.st_ino, "system_identifier": identifier}
    except OSError:
        pass
    raise _refuse("cluster_target_unverified")


def require_legacy_programs() -> None:
    """Refuse legacy status, parser and launch packets on the B-0d side."""
    if gateb_entry._uses_successor_locks(gateb_entry._paths().run.parent):
        raise gateb_entry.refusal("protected_transaction_held_by_b0d")


@contextmanager
def child_reaping():
    """Keep child exit statuses from the first admission probe through shutdown."""
    try:
        # On Linux signal.signal replaces the disposition without SA_NOCLDWAIT. The command's
        # main thread owns the maintenance child and serializes every wait and stop signal.
        previous = signal.signal(signal.SIGCHLD, signal.SIG_DFL)
    except (OSError, ValueError):
        raise _refuse("child_reaping_unavailable") from None
    try:
        yield
    finally:
        signal.signal(signal.SIGCHLD, previous)


@contextmanager
def libpq_defaults_cleared():
    """No ``PG*`` variable reaches libpq or the server: an address, service, port or option set there
    could send a session elsewhere (M1, F14)."""
    kept = {name: os.environ.pop(name) for name in list(os.environ) if name.startswith("PG")}
    try:
        yield
    finally:
        os.environ.update(kept)


def config_value(cfg: config.Config, pg_data: str, name: str, *, data_fd: int,
                 config_file: str | None = None) -> str:
    """A parameter's value from the cluster's configuration files, without starting a server (F9).
    Exactly as printed, less the newline ``postgres -C`` adds: nothing is trimmed (M9)."""
    require_legacy_programs()
    command = [os.path.join(cfg.pg_bin, "postgres"), "-D", pg_data, "-C", name]
    if config_file is not None:
        # Reparse the running cluster's same main and auto configuration files.
        command.extend(["-c", f"config_file={config_file}", "-c", f"data_directory={pg_data}"])
    try:
        r = subprocess.run(command,
                           capture_output=True, text=True, timeout=daemon.PG_STATUS_SECONDS, pass_fds=(data_fd,))
    except (OSError, subprocess.TimeoutExpired, UnicodeDecodeError):
        raise _refuse("configuration_unreadable") from None
    if r.returncode != 0:
        raise _refuse("configuration_unreadable")
    return r.stdout.removesuffix("\n")


def last_start_settings(text: str) -> dict[str, str]:
    """Read server settings from PostgreSQL's quoted argument record, never a shell command."""
    # PostgreSQL leaves argument-internal quotes unescaped. Reject ambiguous records and arguments
    # outside the supported service and maintenance launch forms.
    line = re.fullmatch(r'[^"\r\n]+?((?: "[^"\r\n]+")*)\n?', text)
    if line is None or not text.strip():
        raise _refuse("configuration_unreadable")
    args = iter(re.findall(r'"([^"\r\n]+)"', line[1]))
    settings = {}
    for arg in args:
        if arg in ("-D", "-k", "-p"):
            if next(args, None) is None:
                raise _refuse("configuration_unreadable")
            continue
        if arg == "-c":
            setting = next(args, "")
        elif arg.startswith(("-c", "--")):
            setting = arg[2:]
        else:
            raise _refuse("configuration_unreadable")
        name, separator, value = setting.partition("=")
        name = name.lower().replace("-", "_")
        if not separator or not re.fullmatch(r"[a-z_][a-z_0-9.]*", name) or (_SYNC in name and name != _SYNC):
            raise _refuse("configuration_unreadable")
        settings[name] = value
    return settings


class Server:
    """The maintenance server: this process's child, on the cluster directory resolved and held open at
    admission (M1, M3)."""

    def __init__(self, cfg: config.Config, lease: int) -> None:
        self.cfg, self.lease = cfg, lease
        self.user = getpass.getuser()
        self.pg_data = os.path.realpath(cfg.pg_data)
        self.child: subprocess.Popen | None = None
        self._launch_attempted = False
        self.ready = False
        self.directory = self.port = None
        self._stopped: bool | None = None
        self._data: int | None = None
        self.system_identifier: str | None = None

    def close(self) -> None:
        if self._data is not None:
            os.close(self._data)
            self._data = None

    def _pid_file(self) -> list[str] | None:
        """``postmaster.pid`` in the directory held open (F7); None without the file."""
        try:
            fd = os.open("postmaster.pid", os.O_RDONLY | os.O_NOFOLLOW, dir_fd=self._data)
        except FileNotFoundError:
            return None
        with os.fdopen(fd, encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()

    @property
    def target(self) -> str:
        return f"/proc/self/fd/{self._data}"

    def require_target(self, path: str) -> None:
        try:
            same = os.path.samestat(os.fstat(self._data), os.stat(path))
        except OSError:
            same = False
        if not same:
            raise _refuse("cluster_target_unverified")

    def _cluster_status(self) -> str:
        require_legacy_programs()
        return daemon.pg_status(self.cfg, pg_data=self.target, pass_fds=(self._data,))

    def _control_field(self, field: str) -> str:
        require_legacy_programs()
        try:
            result = subprocess.run([os.path.join(self.cfg.pg_bin, "pg_controldata"), self.target],
                                    capture_output=True, text=True, timeout=daemon.PG_STATUS_SECONDS,
                                    pass_fds=(self._data,), env={**os.environ, "LC_ALL": "C"}, check=True)
        except (OSError, subprocess.SubprocessError, UnicodeError):
            raise _refuse("cluster_target_unverified") from None
        values = [line.partition(":")[2].strip() for line in result.stdout.splitlines()
                  if line.partition(":")[0] == field and ":" in line]
        if len(values) != 1:
            raise _refuse("cluster_target_unverified")
        return values[0]

    def require_clean_image_source(self) -> None:
        """Image capture starts and finishes on a verified clean primary."""
        self.require_target(self.cfg.pg_data)
        if (self._cluster_status() != "stopped"
                or self._control_field("Database cluster state") != "shut down"
                or self._control_field("Database system identifier") != self.system_identifier
                or any(os.path.lexists(os.path.join(self.target, name))
                       for name in ("standby.signal", "recovery.signal", "backup_label", "tablespace_map"))):
            raise _refuse("maintenance_profile")

    def pin_stopped_cluster(self) -> None:
        """Bind one cluster and establish its stopped status under the runtime lease."""
        try:
            self._data = os.open(self.pg_data, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        except OSError:
            raise _refuse("cluster_target_unverified") from None
        self.require_target(self.cfg.pg_data)
        self.require_target(config_value(self.cfg, self.target, "data_directory", data_fd=self._data))
        if self._cluster_status() == "running":
            raise _refuse("instance_busy")
        self.system_identifier = self._control_field("Database system identifier")
        if re.fullmatch(r"[0-9]+", self.system_identifier) is None:
            raise _refuse("cluster_target_unverified")

    def cluster_identity(self, *, registration=None) -> dict:
        if registration is not None:
            self.require_target(self.cfg.pg_data)
            current = gateb_first_write.system_identifier(self._data)
            proof = registration.require_current(self._data, "live", endpoint=self.cfg.socket,
                                                 system_identifier=current, pg_data=True)
            if current != self.system_identifier:
                raise _refuse("cluster_target_unverified")
            return {"device": os.fstat(self._data).st_dev, "inode": proof.live.inode, "system_identifier": current}
        directory = os.fstat(self._data)
        return {"device": directory.st_dev, "inode": directory.st_ino, "system_identifier": self.system_identifier}

    def capture_cluster_identity(self) -> dict:
        try:
            live = os.open(self.cfg.data_dir, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        except OSError:
            raise _refuse("cluster_target_unverified") from None
        try:
            return capture_role_identity(live, self._data, self.system_identifier)
        finally:
            os.close(live)

    def admit(self) -> None:
        """M2, with the runtime lock held: decide, or refuse and change nothing."""
        self.pin_stopped_cluster()
        if config_value(self.cfg, self.target, _SYNC, data_fd=self._data) != "":
            raise _refuse("synchronous_replica")
        try:
            fd = os.open("postmaster.opts", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self._data)
            with os.fdopen(fd, encoding="utf-8") as options:
                if not stat.S_ISREG(os.fstat(options.fileno()).st_mode):
                    raise _refuse("configuration_unreadable")
                recorded = options.read(16385)
                if len(recorded) > 16384:
                    raise _refuse("configuration_unreadable")
                settings = last_start_settings(recorded)
        except FileNotFoundError:
            settings = {}
        except (OSError, UnicodeDecodeError):
            raise _refuse("configuration_unreadable") from None
        if settings.get(_SYNC, ""):
            raise _refuse("synchronous_replica")
        self.require_maintenance_profile(settings)
        self.port = config_value(self.cfg, self.target, "port", data_fd=self._data)
        runtime = os.path.dirname(self.cfg.socket)
        self.directory = os.path.join(runtime, PRIVATE + hashlib.sha256(os.fsencode(self.cfg.socket)).hexdigest()[:8])
        if len(os.fsencode(os.path.join(self.directory, f".s.PGSQL.{self.port}"))) > UNIX_PATH_MAX:
            raise _refuse("socket_path")

    def require_maintenance_profile(self, last_settings: dict[str, str]) -> None:
        for setting, allowed in _MAINTENANCE_SETTINGS.items():
            effective = config_value(self.cfg, self.target, setting, data_fd=self._data)
            if effective != allowed or last_settings.get(setting, allowed) != allowed:
                raise _refuse("maintenance_profile")
        for marker in ("standby.signal", "recovery.signal"):
            if os.path.lexists(os.path.join(self.target, marker)):
                raise _refuse("maintenance_profile")
        try:
            wal = os.stat("pg_wal", dir_fd=self._data, follow_symlinks=False)
            tablespaces = os.stat("pg_tblspc", dir_fd=self._data, follow_symlinks=False)
            routed_storage = not stat.S_ISDIR(wal.st_mode) or not stat.S_ISDIR(tablespaces.st_mode)
            routed_storage = routed_storage or bool(os.listdir(os.path.join(self.target, "pg_tblspc")))
        except OSError:
            raise _refuse("configuration_unreadable") from None
        if routed_storage:
            raise _refuse("maintenance_profile")
        wal_level = config_value(self.cfg, self.target, "wal_level", data_fd=self._data)
        if "logical" in (wal_level, last_settings.get("wal_level")):
            raise _refuse("maintenance_profile")

    def _listen(self) -> tuple[dict[str, str], str]:
        """Where the private server listens, and its one ``pg_hba.conf`` line."""
        return ({"listen_addresses": "", "unix_socket_directories": self.directory, "port": self.port},
                f'local all "{self.user}" peer')

    def _open(self, options: str) -> psycopg.Connection:
        return psycopg.connect(host=self.directory, hostaddr="", port=self.port, dbname=self.cfg.database,
                               user=self.user, connect_timeout=10, autocommit=True, options=options)

    def _peer(self, conn: psycopg.Connection) -> int:
        """The process at the other end of the session's socket."""
        with socket.socket(fileno=os.dup(conn.pgconn.socket)) as peer:
            return struct.unpack("3i", peer.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))[0]

    def launch(self, *, source_capture=False) -> None:
        """Start ``postgres`` in the private directory: the child is the postmaster itself (F10)."""
        require_legacy_programs()
        if '"' in self.user or "\n" in self.user:
            raise UpmsError("forbidden", reason="superuser_name")
        os.mkdir(self.directory, 0o700)
        hba = os.path.join(self.directory, "pg_hba.conf")
        listen, rule = self._listen()
        with os.fdopen(os.open(hba, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "w") as f:
            f.write(f"# upms upgrade: the bootstrap superuser only (D4 5.4)\n{rule}\n")
        # On the command line, so no file, ALTER SYSTEM or reload changes them while it runs (F13).
        fixed = {"data_directory": self.target, **listen, "hba_file": hba, "wal_level": "replica",
                 "synchronous_commit": "local", "fsync": "on", _SYNC: "",
                 "max_logical_replication_workers": "0", **daemon.PG_LOG_SETTINGS, **_MAINTENANCE_SETTINGS}
        if source_capture:
            fixed.update(SOURCE_SETTINGS)
        argv = [os.path.join(self.cfg.pg_bin, "postgres"), "-D", self.target]
        for name, value in fixed.items():
            argv += ["-c", f"{name}={value}"]
        # The death signal follows the thread that forks: an upgrade runs in its process's main thread.
        libc, parent = ctypes.CDLL(None), os.getpid()

        def tie():
            # In the child before exec: a fast shutdown when the upgrade ends (F11). A parent that
            # ended before this took effect is noticed here.
            signal.signal(signal.SIGINT, signal.SIG_DFL)
            signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGINT})
            if libc.prctl(_PR_SET_PDEATHSIG, signal.SIGINT, 0, 0, 0) != 0 or os.getppid() != parent:
                os._exit(1)
        with open(os.path.join(self.cfg.data_dir, "pg.log"), "ab") as log:
            self._launch_attempted = True
            self.child = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                                          pass_fds=(self.lease, self._data), start_new_session=True, preexec_fn=tie)

    def _child_status(self) -> int | None:
        """Read the real wait status. ECHILD means ownership was lost, never a successful exit."""
        child = self.child
        if child.returncode is None:
            pid, status = os.waitpid(child.pid, os.WNOHANG)
            if pid:
                # Popen still owns the process object. Record the status consumed by this waiter.
                child.returncode = os.waitstatus_to_exitcode(status)
        return child.returncode

    def await_ready(self) -> None:
        deadline = time.monotonic() + START_SECONDS
        while True:
            if self._child_status() is not None or time.monotonic() > deadline:
                raise _interrupted("start")
            lines = self._pid_file() or []
            if len(lines) > 7 and lines[0] == str(self.child.pid) and lines[7].strip() == "ready":
                self.ready = True
                return
            time.sleep(0.05)

    def capture_conninfo(self):
        return postgres_conninfo(host=self.directory, port=self.port, account=self.user,
                                 database=self.cfg.database, source=True)

    def connect(self, *, read_only: bool = False, source_capture=False) -> psycopg.Connection:
        """A superuser session on the child, or none: the peer that listens must be the child (F14)."""
        options = "-c synchronous_commit=local -c session_preload_libraries= -c local_preload_libraries="
        if read_only:
            options += " -c default_transaction_read_only=on"
        if source_capture:
            conn = psycopg.connect(self.capture_conninfo(), connect_timeout=10, autocommit=True)
        else:
            conn = self._open(options)
        try:
            if self._peer(conn) != self.child.pid:
                raise _interrupted("connect")
            if source_capture:
                check_source_settings(conn)
            identifier, = conn.execute("SELECT system_identifier FROM pg_catalog.pg_control_system()").fetchone()
            if str(identifier % (1 << 64)) != self.system_identifier:
                raise _refuse("cluster_target_unverified")
            settings = conn.execute(
                "SELECT current_setting('fsync'), current_setting('synchronous_commit'),"
                " current_setting('synchronous_standby_names'), current_setting('session_preload_libraries'),"
                " current_setting('local_preload_libraries'), current_setting('max_logical_replication_workers')"
            ).fetchone()
            if settings != ("on", "local", "", "", "", "0"):
                raise _interrupted("connect")
        except BaseException:
            conn.close()
            raise
        return conn

    def stop(self) -> bool:
        """Stop the child and verify it (M3), once. True only for a verified stop: the child collected,
        with status 0 if it had become ready; no ``postmaster.pid``; and ``pg_ctl status`` 3."""
        if self._stopped is None:
            self._stopped = self._stop()
        return self._stopped

    def _stop(self) -> bool:
        if self.child is None:
            return not self._launch_attempted
        try:
            status = self._child_status()
            if status is None:
                # Only this thread waits for the child. Even if the child exits here, normal
                # reaping keeps its PID reserved until the wait below collects it.
                os.kill(self.child.pid, signal.SIGINT)
                deadline = time.monotonic() + STOP_SECONDS
                while (status := self._child_status()) is None:
                    if time.monotonic() >= deadline:
                        return False
                    time.sleep(0.05)
            if self.ready and status != 0:
                return False
            return self._pid_file() is None and self._cluster_status() == "stopped"
        except (OSError, UpmsError):
            return False


def remove_attempt_files(cfg: config.Config, directory: str) -> None:
    """Remove the named attempt's private directory under the runtime lease."""
    runtime = os.path.dirname(cfg.socket)
    path = os.path.join(runtime, directory)
    try:
        shutil.rmtree(path)
    except FileNotFoundError:
        if os.path.lexists(path):
            raise
    daemon._sync_directory(runtime)


def checked_intent(cfg: config.Config, cluster: dict, *, registration=None, source=None):
    if registration is not None:
        if source is None or source.cfg != cfg:
            raise _refuse("cluster_target_unverified")
        # The enrolled upgrade entry reconciles in-process through gateb_entry.
        with gateb_entry.admit(cfg, Transaction.LAUNCH):
            source.require_target(cfg.pg_data)
            current = gateb_first_write.system_identifier(source._data)
            return registration.reconcile(source._data, endpoint=cfg.socket, system_identifier=current, pg_data=True)
    previous = daemon.read_launch_record(cfg)
    if previous is not None and (
        type(previous.get("version")) is not int or previous.get("version") != 1 or previous.get("cluster") != cluster
        or previous.get("phase") not in ("prepared", "migration_started")
        or not isinstance(previous.get("directory"), str)
        or not re.fullmatch(re.escape(PRIVATE) + r"[0-9a-f]{8}", previous["directory"])
    ):
        raise _refuse("maintenance_journal_invalid")
    try:
        daemon._sync_directory(cfg.data_dir)
    except OSError:
        raise _refuse("maintenance_journal_unverified") from None
    return previous


def require_no_subscription(conn: psycopg.Connection) -> None:
    enabled, = conn.execute("SELECT EXISTS (SELECT FROM pg_catalog.pg_subscription WHERE subenabled)").fetchone()
    if enabled:
        raise _refuse("maintenance_profile")


def take_upgrade_lease(cfg: config.Config, stack: ExitStack) -> int:
    try:
        stack.enter_context(daemon.runtime_lock(cfg, suffix=".cutover"))
        lease = stack.enter_context(daemon.runtime_lock(cfg))
    except UpmsError as error:
        if error.fields.get("reason") != "instance_running":
            raise
        raise _refuse("instance_busy") from None
    restore.require_no_source_stage(cfg.data_dir)
    upgrade_custody.require_absent(cfg)
    return lease


def _gate_b_endpoints(entry, stack):
    try:
        entry.endpoint_locks = daemon.endpoint_acquisitions(entry.cfg, stack)
    except UpmsError as error:
        if error.fields.get("reason") != "instance_running":
            raise
        raise _refuse("instance_busy") from None


def _gate_b_upgrade(cfg, stack, *, require_pg=True, acquire_endpoints=True):
    entry, _ = stack.enter_context(gateb_entry.endpoint_route(cfg))
    if entry is not None:
        try:
            entry.require_configured_locator(require_pg=require_pg)
            if require_pg:
                entry.require_external_endpoints()
                entry._bind(full_identity=True)
            if acquire_endpoints:
                _gate_b_endpoints(entry, stack)
        except (OSError, ValueError, RuntimeError):
            raise gateb_entry.refusal("target_allocation_unproved") from None
    return entry


def enroll(cfg, *, hook=None):
    with ExitStack() as stack:
        entry = _gate_b_upgrade(cfg, stack)
        if entry is None:
            raise gateb_entry.refusal("no_owner_authorization")
        entry.action(Action.ENROLL, point=hook or (lambda _: None))


def _upgrade_observer(entry):
    entry._bind(full_identity=True)
    target = Target(entry.owner.instance, entry._directory("live"))

    def observe(current, acquisition, *, preparing=False):
        measured = entry._observed(current, acquisition)
        stopped = gateb_first_write.observe(current, acquisition, measured, entry.cfg.socket,
                                            entry.endpoint_locks, entry.adapter.projections)
        return entry._prepare_attestation(stopped, acquisition, preparing=preparing)

    return replace(target, live=observe(target, entry.lock).directories[0]), observe


def prepare_gate_b(cfg, *, hook=None):
    """Gate B's PREPARE, and what follows it, on an enrolled target. No command reaches it (§5.4 point 1)."""
    with ExitStack() as stack:
        entry = _gate_b_upgrade(cfg, stack)
        if entry is None:
            raise gateb_entry.refusal("no_owner_authorization")
        _run_gate_b_upgrade(entry, hook or (lambda _: None))


def reconcile_gate_b(cfg, *, hook=None):
    hit = hook or (lambda _: None)
    with ExitStack() as stack:
        entry = _gate_b_upgrade(cfg, stack, require_pg=False, acquire_endpoints=False)
        if entry is None:
            raise gateb_entry.refusal("no_owner_authorization")

        def take_endpoints():
            _gate_b_endpoints(entry, stack)

        try:
            result = entry.reconcile_policy(point=hit, before_observe=take_endpoints)
            if result is None:
                if gateb_entry.host.observe_readiness(entry.lock).status == "absent":
                    result = entry.reconcile(project=True, point=hit, acquire_endpoints=take_endpoints)
                else:
                    entry.require_external_endpoints()
                    take_endpoints()
                    target, observe = _upgrade_observer(entry)
                    result = entry.adapter.reconcile_one(target, entry.lock, observe)
                    if result.plan is not None and result.plan.step.operation in (
                        *gateb_entry._PROJECTIONS, gateb_protocol.Operation.PROJECT_OWNER_DISPOSITION,
                    ):
                        result = entry.adapter.execute(result.plan, observe, entry.lock, point=hit)
        except gateb_protocol.Refused as error:
            raise gateb_entry.refusal(str(error)) from None
        except (OSError, ValueError, RuntimeError):
            raise gateb_entry.refusal("target_allocation_unproved") from None
        if isinstance(result, Reconciliation):
            if result.outcome != Outcome.PROCEED:
                raise gateb_entry.refusal(result.reason)
            return "settled"
        return "projected"


def _require_no_capture_retry(previous):
    if isinstance(previous, Reconciliation):
        reason = previous.reason if previous.outcome != Outcome.PROCEED else "protected_transaction_held_by_b0d"
        raise gateb_entry.refusal(reason)


def run_e24_fixture(*, launch_inputs, accept_private, capture):
    """Enter the proposed E24 producer before invoking qualified key intake.

    The installed READER has a separate admission gate. This entry supplies
    fixture evidence and cannot lift it.
    """
    from .gateb_b3_helper import start_public_helper
    from .gateb_b3_glue import begin_private_intake
    from .process import disable_dumps

    with ExitStack() as stack:
        launcher = start_public_helper(**launch_inputs, stack=stack)
        disable_dumps()
        begin_private_intake()
        private = accept_private()
        return capture(launcher, private)


def _run_gate_b_upgrade(entry, hit, *, abandon=False):
    action = Action.RESCIND if abandon else Action.PREPARE
    try:
        target, observe = _upgrade_observer(entry)
        adapter = entry.adapter
        if not abandon:
            current = adapter.reconcile_one(target, entry.lock, observe)
            if current.outcome != Outcome.PROCEED:
                _require_no_capture_retry(current)
        inspected = adapter.ordinary(target, entry.lock, observe).observation
        if inspected is None:
            raise gateb_entry.refusal("target_allocation_unproved")
        history = gateb_protocol._history(inspected.ledger)
        if abandon and history.fact("prepared_settled") is not None:
            action = Action.ABANDON
        elif not abandon and history.head is not None and history.head.kind == gateb_protocol.Phase.PREPARED:
            action = Action.INVENTORY if history.fact("inventory") is None else Action.READER
        if action is Action.READER:
            from .upgrade_capture import installed_reader

            installed_reader(entry, inspected)
        if action is Action.PREPARE:
            identifier = target.live.system_identifier
            if not identifier:
                raise gateb_entry.refusal("stopped_source_unproved")
            nonces = tuple((role, secrets.token_bytes(32).hex()) for role in gateb_protocol.ROLES)

            def observe_stopped_source(current, acquisition):
                measured = observe(current, acquisition, preparing=True)
                if measured.directories[0].system_identifier != current.live.system_identifier:
                    raise gateb_protocol.Refused("stopped_source_unproved")
                attest = measured.attest

                def with_nonces(state, lock):
                    return replace(attest(state, lock), nonces=nonces)

                return replace(measured, attest=with_nonces)

            plan = adapter.plan(action, target, entry.lock, observe_stopped_source)
            adapter.execute(plan, observe_stopped_source, entry.lock, point=hit)
            return
        plan = adapter.plan(action, target, entry.lock, observe)
        adapter.execute(plan, observe, entry.lock, point=hit)
    except gateb_protocol.Refused as error:
        if action == Action.PREPARE and str(error) == "current_proof_required":
            raise gateb_entry.refusal("stopped_source_unproved") from None
        raise gateb_entry.refusal(str(error)) from None
    except (OSError, gateb_entry.host.HostUnknown, gateb_lock.LockUnavailable):
        raise gateb_entry.refusal("target_allocation_unproved") from None


def _prepare_image_attempt(cfg: config.Config, server: Server, *, profile_digest: str, hit) -> dict:
    """Sync the prepared pair before any private image reader can launch.

    The coordinator owns both runtime leases and the stopped pinned server.
    This transition grants no authority for capture or migration writes.
    """
    upgrade_custody.require_absent(cfg)
    daemon.require_no_launch_record(cfg)
    server.require_target(cfg.pg_data)
    cluster = server.capture_cluster_identity()
    parent = upgrade_custody.parent_identity(cfg)
    if parent["device"] != cluster["device"]:
        raise _refuse("maintenance_profile")
    attempt = new_id()
    record = {"version": 3, "tenant": cfg.tenant, "enrollment": new_id(), "attempt": attempt, "cluster": cluster,
              "custody_parent": parent, "directory": os.path.basename(server.directory),
              "phase": "prepared", "profile": profile_digest, "image": f"upgrade-{attempt}.upmsimg"}
    if re.fullmatch(r"[0-9a-f]{64}", profile_digest) is None:
        raise _refuse("maintenance_profile")
    # Older daemon/upgrade binaries can fence on the local projection alone.
    daemon.write_launch_record(cfg, record)
    hit("image.after_prepared_projection")
    upgrade_custody.write_prepared(cfg, record)
    hit("image.after_prepared_authority")
    _require_image_prepared(cfg, record)
    return record


def _require_image_prepared(cfg: config.Config, record: dict) -> None:
    if type(record.get("version")) is not int or record["version"] != 3:
        raise _refuse("maintenance_journal_invalid")
    upgrade_custody.require_prepared(cfg, record)
    if daemon.read_launch_record(cfg) != record or os.path.lexists(
            os.path.join(cfg.data_dir, daemon.LAUNCH_RECORD + ".tmp")):
        raise _refuse("maintenance_journal_unverified")
    daemon._sync_directory(cfg.data_dir)


def abandon_prepared(cfg: config.Config) -> None:
    """Retire a legacy preparation after establishing exclusion.

    Image attempts are fenced by take_upgrade_lease and checked_intent.
    Their separate, copy-aware retirement transition is still held.
    """
    with ExitStack() as stack:
        entry = _gate_b_upgrade(cfg, stack)
        if entry is not None:
            _run_gate_b_upgrade(entry, lambda _: None, abandon=True)
            return
        stack.enter_context(child_reaping())
        lease = take_upgrade_lease(cfg, stack)
        stack.enter_context(libpq_defaults_cleared())
        server = Server(cfg, lease)
        stack.callback(server.close)
        server.pin_stopped_cluster()
        intent = checked_intent(cfg, server.cluster_identity())
        _require_no_capture_retry(intent)
        if intent is None:
            raise _refuse("no_prepared_attempt")
        if intent["phase"] != "prepared":
            raise _refuse("migration_already_started")
        server.require_target(cfg.pg_data)
        path = os.path.join(cfg.data_dir, daemon.LAUNCH_RECORD)
        try:
            remove_attempt_files(cfg, intent["directory"])
            try:
                os.unlink(path + ".tmp")
            except FileNotFoundError:
                pass
            os.unlink(path)
        except OSError:
            raise _interrupted("abandon", maintenance="stopped") from None
        try:
            daemon._sync_directory(cfg.data_dir)
        except OSError:
            raise UpmsError("schema_unsupported", reason="retirement_uncertain",
                            stage="abandon", maintenance="stopped") from None


# Codes that say no more than their reason does.
_GENERAL = frozenset({"schema_unsupported", "unsupported_in_slice", "restore_incomplete", "forbidden"})


def _as_refusal(error: UpmsError) -> UpmsError:
    """§5.4 point 1: every refusal of an upgrade is ``schema_unsupported`` with a reason."""
    if error.code in _GENERAL and "reason" in error.fields or error.fields.get("reason") == "key_deadline":
        return UpmsError("schema_unsupported", **error.fields)
    fields = {("detail" if name == "reason" else name): value for name, value in error.fields.items()}
    return UpmsError("schema_unsupported", **{**fields, "reason": error.code})


def _retire_record(cfg: config.Config, record: dict) -> None:
    """Remove what a read-only attempt of an earlier build left, its launch record last."""
    remove_attempt_files(cfg, record["directory"])
    os.unlink(os.path.join(cfg.data_dir, daemon.LAUNCH_RECORD))
    daemon._sync_directory(cfg.data_dir)


def _in_place(cfg, server, *, look, confirm, give_up, hit) -> tuple[str, migrate.Report]:
    """§5.4 points 2 to 5 on the private server: what this run did, and its report."""
    nothing = migrate.Report(version=migrate.CODE_VERSION)
    with server.connect(read_only=True) as conn:
        settled = upgrade_in_place.settle_mark(conn, cfg, server.system_identifier, give_up=give_up, hook=hit)
        if settled == "given_up":
            return settled, migrate.Report(version=migrate.current_version(conn))
        registry = upgrade_in_place.plan(conn, cfg)
        require_no_subscription(conn)
        if registry is None:
            return settled or "current", nothing
        if look is None:
            raise _refuse("recovery_key_required")
        request = {"dsn": conn.info.dsn, "system_identifier": server.system_identifier}
        selected = look({**request, "again": False})
        offer = upgrade_in_place.offer(conn, cfg, {"archive": selected})
        hit("upgrade.before_confirmation")
        if not confirm(offer):
            raise _refuse("not_confirmed")
    server.require_target(cfg.pg_data)
    with server.connect() as conn:
        look({**request, "again": True, "selected": selected})
        return "upgraded", upgrade_in_place.apply(conn, cfg, registry, server.system_identifier, hit)


def upgrade(cfg: config.Config, *, look=None, confirm=lambda offer: False, give_up=False, hook=None) -> migrate.Report:
    """Upgrade, finish or give up; see the module text.

    ``look`` selects and checks the fallback (``upgrade_fallback.spawn`` with the owner's kit), and
    checks it again at its target after confirmation. A pending plan requires this check.
    ``confirm`` is shown the archive and returns True to go on."""
    hit = hook or (lambda name: None)
    with ExitStack() as stack:
        enrolled, _ = stack.enter_context(gateb_entry.endpoint_route(cfg))
        if enrolled is not None:
            raise upgrade_in_place.refuse("gate_b")     # §5.4 point 1; its own route is ``prepare_gate_b``
        stage = done = None
        server = None
        try:
            stack.enter_context(child_reaping())
            lease = take_upgrade_lease(cfg, stack)
            stack.enter_context(libpq_defaults_cleared())
            server = Server(cfg, lease)
            stack.callback(server.close)
            server.admit()
            previous = checked_intent(cfg, server.cluster_identity())
            _require_no_capture_retry(previous)
            if previous is not None and previous["phase"] == "migration_started":
                raise UpmsError("schema_unsupported", reason="recovery_profile_unavailable")
            stage = "recover"
            if previous is not None:
                _retire_record(cfg, previous)
            with suppress(FileNotFoundError):
                os.unlink(os.path.join(cfg.data_dir, daemon.LAUNCH_RECORD + ".tmp"))
            remove_attempt_files(cfg, os.path.basename(server.directory))
            stage = "start"
            hit("upgrade.before_launch")
            server.launch()
            hit("upgrade.after_launch")
            server.await_ready()
            hit("upgrade.after_maintenance_start")
            stage = "migrate"
            server.require_target(cfg.pg_data)
            done, report = _in_place(cfg, server, look=look, confirm=confirm, give_up=give_up, hit=hit)
            hit("upgrade.after_validation")
            stage = "stop"
            if not server.stop():
                raise _interrupted(stage)
            hit("upgrade.after_stop")
            stage = "cleanup"
            server.require_target(cfg.pg_data)
            remove_attempt_files(cfg, os.path.basename(server.directory))
        except BaseException as error:
            stopped = server is None or server.stop()
            if stopped and stage not in (None, "recover", "cleanup"):
                try:
                    server.require_target(cfg.pg_data)
                    remove_attempt_files(cfg, os.path.basename(server.directory))
                except (OSError, UpmsError):
                    pass                                # the next attempt removes it; report the original failure
            if isinstance(error, (OSError, subprocess.SubprocessError, psycopg.Error)):
                # Typed and content-free: the failure's class only.
                error = _interrupted(stage or "admission", cause=type(error).__name__)
            if isinstance(error, UpmsError):
                error = _as_refusal(error)
                if stage is not None:
                    error.fields.update(stage=stage, maintenance="stopped" if stopped else "unverified")
                if done is not None:
                    error.fields["done"] = done         # the store is settled; only the end of this run failed
                raise error from None
            raise
    report.state = done
    return report
