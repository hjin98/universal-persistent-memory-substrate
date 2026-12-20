"""One key-free E24 launch process and its private control channel."""

from array import array
from contextlib import ExitStack
import ctypes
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

from .gateb_b0d_cutover import Cutover
from .gateb_b0d_launch import empty_parent
from .gateb_b0d_lock import Held, endpoint_key
from .gateb_b3_glue import DraftSupervisor, _fixture
from .gateb_b3_workload import check_source_settings

_LAUNCHES = {
    "source": ("live", "postgres"),
    "verify": ("scratch:verify", "postgres"),
    "source-catalog": ("live", "pg_dump"),
    "source-data": ("live", "pg_dump"),
    "verify-catalog": ("scratch:verify", "pg_dump"),
    "verify-restore": ("scratch:verify", "pg_restore"),
}
_SNAPSHOT = re.compile(r"[0-9A-F]{8}-[0-9A-F]{8}-[1-9][0-9]{0,9}", re.ASCII)
_PIDS = struct.Struct("3i")
_FDS = array("i").itemsize
_TIMEOUT = 20
_started_pid = None


def _request(operation, value):
    """Produce and check the same closed grammar at both ends."""
    if type(operation) is not str or type(value) is not str:
        raise Held("b3_helper_request_unproved")
    if operation in {"source-catalog", "source-data", "verify-catalog"}:
        valid = _SNAPSHOT.fullmatch(value)
    elif operation in {"poll", "stop", "cancel"}:
        valid = value in _LAUNCHES
    else:
        valid = operation in {"source", "verify", "verify-restore", "health", "drain"} and value == ""
    if not valid:
        raise Held("b3_helper_request_unproved")
    return f"{operation} {value}".encode("ascii")


def _send(channel, data, fds=()):
    rights = [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array("i", fds))] if fds else []
    if channel.sendmsg([data], rights) != len(data):
        raise Held("b3_helper_channel_unproved")


def _receive(channel, peer, descriptors, stack):
    room = socket.CMSG_SPACE(_PIDS.size) + socket.CMSG_SPACE(3 * _FDS)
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
    if (unknown or credentials != [peer] or len(fds) != descriptors
            or flags & (socket.MSG_TRUNC | socket.MSG_CTRUNC)):
        raise Held("b3_helper_channel_unproved")
    return data, fds


def _alive(pidfd):
    return not select.select((pidfd,), (), (), 0)[0]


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


class _Producer:
    def __init__(self, supervisor, source, verification, workload, boot, attempt, authorize, backend, view):
        self.supervisor = supervisor
        self.endpoints = {item.role: item for item in (source, verification)}
        self.inputs = dict(workload=workload, boot=boot, attempt=attempt, authorize=authorize,
                           key_absent=lambda: True, backend=backend, view=view, receipt_seconds=3)
        self.postmasters = {}
        self.children = {}

    def launch(self, operation, snapshot, channel):
        if operation in self.children:
            raise Held("b3_helper_request_unproved")
        role, program = _LAUNCHES[operation]
        endpoint = self.endpoints[role]
        postmaster = self.postmasters.get(role)
        if (program == "postgres") == (postmaster is not None):
            raise Held("b3_postgres_endpoint_unproved")
        if postmaster is not None and self.status(postmaster) is not None:
            raise Held("b3_postgres_peer_unproved")
        with ExitStack() as pipes:
            def pipe():
                pair = os.pipe2(os.O_CLOEXEC)
                for fd in pair:
                    pipes.callback(os.close, fd)
                return pair

            stdin, supply = pipe()
            output, stdout = pipe()
            notices, stderr = pipe()
            reachable = {role: endpoint.data, "scratch:verify": endpoint.scratch}
            child = self.supervisor.start_postgres(
                program=program, endpoint=endpoint, reachable=reachable, pipes=(stdin, stdout, stderr),
                cwd_role=role if program == "postgres" else "scratch:verify",
                peer_pid=self.children[postmaster][0] if postmaster is not None else None,
                snapshot=snapshot or None, schema_only=operation.endswith("-catalog"), **self.inputs)
            self.children[operation] = child, None
            if program == "postgres":
                self.postmasters[role] = operation
            _send(channel, str(child).encode("ascii"), (supply, output, notices))

    def status(self, slot):
        child, status = self.children[slot]
        if status is None:
            waited, raw = os.waitpid(child, os.WNOHANG)
            if waited:
                status = os.waitstatus_to_exitcode(raw)
                self.children[slot] = child, status
        return status

    def control(self, operation, value):
        self.supervisor.lifecycle.check()
        if operation == "health":
            self.supervisor.require_launch_healthy()
            return b"ok"
        if operation == "drain":
            if any(self.status(child) is None for child in self.children):
                return b"populated"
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
            postmaster = _LAUNCHES[value][1] == "postgres"
            if postmaster != (operation == "stop"):
                raise Held("b3_helper_child_unproved")
            # Until collected this exact child retains its PID.
            os.kill(self.children[value][0], signal.SIGINT if postmaster else signal.SIGKILL)
        return b"live" if status is None else str(status).encode("ascii")


