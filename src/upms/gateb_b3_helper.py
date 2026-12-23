"""One key-free E24 launch process and its private control channel."""

from array import array
from contextlib import ExitStack, closing, contextmanager
import ctypes
import errno
import os
import re
import resource
import select
import signal
import socket
import stat
import struct
import sys
import threading
import time

import psycopg
from psycopg.generators import execute as receive_results
from psycopg.pq import ExecStatus

from .gateb_b0d_cutover import Cutover
from .gateb_b0d_launch import SOURCE_SOCKETS, SOURCE_TMP, Pin, ScratchMismatch, check_scratch_pin, empty_parent
from .gateb_b0d_lock import Held, acquire, allocation, endpoint_key
from .gateb_b3_capacity import (ANCHOR_SLICE, CHECKPOINT_SECONDS, MIB, ORDINARY_DUMP_CEILING,
                                cancel_query, stopped_control)
from .gateb_first_write import stopped_system_identifier
from .gateb_b3_glue import DraftSupervisor, _fixture, key_absent
from .gateb_b3_workload import (ANCHOR_DATA, ANCHOR_SCOPE, ARCHIVE_SELECTION, SELECTION_SCOPE, VERIFIER_SCOPE,
                                BOUNDARY_MISMATCH, PREFLIGHT_UNPROVED, WRITER_QUOTA, WRITE_FAULT,
                                check_capacity_settings, check_source_settings,
                                verifier_inventory_empty)

_LAUNCHES = {
    "source": ("source", "postgres"),
    "verify": ("verify", "postgres"),
    "anchor": ("anchor", "postgres"),
    "source-catalog": ("source", "pg_dump"),
    "source-data": ("source", "pg_dump"),
    "verify-catalog": ("verify", "pg_dump"),
    "anchor-catalog": ("anchor", "pg_dump"),
    "verify-restore": ("verify", "pg_restore"),
    "anchor-tenant": ("anchor", "pg_restore"),
    "anchor-canonical": ("anchor", "pg_restore"),
    "selection-event": ("anchor", "pg_restore"),
    "selection-tombstone": ("anchor", "pg_restore"),
    "source-clean-before": ("source", "pg_controldata"),
    "source-clean-after": ("source", "pg_controldata"),
    "anchor-clean-before": ("anchor", "pg_controldata"),
    "anchor-clean-after": ("anchor", "pg_controldata"),
    "verify-clean-before": ("verify", "pg_controldata"),
    "verify-clean-after": ("verify", "pg_controldata"),
    "source-config": ("source", "postgres"),
    "anchor-config": ("anchor", "postgres"),
    "verify-config-before": ("verify", "postgres"),
    "verify-config-after": ("verify", "postgres"),
    "anchor-init": ("anchor", "initdb"),
    "verify-init": ("verify", "initdb"),
}
_POSTMASTERS = frozenset({"source", "verify", "anchor"})
_DUMPS = frozenset(name for name, (_, program) in _LAUNCHES.items() if program == "pg_dump")
_SELECTION = frozenset({"selection-event", "selection-tombstone"})
_REQUIRES_POSTMASTER = _DUMPS | {"verify-restore", "anchor-tenant", "anchor-canonical"}
_SNAPSHOT = re.compile(r"[0-9A-F]{8}-[0-9A-F]{8}-[1-9][0-9]{0,9}", re.ASCII)
_PIDS = struct.Struct("3i")
_FDS = array("i").itemsize
_CONTROL_TIMEOUT = 5
_START_TIMEOUT = 30
_BIRTH_TIMEOUT = 120
VERIFIER_RESTORE_HELD = "b3_verifier_restore_operation_deadlines_unproved"
_STAGE_SECONDS = 30
_STAGE_TEMPLATE_BYTES = 32 * MIB
_FAULT_CLASSES = {
    PREFLIGHT_UNPROVED: "preflight_unproved",
    BOUNDARY_MISMATCH: "verified_mismatch",
    WRITER_QUOTA: "qualification_failure",
    WRITE_FAULT: "write_fault",
}
_FAULT_SCOPES = {scope[-1]: scope for scope in
                 (SOURCE_SOCKETS, SOURCE_TMP, ANCHOR_SCOPE, VERIFIER_SCOPE, SELECTION_SCOPE)}
_FAULT_SCOPES[""] = None
_CLUSTER_LINES = {ANCHOR_SCOPE: (106, 107, 108), VERIFIER_SCOPE: (109, 110, 111)}
_SHORT_WRITE = object()


def stream_timeout(operation):
    """Fixture outer stream budgets using an assumed 8 MiB/s transfer floor."""
    if operation in {"anchor-tenant", "anchor-canonical"}:
        dump_bytes = ORDINARY_DUMP_CEILING
        return 120 + dump_bytes // (8 * MIB) + (dump_bytes // ANCHOR_SLICE) * CHECKPOINT_SECONDS
    if operation in _SELECTION:
        return 60 + 384 // 8
    if operation == "source-data":
        return 120 + 320 // 8
    return 120
_REFUSALS = frozenset({
    "b3_helper_operation_held", "b3_helper_request_unproved", "b3_helper_child_unproved",
    "b3_postgres_endpoint_unproved", "b3_postgres_peer_unproved", "b3_postgres_recovery_file_present",
    "b3_postgres_stopped_state_unproved",
    "b3_workload_inventory_unproved", "b3_scratch_in_use", "b3_scratch_capacity_unproved", "b0d_placement_unproved",
    *_FAULT_CLASSES,
    "b0d_postlaunch_identity_unproved", "b0d_postlaunch_hold", "b0d_pin_unproved",
    "b3_initializer_shell_unproved", "b3_initializer_path_unproved",
    "b3_initializer_loader_unproved", "b3_initializer_libc_unproved", VERIFIER_RESTORE_HELD,
})
# The fixture bootstrap forks closures and pins. Its dedicated runner starts
# with public memory and supplies these assignments from public fixture inputs.
_PUBLIC_ENV = frozenset({
    "LC_ALL", "PATH", "PYTHONPATH", "PYTHONDONTWRITEBYTECODE", "TMPDIR", "TZ",
    "UPMS_B3_FIXTURE_EXEC", "UPMS_B3_PATCHELF", "UPMS_B3_RELOCATABLE_PG", "UPMS_FIXTURE_SITE",
})
_started_pid = None