def _serve(channel, peer, holder, producer):
    _send(channel, b"ready")
    try:
        while _alive(holder):
            ready, _, _ = select.select((channel, holder), (), ())
            if holder in ready:
                break
            with ExitStack() as incoming:
                data, _ = _receive(channel, peer, 0, incoming)
            operation, value = data.decode("ascii").split(" ", 1)
            if _request(operation, value) != data or not _alive(holder):
                break
            if operation in _LAUNCHES:
                producer.launch(operation, value, channel)
            else:
                result = producer.control(operation, value)
                _send(channel, result)
                if operation == "drain" and result == b"ok":
                    return
    except (EOFError, OSError, ValueError, KeyError):
        pass
    finally:
        channel.close()
    # An abandoned channel grants no stop, cleanup or release. The parent
    # remains decisive, even for a birth whose PID was never sent back.
    while True:
        try:
            for child in producer.children:
                producer.status(child)
            if producer.supervisor.parent.empty():
                return
        except (OSError, ValueError):
            pass
        time.sleep(0.1)


class Child:
    def __init__(self, helper, slot, pid, streams):
        self.helper, self.slot, self.pid = helper, slot, pid
        with ExitStack() as opened:
            self.stdin, self.stdout, self.stderr = [
                opened.enter_context(os.fdopen(os.dup(fd), mode, buffering=0))
                for fd, mode in zip(streams, ("wb", "rb", "rb"))
            ]
            opened.pop_all()

    def __enter__(self):
        return self

    def __exit__(self, *_):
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

    def __init__(self, channel, pid, pidfd, source, verification):
        self._channel, self.pid, self._pidfd = channel, pid, pidfd
        self._peer = pid, os.getuid(), os.getgid()
        self._owner = os.getpid(), threading.get_ident()
        self.source, self.verification = source, verification
        self._postmasters = {}
        self._source_session = None

    def _call(self, operation, value=""):
        packet = _request(operation, value)  # Reject before any byte is sent.
        if ((os.getpid(), threading.get_ident()) != self._owner
                or self._channel.fileno() < 0 or not _alive(self._pidfd)):
            raise Held("b3_helper_lost")
        try:
            _send(self._channel, packet)
            with ExitStack() as received:
                launch = operation in _LAUNCHES
                data, fds = _receive(self._channel, self._peer, 3 if launch else 0, received)
                if operation != "drain" and not _alive(self._pidfd):
                    raise Held("b3_helper_lost")
                if launch:
                    if (not re.fullmatch(rb"[1-9][0-9]{0,9}", data)
                            or any(not stat.S_ISFIFO(os.fstat(fd).st_mode) for fd in fds)):
                        raise Held("b3_helper_channel_unproved")
                    return Child(self, operation, int(data), fds)
                if not re.fullmatch(rb"(ok|live|populated|-?[0-9]{1,10})", data):
                    raise Held("b3_helper_channel_unproved")
                return data
        except (EOFError, OSError, ValueError):
            self._channel.close()
            raise Held("b3_helper_lost") from None

    def _role(self, endpoint):
        if endpoint is self.source:
            return "source"
        if endpoint is self.verification:
            return "verify"
        raise Held("b3_postgres_endpoint_unproved")

    def start_postmaster(self, endpoint):
        child = self._call(self._role(endpoint))
        self._postmasters[endpoint] = child.pid
        return child

    def connect(self, endpoint):
        self._call("health")
        if (endpoint not in self._postmasters or endpoint is self.source
                and self._source_session is not None and not self._source_session.closed):
            raise Held("b3_postgres_endpoint_unproved")
        conn = endpoint.connect(self._postmasters[endpoint])
        if endpoint is self.source:
            self._source_session = conn
        return conn

    def start_dump(self, endpoint, snapshot, *, schema_only=False):
        role = self._role(endpoint)
        if type(schema_only) is not bool or (role == "verify" and not schema_only):
            raise Held("b3_helper_request_unproved")
        if role == "source":
            if self._source_session is None or self._source_session.closed:
                raise Held("b3_source_settings_unproved")
            check_source_settings(self._source_session)
        return self._call(role + ("-catalog" if schema_only else "-data"), snapshot)

    def start_restore(self):
        return self._call("verify-restore")

    def drain(self):
        if self._call("drain") != b"ok":
            raise Held("b0d_parent_populated")
        os.waitpid(self.pid, 0)


def _close_inherited(keep):
    limit, _ = resource.getrlimit(resource.RLIMIT_NOFILE)
    start = 3
    for fd in sorted(keep):
        os.closerange(start, fd)
        start = fd + 1
    os.closerange(start, limit)
    with open(os.devnull, "r+b", buffering=0) as null:
        for fd in (0, 1, 2):
            os.dup2(null.fileno(), fd)


def start_public_helper(*, fixture, expected, parent, endpoint, instance, source, verification,
                        workload, boot, attempt, authorize, backend, view, stack):
    """Fixture bootstrap. Call from the fresh supervisor, before key intake."""
    global _started_pid
    _fixture(fixture)
    if (_started_pid == os.getpid() or threading.active_count() != 1
            or threading.current_thread() is not threading.main_thread()):
        raise Held("b3_helper_start_unproved")
    if (source.role != "live" or verification.role != "scratch:verify"
            or source.scratch is not verification.scratch
            or source.data.fixture is not fixture or parent.fixture is not fixture
            or any(owner is not fixture for owner in (backend.fixture, view.fixture, workload.namespace))):
        raise Held("b3_postgres_endpoint_unproved")
    pins = (parent.pin, source.data, source.scratch, verification.verification_data)
    for pin in pins:
        pin.check()
    for target in (source, verification):
        target.recheck("postgres")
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
            channel.settimeout(_TIMEOUT)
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
                for target in (source, verification):
                    target.recheck("postgres")
                producer = _Producer(supervisor, source, verification, workload, boot, attempt,
                                     authorize, backend, view)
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
        return LaunchHelper(client, pid, pidfd, source, verification)