def _request(operation, value):
    """Produce and check the same closed grammar at both ends."""
    if type(operation) is not str or type(value) is not str:
        raise Held("b3_helper_request_unproved")
    if operation in _DUMPS:
        valid = _SNAPSHOT.fullmatch(value)
    elif operation in {"poll", "stop", "cancel"}:
        valid = value in _LAUNCHES
    elif operation == "fault":
        reason, separator, target = value.partition("/")
        scope, _, line = target.partition("/")
        valid = (separator and reason in _FAULT_CLASSES and scope in _FAULT_SCOPES
                 and (scope or reason == PREFLIGHT_UNPROVED)
                 and (not line or (reason, scope, line) == (WRITER_QUOTA, "scope-anchor", "107")))
    else:
        valid = (operation in _LAUNCHES or operation in {"health", "drain", "selection"}) and value == ""
    if not valid:
        raise Held("b3_helper_request_unproved")
    return f"{operation} {value}".encode("ascii")


def _send(channel, data, fds=()):
    rights = [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array("i", fds))] if fds else []
    if channel.sendmsg([data], rights) != len(data):
        raise Held("b3_helper_channel_unproved")


def _receive(channel, peer, descriptors, stack):
    room = socket.CMSG_SPACE(_PIDS.size) + socket.CMSG_SPACE(4 * _FDS)
    data, controls, flags, _ = channel.recvmsg(64, room, socket.MSG_CMSG_CLOEXEC)
    fds = []
    credentials = []
    unknown = False
    for level, kind, value in controls:
        if (level, kind) == (socket.SOL_SOCKET, socket.SCM_RIGHTS):
            received = array("i")
            received.frombytes(value[:len(value) // _FDS * _FDS])
            for fd in received:
                stack.callback(os.close, fd)
                fds.append(fd)
        elif (level, kind) == (socket.SOL_SOCKET, socket.SCM_CREDENTIALS) and len(value) == _PIDS.size:
            credentials.append(_PIDS.unpack(value))
        else:
            unknown = True
    if not data and not controls and not flags & (socket.MSG_TRUNC | socket.MSG_CTRUNC):
        raise EOFError
    descriptors = (descriptors,) if isinstance(descriptors, int) else descriptors
    if (unknown or credentials != [peer] or len(fds) not in descriptors
            or flags & (socket.MSG_TRUNC | socket.MSG_CTRUNC)):
        raise Held("b3_helper_channel_unproved")
    return data, fds


def _alive(pidfd):
    return not _ready((pidfd,), 0)


def _ready(files, timeout):
    # poll accepts descriptors above select's FD_SETSIZE.
    poll = select.poll()
    for item in files:
        poll.register(item, select.POLLIN)
    ready = {fd for fd, _ in poll.poll(None if timeout is None else int(timeout * 1000))}
    return {item for item in files if (item if isinstance(item, int) else item.fileno()) in ready}


def _open_pidfd(pid):
    if hasattr(os, "pidfd_open"):
        return os.pidfd_open(pid)
    # The pinned Linux x86-64 fixture Python lacks the stdlib binding.
    if sys.platform != "linux" or os.uname().machine != "x86_64":
        raise Held("b3_helper_pidfd_unproved")
    fd = ctypes.CDLL(None, use_errno=True).syscall(434, pid, 0)
    if fd < 0:
        raise Held("b3_helper_pidfd_unproved")
    return fd


_FILE = rb'"[^"\r\n]+"'
_POSTGRES_WRITE = re.compile(
    rb'(?:could not (?:'
    rb'write to WAL segment [0-9A-F]{24} at offset [0-9]+, length [0-9]+|'
    rb'close WAL segment [0-9A-F]{24}|write to log file|'
    rb'write to data file for XID [0-9]+|'
    rb'(?:close|fsync|write) bootstrap write-ahead log file|flush dirty data|write to COPY file|'
    rb'write to log file \S+ at offset [0-9]+, length [0-9]+|'
    rb'(?:write (?:to |block [0-9]+ in |archive status |lock |server |temporary statistics )?|'
    rb'create (?:archive status |lock |relation-cache initialization |server |temporary )?|'
    rb'create (?:missing )?directory (?=")|create symbolic link (?=")|'
    rb'(?:re)?open (?:lock |log |server |temporary (?:statistics )?)?|close (?:temporary statistics )?|'
    rb'fsync |fdatasync |extend |recreate |synchronize file system for |truncate )'
    rb'(?:file )?' + _FILE +
    rb'(?: for writing| as std(?:err|out)| but retrying| with FileFallocate\(\)| \(target block [0-9]+\)|'
    rb', wrote [0-9]+ of [0-9]+| to [0-9]+(?: blocks)?| from BufFile ' + _FILE + rb')?|'
    rb'rename (?:temporary statistics )?file ' + _FILE + rb' to ' + _FILE +
    rb')|cannot create temporary (?:sub)?directory ' + _FILE +
    rb'|Could not (?:close file|fsync file|open file|write to file) ' + _FILE +
    rb'(?: at offset [0-9]+)?|Could not rename file ' + _FILE + rb' to ' + _FILE + rb')'
    rb': (Disk quota exceeded|No space left on device)(?:; continuing anyway|\.)?')
_POSTGRES_SHORT_WRITE = re.compile(
    rb'(?:could not (?:extend file|write block [0-9]+ in file|write file) ' + _FILE +
    rb': wrote only [0-9]+ of [0-9]+ bytes(?: at (?:block|offset) [0-9]+)?'
    rb'|Could not write to file ' + _FILE + rb' at offset [0-9]+: wrote too few bytes\.)')


def _postgres_errno(primary):
    # Match the C-locale primary diagnostic, without query text or hints.
    if match := _POSTGRES_WRITE.fullmatch(primary):
        return errno.EDQUOT if match[1] == b"Disk quota exceeded" else errno.ENOSPC
    if _POSTGRES_SHORT_WRITE.fullmatch(primary):
        return _SHORT_WRITE
    return None


def _diagnostic_errno(notices):
    for line in notices.splitlines():
        match = re.match(rb'^(?:[0-9-]+ [0-9:.]+ [A-Z]+ \[[0-9]+\] )?'
                         rb'(?:pg_restore: error: (?:COPY failed for table "[^"]+": |could not execute query: )?)?'
                         rb'(?:ERROR|PANIC|FATAL): +(.+)$', line)
        if match and (code := _postgres_errno(match[1])) is not None:
            return code
    return None


def _fault_reason(error):
    while error is not None:
        if isinstance(error, ScratchMismatch):
            return BOUNDARY_MISMATCH
        if isinstance(error, Held) and (reason := str(error)) in _FAULT_CLASSES:
            return reason
        error = error.__cause__
    return None


def _fault_scope(error, default):
    while error is not None:
        if hasattr(error, "scratch_scope"):
            return error.scratch_scope
        error = error.__cause__
    return default


def _proved_space_fault(endpoint, scope, failure, *, short=False):
    try:
        available = endpoint.require_scope_fit(scope)
    except Held as error:
        observed = getattr(error, "scratch_available", None)
        if short and observed is not None and (observed.blocks == 0 or observed.inodes == 0):
            return WRITER_QUOTA
        failure.scratch_scope = _fault_scope(error, scope)
        return _fault_reason(error)
    if available.blocks == 0 or available.inodes == 0:
        return WRITER_QUOTA if short else PREFLIGHT_UNPROVED
    return WRITE_FAULT


def _record_fault(lifecycle, instance, instance_fd, attempt, reason, scope, line):
    from . import gateb_protocol as model
    from .gateb_adapter import _verify_external_filesystem
    from .gateb_ledger import LedgerStore, require
    from .gateb_owner_records import read_owner_records

    owner = read_owner_records(lifecycle)
    require(owner.instance == instance and owner.manifest.enrollment is not None
            and owner.manifest.enrollment[-1] == "active"
            and re.fullmatch(r"[1-9][0-9]{0,17}", attempt) is not None, "scratch_fault_binding_unproved")
    store = LedgerStore(lifecycle.root / owner.ledger_path.lstrip("/"), lifecycle)
    with store.serialize() as lease:
        _verify_external_filesystem(store, instance_fd)
        chains = store.read()
        head = model._history(chains.ledger).head
        require(head is not None and head.attempt == int(attempt)
                and head.kind in (model.Phase.PREPARED, model.Phase.STARTED), "scratch_fault_binding_unproved")
        lines = ()
        if reason == WRITER_QUOTA:
            lines = (line,) if line else _CLUSTER_LINES.get(scope, ())
        row = model._record("scratch_fault", head.attempt,
                            (_FAULT_CLASSES[reason], *(scope or ()), lines), chains.ledger.tail)
        store.compare_and_append(chains.tails, row, lease)


class _Producer:
    def __init__(self, supervisor, source, verification, anchor, workload, boot, attempt, authorize, backend, view):
        self.supervisor = supervisor
        self.endpoints = {item.purpose: item for item in (source, verification, anchor) if item is not None}
        self.inputs = dict(workload=workload, boot=boot, attempt=attempt, authorize=authorize,
                           key_absent=key_absent, backend=backend, view=view, receipt_seconds=3)
        self.children = {}
        self.used = set()
        self.selection = None
        self.instance = None
        self.fault = None

    def record_fault(self, reason, scope, line=None):
        if self.fault is not None:
            raise Held("b3_helper_operation_held")
        self.fault = reason
        live = self.endpoints["source"].data.live
        live.check()
        _record_fault(self.supervisor.lifecycle, self.instance, live.fd,
                      self.inputs["attempt"], reason, scope, line)

    def provision(self, endpoint, operation):
        with ExitStack() as locks:
            for scope, target in (("launch-barrier", None), ("use", "scratch:verify")):
                locks.enter_context(acquire(self.supervisor.fixture, scope=scope, target=target,
                                            actor="S", mode="shared"))
            self.supervisor.lifecycle.check()
            self.supervisor.require_launch_healthy()
            if self.inputs["authorize"](self.supervisor.lifecycle) is not True or not key_absent():
                raise Held("b3_helper_operation_held")
            if operation in _POSTMASTERS and endpoint.purpose == operation:
                scope = SOURCE_SOCKETS
                demand = dict(payload=4096, directories=1, inodes=2)
            elif endpoint.purpose == "anchor" and operation in {"anchor-init", "selection"}:
                role = (*ANCHOR_SCOPE, ANCHOR_DATA) if operation == "anchor-init" else (
                    *SELECTION_SCOPE, ARCHIVE_SELECTION)
                scope = role[:-1]
                demand = dict(directories=1, inodes=1)
            else:
                raise Held("b3_postgres_endpoint_unproved")
            endpoint.require_scope_fit(scope, **demand)
            try:
                if scope == SOURCE_SOCKETS:
                    endpoint._create_socket()
                    return
                pin = endpoint.create_child(role)
            except FileExistsError:
                raise Held("b3_scratch_in_use") from None
            except OSError as error:
                if error.errno == errno.EDQUOT:
                    raise Held(WRITER_QUOTA) from error
                if error.errno == errno.ENOSPC:
                    # Preserve the residue. A named write fault needs a
                    # second, passing capacity observation after the failure.
                    endpoint.require_scope_fit(scope, **demand)
                    raise Held(WRITE_FAULT) from error
                raise
            if operation == "anchor-init":
                endpoint.verification_data = pin
                endpoint._check_verification_data()
            else:
                self.selection = pin

    def launch(self, operation, snapshot, channel):
        if operation == "verify-restore":
            raise Held(VERIFIER_RESTORE_HELD)
        if self.fault is not None and "-clean-" not in operation:
            raise Held("b3_helper_operation_held")
        if operation in self.used:
            raise Held("b3_helper_request_unproved")
        role, program = _LAUNCHES[operation]
        endpoint = self.endpoints.get(role)
        if endpoint is None:
            raise Held("b3_postgres_endpoint_unproved")
        peer = None
        if operation in _REQUIRES_POSTMASTER:
            if role not in self.children or self.status(role) is not None:
                raise Held("b3_postgres_peer_unproved")
            peer = self.children[role][0]
        if operation in _SELECTION:
            if self.selection is None:
                raise Held("b3_postgres_endpoint_unproved")
            self.selection.check()
        if operation in {"anchor", "verify"}:
            producer = f"{operation}-init"
            control = f"{operation}-clean-before"
            if (producer not in self.children or self.status(producer) != 0
                    or control not in self.children or self.status(control) != 0):
                raise Held("b3_postgres_endpoint_unproved")
        if "-clean-" in operation:
            if role in self.children and self.status(role) is None:
                raise Held("b3_postgres_endpoint_unproved")
            if role != "source" and (f"{role}-init" not in self.children or self.status(f"{role}-init") != 0):
                raise Held("b3_postgres_endpoint_unproved")
            if operation == "source-clean-after" and (role not in self.children or self.status(role) != 0):
                raise Held("b3_postgres_stopped_state_unproved")
        if operation == "source":
            control = "source-clean-before"
            if control not in self.children or self.status(control) != 0:
                raise Held("b3_postgres_stopped_state_unproved")
            try:
                endpoint.data.check()
                identifier = stopped_system_identifier(endpoint.data.fd)
                from .gateb_recovery import check_live_project
                from .instance_layout import check_live_inventory

                check_live_inventory(endpoint.data.live.fd, endpoint.data.fd)
                check_live_project(endpoint.data.live.fd, endpoint.data.fd)
                if stopped_system_identifier(endpoint.data.fd) != identifier:
                    raise Held("b3_postgres_stopped_state_unproved")
            except (OSError, ValueError):
                raise Held("b3_postgres_stopped_state_unproved") from None
        self.used.add(operation)
        if operation in _POSTMASTERS:
            if role != "source":
                endpoint._check_verification_data()
            endpoint._require_no_recovery(stopped=True)
        if operation in _POSTMASTERS or operation == "anchor-init":
            self.provision(endpoint, operation)
        setting = "data_directory" if "-config" in operation else None
        restore = (operation.removeprefix("selection-") if operation in _SELECTION else
                   "anchor" if operation in {"anchor-tenant", "anchor-canonical"} else None)
        cwd, reachable = endpoint.launch_pins(program, setting=setting, restore=restore,
                                              selection=self.selection if operation in _SELECTION else None)
        if any(pin is None for pin in reachable.values()):
            raise Held("b3_postgres_endpoint_unproved")
        with ExitStack() as pipes:
            def pipe():
                pair = os.pipe2(os.O_CLOEXEC)
                for fd in pair:
                    pipes.callback(os.close, fd)
                return pair

            stdin, supply = pipe()
            output, stdout = pipe()
            notices, stderr = pipe()

            def born(pid):
                if type(pid) is int and pid > 0:
                    self.children[operation] = pid, None

            try:
                child = self.supervisor.start_postgres(
                    program=program, endpoint=endpoint, reachable=reachable, pipes=(stdin, stdout, stderr),
                    cwd_role=cwd,
                    peer_pid=peer, snapshot=snapshot or None, setting=setting,
                    schema_only=operation.endswith("-catalog"), restore=restore, observe_child=born, **self.inputs)
            except Exception:
                if operation in self.children:
                    self.control("stop" if operation in _POSTMASTERS else "cancel", operation)
                raise
            try:
                fds = (supply, output, notices)
                if operation in _POSTMASTERS:
                    fds += (endpoint.socket_pin.fd,)
                _send(channel, str(child).encode("ascii"), fds)
            except (OSError, Held) as error:
                raise EOFError("birth reply not delivered") from error

    def stop_on_disconnect(self, holder):
        # Signal clients first so they do not keep feeding the postmasters.
        # Preserve the holder-death watch rule when that is what lost the channel.
        for slot in sorted(self.children, key=_POSTMASTERS.__contains__):
            if not _alive(holder):
                return
            try:
                self.control("stop" if slot in _POSTMASTERS else "cancel", slot)
            except (OSError, ValueError):
                continue

    def status(self, slot):
        child, status = self.children[slot]
        if status is None:
            waited, raw = os.waitpid(child, os.WNOHANG)
            if waited:
                status = os.waitstatus_to_exitcode(raw)
                self.children[slot] = child, status
        return status

    def control(self, operation, value):
        if operation in {"health", "selection"}:
            if self.fault is not None:
                raise Held("b3_helper_operation_held")
            self.supervisor.lifecycle.check()
            self.supervisor.require_launch_healthy()
            if operation == "selection":
                if "anchor" not in self.endpoints or self.selection is not None:
                    raise Held("b3_helper_request_unproved")
                self.provision(self.endpoints["anchor"], operation)
            return b"ok"
        if operation == "drain":
            if any(self.status(child) is None for child in self.children):
                return b"populated"
            self.endpoints["source"]._check_tmp()
            try:
                self.supervisor.drain()
            except Held as error:
                if str(error) != "b0d_parent_populated":
                    raise
                return b"populated"
            return b"ok"
        if value not in self.children:
            raise Held("b3_helper_child_unproved")
        status = self.status(value)
        if status is None and operation != "poll":
            postmaster = value in _POSTMASTERS
            if postmaster != (operation == "stop"):
                raise Held("b3_helper_child_unproved")
            # Until collected this exact child retains its PID.
            try:
                os.kill(self.children[value][0], signal.SIGINT if postmaster else signal.SIGKILL)
            except ProcessLookupError:
                status = self.status(value)
        return b"live" if status is None else str(status).encode("ascii")


def _serve(channel, peer, holder, producer):
    _send(channel, b"ready")
    try:
        while _alive(holder):
            ready = _ready((channel, holder), None)
            if holder in ready:
                break
            with ExitStack() as incoming:
                data, _ = _receive(channel, peer, 0, incoming)
            operation, value = data.decode("ascii").split(" ", 1)
            if _request(operation, value) != data or not _alive(holder):
                break
            try:
                if operation == "fault":
                    reason, _, target = value.partition("/")
                    scope, _, line = target.partition("/")
                    try:
                        producer.record_fault(reason, _FAULT_SCOPES[scope], int(line) if line else None)
                        _send(channel, b"ok")
                    except (OSError, ValueError, RuntimeError):
                        _send(channel, b"!b3_helper_operation_held")
                    continue
                if operation in _LAUNCHES:
                    producer.launch(operation, value, channel)
                    continue
                result = producer.control(operation, value)
                if operation == "selection":
                    _send(channel, result, (producer.selection.fd,))
                    continue
            except Held as error:
                reason = _fault_reason(error)
                prefix = b"!"
                if reason is not None:
                    if operation == "selection":
                        scope = SELECTION_SCOPE
                    elif operation.startswith(("anchor-", "verify-")):
                        scope = ANCHOR_SCOPE if operation.startswith("anchor-") else VERIFIER_SCOPE
                    else:
                        scope = SOURCE_SOCKETS
                    try:
                        producer.record_fault(reason, _fault_scope(error, scope))
                    except (OSError, ValueError, RuntimeError):
                        prefix = b"?"
                else:
                    reason = str(error)
                result = prefix + (reason if reason in _REFUSALS else "b3_helper_operation_held").encode("ascii")
            except OSError:
                result = b"!b3_helper_operation_held"
            _send(channel, result)
            if operation == "drain" and result == b"ok":
                return
    except Exception:
        pass
    finally:
        channel.close()
        if producer.children and _alive(holder):
            producer.stop_on_disconnect(holder)
    # Signals give no drain or release proof. The parent remains decisive.
    while True:
        try:
            for child in producer.children:
                producer.status(child)
            if producer.supervisor.parent.empty():
                return
        except (OSError, ValueError):
            pass
        time.sleep(0.1)


def child_output(process, source=None, *, timeout=None, pace=None):
    """Drain both outputs while optionally sending one bounded-size chunk at a time."""
    deadline = time.monotonic() + (stream_timeout(getattr(process, "slot", None)) if timeout is None else timeout)
    streams = {process.stdout.fileno(): True}
    if process.stderr is not None:
        streams[process.stderr.fileno()] = False
    poll = select.poll()
    for fd in streams:
        poll.register(fd, select.POLLIN)
    supply = None
    if process.stdin is not None and not process.stdin.closed:
        if source is None:
            process.stdin.close()
        else:
            supply = process.stdin.fileno()
            os.set_blocking(supply, False)
            poll.register(supply, select.POLLOUT)
    notices = bytearray()
    process.input_closed_early = False
    pending = memoryview(b"")
    paused = False
    try:
        while streams or supply is not None or paused:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise Held("b3_helper_child_timeout")
            if paused and pace.resume():
                if supply is not None:
                    poll.register(supply, select.POLLOUT)
                paused = False
            wait = min(remaining, 0.05) if paused else remaining
            ready = poll.poll(int(wait * 1000) + 1)
            for fd, _ in ready:
                if fd == supply:
                    if not pending:
                        pending = memoryview(source.read(65536))
                    if pending:
                        try:
                            sent = os.write(fd, pending if pace is None else pending[:pace.remaining])
                            pending = pending[sent:]
                        except BlockingIOError:
                            continue
                        except BrokenPipeError:
                            process.input_closed_early = True
                        else:
                            if pace is not None and pace.delivered(sent):
                                poll.unregister(supply)
                                paused = True
                            continue
                    poll.unregister(supply)
                    process.stdin.close()
                    supply = None
                    continue
                data = os.read(fd, 65536)
                if not data:
                    poll.unregister(fd)
                    del streams[fd]
                elif streams[fd]:
                    yield data
                else:
                    notices.extend(data)
                    del notices[:-16384]
    finally:
        # stderr can contain protected values. Keep only a bounded private tail.
        process.notices = bytes(notices)


class Child:
    def __init__(self, helper, slot, pid, streams):
        self.helper, self.slot, self.pid = helper, slot, pid
        with ExitStack() as opened:
            self.stdin, self.stdout, self.stderr = [
                opened.enter_context(os.fdopen(os.dup(fd), mode, buffering=0))
                for fd, mode in zip(streams, ("wb", "rb", "rb"))
            ]
            opened.pop_all()
        self.notices = b""
        self.postgres_errno = None
        self._reader = None
        self._close_output = threading.Event()
        self._output_eof = False
        if slot in _POSTMASTERS:
            self.stdin.close()
            self._reader = threading.Thread(target=self._postmaster_output, daemon=True)
            self._reader.start()

    def _postmaster_output(self):
        streams = {self.stdout, self.stderr}
        while streams and not self._close_output.is_set():
            for stream in _ready(streams, 0.2):
                data = os.read(stream.fileno(), 65536)
                if not data:
                    streams.remove(stream)
                elif stream is self.stderr:
                    self.notices = (self.notices + data)[-16384:]
                    if self.postgres_errno is None:
                        self.postgres_errno = _diagnostic_errno(self.notices)
        self._output_eof = not streams

    def __enter__(self):
        return self

    def output_drained(self):
        if self._reader is None:
            return True
        self._reader.join(timeout=2)
        return self._output_eof

    def __exit__(self, *_):
        if self._reader is not None:
            self._close_output.set()
            self._reader.join()
        for stream in (self.stdin, self.stdout, self.stderr):
            stream.close()

    def poll(self):
        result = self.helper._call("poll", self.slot)
        return None if result == b"live" else int(result)

    def wait(self, timeout):
        deadline = time.monotonic() + timeout
        while (status := self.poll()) is None:
            if time.monotonic() >= deadline:
                raise Held("b3_helper_child_timeout")
            time.sleep(0.02)
        return status

    def stop(self):
        self.helper._call("stop", self.slot)

    def kill(self):
        self.helper._call("cancel", self.slot)


class LaunchHelper:
    """The key holder can use only this proxy, never a local birth backend."""

    def __init__(self, channel, pid, pidfd, source, verification, anchor=None, stack=None):
        self._channel, self.pid, self._pidfd = channel, pid, pidfd
        self._peer = pid, os.getuid(), os.getgid()
        self._owner = os.getpid(), threading.get_ident()
        self.source, self.verification, self.anchor = source, verification, anchor
        self._postmasters = {}
        self._postmaster_children = {}
        self._source_session = None
        self.checksums = {}
        self.stopped_ids = {}
        self._initializers = set()
        self._stack = stack
        self.selection_fd = None
        self._fault = None
        self._cluster_phase = None

    def _call(self, operation, value=""):
        packet = _request(operation, value)  # Reject before any byte is sent.
        if ((os.getpid(), threading.get_ident()) != self._owner
                or self._channel.fileno() < 0 or not _alive(self._pidfd)):
            raise Held("b3_helper_lost")
        try:
            launch = operation in _LAUNCHES
            self._channel.settimeout(_CONTROL_TIMEOUT)
            _send(self._channel, packet)
            deadline = _BIRTH_TIMEOUT if launch else _CONTROL_TIMEOUT
            ready = _ready((self._channel, self._pidfd), deadline)
            if self._channel not in ready:
                raise Held("b3_helper_lost")
            with ExitStack() as received:
                count = (0, 4 if operation in _POSTMASTERS else 3) if launch else (
                    (0, 1) if operation == "selection" else 0)
                data, fds = _receive(self._channel, self._peer, count, received)
                if operation != "drain" and not _alive(self._pidfd):
                    raise Held("b3_helper_lost")
                if not fds and data[:1] in {b"!", b"?"} and data[1:].decode("ascii") in _REFUSALS:
                    refusal = data[1:].decode("ascii")
                    record_failed = data.startswith(b"?")
                elif launch:
                    if (len(fds) != count[-1] or not re.fullmatch(rb"[1-9][0-9]{0,9}", data)
                            or any(not stat.S_ISFIFO(os.fstat(fd).st_mode) for fd in fds[:3])):
                        raise Held("b3_helper_channel_unproved")
                    if operation in _POSTMASTERS:
                        endpoint = {"source": self.source, "verify": self.verification, "anchor": self.anchor}[operation]
                        with ExitStack() as checked:
                            try:
                                endpoint.socket_pin = self._joined_child(endpoint, endpoint.socket_role, fds[3], checked)
                            except ScratchMismatch as error:
                                with Child(self, operation, int(data), fds[:3]) as child:
                                    self._postmaster_children[endpoint] = child
                                    try:
                                        self._stop_postmaster_fault(endpoint, error)
                                    finally:
                                        del self._postmaster_children[endpoint]
                                raise
                            self._stack.enter_context(checked.pop_all())
                    return Child(self, operation, int(data), fds[:3])
                elif operation == "selection" and data == b"ok" and len(fds) == 1:
                    return os.dup(fds[0])
                elif operation in {"health", "fault"} and data == b"ok":
                    return data
                elif operation == "drain" and data in {b"ok", b"populated"}:
                    return data
                elif operation in {"poll", "stop", "cancel"} and re.fullmatch(rb"(live|-?[0-9]{1,10})", data):
                    return data
                else:
                    raise Held("b3_helper_channel_unproved")
        except ScratchMismatch as error:
            self.record_fault(error, SOURCE_SOCKETS)
            raise
        except (EOFError, OSError, ValueError):
            self._channel.close()
            raise Held("b3_helper_lost") from None
        error = ScratchMismatch(refusal) if refusal == BOUNDARY_MISMATCH else Held(refusal)
        if refusal in _FAULT_CLASSES:
            error.scratch_fault_recorded = True
            self._fault = refusal
            if record_failed:
                error.add_note("b3_scratch_fault_record_unproved")
        raise error

    def record_fault(self, error, scope, *, reason=None, line=None):
        reason = _fault_reason(error) if reason is None else reason
        if reason not in _FAULT_CLASSES or getattr(error, "scratch_fault_recorded", False):
            return
        scope = _fault_scope(error, scope)
        self._fault = reason
        error.add_note(reason)
        try:
            target = f"{reason}/{scope[-1] if scope else ''}"
            self._call("fault", target if line is None else f"{target}/{line}")
        except (OSError, ValueError, RuntimeError):
            error.add_note("b3_scratch_fault_record_unproved")
        error.scratch_fault_recorded = True

    def _writer_code(self, endpoint, error, notices):
        cause = error
        diagnostic = None
        while cause is not None:
            if isinstance(cause, OSError) and cause.errno in {errno.EDQUOT, errno.ENOSPC}:
                return cause.errno
            if isinstance(cause, psycopg.Error):
                message = cause.diag.message_primary
                diagnostic = diagnostic or _postgres_errno(message.encode() if message else b"")
            diagnostic = diagnostic or _postgres_errno(getattr(cause, "postgres_primary", None) or b"")
            cause = cause.__cause__
        postmaster = self._postmaster_children.get(endpoint)
        return (diagnostic
                or (postmaster.postgres_errno if postmaster is not None else None)
                or _diagnostic_errno(notices))

    def writer_fault(self, endpoint, error, notices=b""):
        if (reason := _fault_reason(error)) is not None:
            return reason
        code = self._writer_code(endpoint, error, notices)
        if code == errno.EDQUOT:
            return WRITER_QUOTA
        if code in {errno.ENOSPC, _SHORT_WRITE}:
            return _proved_space_fault(endpoint, endpoint.data_scope, error, short=code is _SHORT_WRITE)
        return None

    def _role(self, endpoint):
        if endpoint is self.source:
            return "source"
        if endpoint is self.verification:
            return "verify"
        if endpoint is not None and endpoint is self.anchor:
            return "anchor"
        raise Held("b3_postgres_endpoint_unproved")

    def start_postmaster(self, endpoint):
        role = self._role(endpoint)
        if (role in self._initializers or role == "source") and role not in self.stopped_ids:
            self.read_stopped(endpoint)
        child = self._call(role)
        self._postmasters[endpoint] = child.pid
        self._postmaster_children[endpoint] = child
        return child

    def connect(self, endpoint):
        self._call("health")
        if (endpoint not in self._postmasters or endpoint is self.source
                and self._source_session is not None and not self._source_session.closed):
            raise Held("b3_postgres_endpoint_unproved")
        try:
            conn = endpoint.connect(self.postmaster_pid(endpoint))
        except ScratchMismatch as error:
            if self._cluster_phase is None:
                self.record_fault(error, SOURCE_SOCKETS)
            raise
        try:
            role = self._role(endpoint)
            self.checksums[role] = check_capacity_settings(conn, role)
        except BaseException:
            conn.close()
            raise
        if endpoint is self.source:
            self._source_session = conn
        return conn

    def postmaster_pid(self, endpoint):
        if endpoint not in self._postmasters:
            raise Held("b3_postgres_endpoint_unproved")
        return self._postmasters[endpoint]

    def require_session(self, endpoint, conn):
        self.require_healthy()
        if endpoint not in self._postmasters:
            raise Held("b3_postgres_endpoint_unproved")
        endpoint.require_session(conn, self._postmasters[endpoint])
        role = self._role(endpoint)
        self.checksums[role] = check_capacity_settings(conn, role)

    def start_dump(self, endpoint, snapshot, *, schema_only=False):
        role = self._role(endpoint)
        if type(schema_only) is not bool or (role != "source" and not schema_only):
            raise Held("b3_helper_request_unproved")
        if role == "source":
            if self._source_session is None or self._source_session.closed:
                raise Held("b3_source_settings_unproved")
            check_source_settings(self._source_session)
            check_capacity_settings(self._source_session, role)
        return self._call(role + ("-catalog" if schema_only else "-data"), snapshot)

    def start_restore(self):
        return self._call("verify-restore")

    def create_verifier_stage(self):
        """Exercise the fixed stage CREATE independently of the held restore."""
        endpoint = self.verification
        try:
            with self.write_phase(VERIFIER_SCOPE):
                self._create_verifier_stage(endpoint)
        except Exception as error:
            postmaster = self._postmaster_children.get(endpoint)
            failed = _fault_reason(error) is not None or self._writer_code(endpoint, error, b"") is not None
            if not failed and postmaster is not None:
                try:
                    failed = postmaster.poll() is not None
                except Held:
                    error.add_note("b3_postgres_stopped_state_unproved")
            if failed:
                self._stop_postmaster_fault(endpoint, error)
                self.record_fault(error, VERIFIER_SCOPE, reason=self.writer_fault(endpoint, error))
            raise

    def _create_verifier_stage(self, endpoint):
        with closing(self.connect(endpoint)) as conn:
            if (not verifier_inventory_empty(conn, endpoint.account)
                    or conn.execute("SELECT pg_catalog.pg_database_size('template0') <= %s",
                                    (_STAGE_TEMPLATE_BYTES,)).fetchone() != (True,)):
                raise Held("b3_verifier_stage_template_unproved")
            conn.execute("SELECT pg_catalog.set_config('statement_timeout', %s, false)",
                         (f"{int(_STAGE_SECONDS * 1000)}ms",))
            deadline = time.monotonic() + _STAGE_SECONDS
            try:
                conn.pgconn.send_query(b"CREATE DATABASE upms_verify_stage TEMPLATE template0 STRATEGY WAL_LOG")
                results = conn.wait(receive_results(conn.pgconn), timeout=max(0.001, deadline - time.monotonic()))
                if time.monotonic() > deadline:
                    raise Held("b3_verifier_stage_deadline_unproved")
                if len(results) != 1:
                    raise Held("b3_verifier_stage_completion_unproved")
                if (results[0].error_field(psycopg.pq.DiagnosticField.SQLSTATE) == b"57014"):
                    raise Held("b3_verifier_stage_deadline_unproved")
                if results[0].status != ExecStatus.COMMAND_OK or results[0].command_status != b"CREATE DATABASE":
                    error = Held("b3_verifier_stage_completion_unproved")
                    error.postgres_primary = results[0].error_field(psycopg.pq.DiagnosticField.MESSAGE_PRIMARY)
                    raise error
            except (OSError, psycopg.Error) as error:
                # Completion is uncertain. Keep the fence and all stage
                # residue; the containing attempt must still prove drain.
                cancel_query(conn, endpoint, self.postmaster_pid(endpoint))
                raise Held("b3_verifier_stage_deadline_unproved") from error

    def start_anchor_init(self):
        child = self._call("anchor-init")
        self._initializers.add("anchor")
        return child

    def start_verifier_init(self):
        child = self._call("verify-init")
        self._initializers.add("verify")
        return child

    def read_stopped(self, endpoint, *, after=False):
        role = self._role(endpoint)
        slot = f"{role}-clean-{'after' if after else 'before'}"
        with self._call(slot) as child:
            try:
                data = bytearray()
                for chunk in child_output(child, timeout=20):
                    data.extend(chunk)
                    if len(data) > 65536:
                        raise Held("b3_postgres_stopped_state_unproved")
                if child.wait(10):
                    raise Held("b3_postgres_stopped_state_unproved")
            finally:
                if child.poll() is None:
                    child.kill()
        identifier = stopped_control(data, role)
        if ((after and self.stopped_ids.get(role) != identifier)
                or any(other != role and value == identifier for other, value in self.stopped_ids.items())):
            raise Held("b3_postgres_stopped_state_unproved")
        self.stopped_ids[role] = identifier
        return identifier

    def start_anchor_restore(self, part):
        if part not in {"tenant", "canonical"}:
            raise Held("b3_helper_request_unproved")
        return self._call(f"anchor-{part}")

    def stop_failed_anchor(self):
        return self._stop_failed_postmaster(self.anchor)

    def _stop_postmaster_fault(self, endpoint, error):
        try:
            if self._stop_failed_postmaster(endpoint) is False:
                error.add_note("b3_postgres_output_drain_unproved")
        except Exception:
            error.add_note("b3_postgres_stopped_state_unproved")

    def _stop_failed_postmaster(self, endpoint):
        role = self._role(endpoint)
        self._call("stop", role)
        deadline = time.monotonic() + 10
        while self._call("poll", role) == b"live":
            if time.monotonic() >= deadline:
                raise Held("b3_postgres_stopped_state_unproved")
            time.sleep(0.02)
        child = self._postmaster_children.get(endpoint)
        drained = child is None or child.output_drained()
        self.read_stopped(endpoint, after=True)
        return drained

    def start_selection_read(self, table):
        if table not in {"event", "tombstone"}:
            raise Held("b3_helper_request_unproved")
        return self._call(f"selection-{table}")

    @staticmethod
    def _joined_child(endpoint, role, fd, stack):
        parent = endpoint.scope_pin(role[:-1])
        pin = Pin.from_parent(parent, role[-1])
        stack.callback(pin.close)
        check_scratch_pin(role, pin, parent)
        if (not os.path.samestat(os.fstat(fd), os.fstat(pin.fd))
                or parent.fixture.mount_id(fd) != parent.fixture.mount_id(parent.fd)):
            raise ScratchMismatch("b3_postgres_endpoint_unproved", role)
        return pin

    def selection_path(self):
        return self.anchor.scope_pin(SELECTION_SCOPE).path / ARCHIVE_SELECTION

    def prepare_selection(self):
        if self.selection_fd is not None:
            raise Held("b3_helper_request_unproved")

        def release():
            self.selection_fd = None
            os.close(fd)

        with ExitStack() as checked:
            role = (*SELECTION_SCOPE, ARCHIVE_SELECTION)
            try:
                expected = self.selection_path()
                fd = self._call("selection")
                checked.callback(release)
                pin = self._joined_child(self.anchor, role, fd, checked)
                self.anchor.require_scope_fit(SELECTION_SCOPE, empty_child=(role, pin))
            except Held as error:
                self.record_fault(error, SELECTION_SCOPE)
                raise
            self.selection_fd = fd
            self._stack.enter_context(checked.pop_all())
        return expected

    def require_healthy(self):
        self._call("health")

    @contextmanager
    def write_phase(self, *roles):
        # A health reply alone cannot cover loss immediately after the reply.
        # This process holds its own shared locks until the writes finish.
        fixture = self.source.data.fixture
        with ExitStack() as locks:
            locks.enter_context(acquire(fixture, scope="lifecycle", actor="S", mode="shared"))
            for target in sorted({allocation(role[0] if isinstance(role, tuple) else role) for role in roles}):
                locks.enter_context(acquire(fixture, scope="use", target=target, actor="S", mode="shared"))
            if self._fault is not None:
                error = Held(self._fault)
                error.scratch_fault_recorded = True
                raise error
            self.require_healthy()
            scope = next((role for role in roles if isinstance(role, tuple)), None)
            previous = self._cluster_phase
            if scope in _CLUSTER_LINES:
                self._cluster_phase = scope
            try:
                self.source.require_scope_fit(scope)
                self.source._check_tmp()
                yield
            except Held as error:
                # Cluster writers sample the stop before recording a fault.
                if scope not in _CLUSTER_LINES:
                    self.record_fault(error, scope)
                raise
            except OSError as error:
                if scope == SELECTION_SCOPE:
                    code = error.errno
                    if code in {errno.EDQUOT, errno.ENOSPC}:
                        reason = WRITER_QUOTA if code == errno.EDQUOT else WRITE_FAULT
                        if code == errno.ENOSPC:
                            reason = _proved_space_fault(self.source, scope, error)
                            if reason is None:
                                raise
                        refusal = Held(reason)
                        self.record_fault(refusal, _fault_scope(error, scope))
                        raise refusal from error
                raise
            finally:
                self._cluster_phase = previous

    def start_parser(self, endpoint, *, after=False):
        role = self._role(endpoint)
        suffix = ("-after" if after else "-before") if role == "verify" else ""
        return self._call(f"{role}-config{suffix}")

    def drain(self):
        if self._call("drain") != b"ok":
            raise Held("b0d_parent_populated")
        os.waitpid(self.pid, 0)


def _close_inherited(keep):
    _, limit = resource.getrlimit(resource.RLIMIT_NOFILE)
    if limit == resource.RLIM_INFINITY:
        raise Held("b3_helper_start_unproved")
    start = 3
    for fd in sorted(keep):
        os.closerange(start, fd)
        start = fd + 1
    os.closerange(start, limit)
    with open(os.devnull, "r+b", buffering=0) as null:
        for fd in (0, 1, 2):
            os.dup2(null.fileno(), fd)


def start_public_helper(*, fixture, expected, parent, endpoint, instance, source, verification,
                        workload, boot, attempt, authorize, backend, view, stack, anchor=None):
    """Fixture bootstrap. Call from the fresh supervisor, before key intake."""
    global _started_pid
    _fixture(fixture)
    if (not key_absent() or _started_pid == os.getpid() or threading.active_count() != 1
            or threading.current_thread() is not threading.main_thread()):
        raise Held("b3_helper_start_unproved")
    # Check both current assignments and the original exec environment, which
    # can still be visible in the fork even after an assignment is unset.
    with open("/proc/self/environ", "rb") as original:
        names = {os.fsdecode(item.partition(b"=")[0]) for item in original.read().split(b"\0") if item}
    if not (names | os.environ.keys()) <= _PUBLIC_ENV:
        raise Held("b3_helper_public_environment_unproved")
    if (source.role != "live" or verification.role != "scratch:verify"
            or source.scratch is not verification.scratch
            or source.data.fixture is not fixture or parent.fixture is not fixture
            or any(owner is not fixture for owner in (backend.fixture, view.fixture, workload.namespace))):
        raise Held("b3_postgres_endpoint_unproved")
    if anchor is not None and (anchor.purpose != "anchor" or anchor.scratch is not source.scratch
                               or anchor.data is not source.scratch or anchor.verification_data is not None):
        raise Held("b3_postgres_endpoint_unproved")
    if verification.purpose != "verify":
        raise Held("b3_postgres_endpoint_unproved")
    targets = (source, verification) if anchor is None else (source, verification, anchor)
    data_pins = () if verification.verification_data is None else (verification.verification_data,)
    pins = (parent.pin, source.data.live, source.data, source.scratch, *data_pins,
            *(pin for target in targets for pin in target.scopes.values()))
    for pin in pins:
        pin.check()
    source.recheck("pg_controldata")
    empty_parent(parent)
    endpoint = endpoint_key(endpoint)
    _started_pid = os.getpid()
    key_holder = os.getpid(), os.getuid(), os.getgid()
    with ExitStack() as starting:
        holder = _open_pidfd(key_holder[0])
        starting.callback(os.close, holder)
        client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        starting.enter_context(server)
        stack.enter_context(client)
        for channel in (client, server):
            channel.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
            channel.settimeout(_START_TIMEOUT)
        pid = os.fork()
        if pid == 0:
            client.close()
            try:
                _close_inherited({server.fileno(), holder, *(pin.fd for pin in pins)})
                resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
                signal.signal(signal.SIGCHLD, signal.SIG_DFL)
                cutover = Cutover(fixture, expected)
                cutover.stage(lambda probe: not probe.switch_open, lambda probe: probe.switch_open)
                supervisor = DraftSupervisor(fixture, cutover, parent, endpoint, instance)
                source.recheck("pg_controldata")
                producer = _Producer(supervisor, source, verification, anchor, workload, boot, attempt,
                                     authorize, backend, view)
                producer.instance = instance
                _serve(server, key_holder, holder, producer)
            except BaseException:
                os._exit(1)
            os._exit(0)
        server.close()
        pidfd = _open_pidfd(pid)
        stack.callback(os.close, pidfd)
        with ExitStack() as incoming:
            try:
                ready, _ = _receive(client, (pid, os.getuid(), os.getgid()), 0, incoming)
            except (EOFError, OSError, ValueError):
                client.close()
                if not _alive(pidfd):
                    os.waitpid(pid, 0)
                raise Held("b3_helper_start_unproved") from None
        if ready != b"ready" or not _alive(pidfd):
            raise Held("b3_helper_start_unproved")
        return LaunchHelper(client, pid, pidfd, source, verification, anchor, stack)
