"""B-3 launch and process observation machinery."""

from contextlib import ExitStack, contextmanager
import ctypes
from hashlib import file_digest
import math
import os
from pathlib import Path
import select
import stat
import struct
import sys
import time

from .gateb_b0d_close import Reference
from .gateb_b0d_launch import CLONE_INTO_CGROUP, Supervisor, empty_parent
from .gateb_b0d_lock import Held, acquire, allocation, component, identity, require
from .gateb_b3_workload import check_source_settings
from .gateb_lock import trusted_directory


def _fixture(fixture):
    host = getattr(sys, "_upms_fixture_bound", None)
    if (not isinstance(host, Path) or not fixture.root.is_relative_to(host / "run")
            or fixture.root.resolve() != fixture.root or fixture.uid != os.geteuid()):
        raise Held("b3_fixture_binding_required")


@contextmanager
def _payload(fixture, path, expected):
    """Verify an ELF on the custodian-owned, non-group-writable path chain."""
    if not path.is_absolute() or not path.is_relative_to(fixture.root):
        raise Held("b3_executable_unproved")
    with trusted_directory(fixture.root, path.parent, fixture.owner_uid) as parent:
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(fd, "rb") as stream:
            before = os.fstat(stream.fileno())
            if (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1
                    or before.st_uid != fixture.owner_uid or stat.S_IMODE(before.st_mode) != 0o555
                    or before.st_size > 64 * 1024 * 1024):
                raise Held("b3_executable_unproved")
            elf = stream.read(4) == b"\x7fELF"
            stream.seek(0)
            digest = file_digest(stream, "sha256").hexdigest()
            after = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
            if (identity(before) != identity(after) or before.st_ctime_ns != after.st_ctime_ns
                    or digest != expected or not elf):
                raise Held("b3_executable_unproved")
            yield identity(before)


class _RoleAccess(ctypes.Structure):
    _fields_ = [("path", ctypes.c_char_p), ("pin", ctypes.c_int)]


class NativeBirth:
    """Read the first-directory receipt from the exact native child."""

    def __init__(self, fixture, library, digest):
        path = Path(library)
        self.fixture = fixture
        with _payload(fixture, path, digest):
            self.native = ctypes.CDLL(str(path), use_errno=True)
        self.clone = self.native.upms_b3_clone_exec
        self.clone.argtypes = [
            ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.c_char_p,
            ctypes.c_int, ctypes.POINTER(_RoleAccess), ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_char_p), ctypes.POINTER(ctypes.c_char_p),
        ]
        self.clone.restype = ctypes.c_long

    def create(self, birth, executable, reachable, argv, env, receipt):
        if birth.flags != CLONE_INTO_CGROUP:
            raise Held("b0d_placement_unproved")
        if not argv or set(reachable) != set(birth.paths):
            raise Held("b3_workload_inputs_unproved")
        roles = (_RoleAccess * len(reachable))(*(
            _RoleAccess(os.fsencode(path), reachable[role].fd) for role, path in birth.paths.items()
        ))
        argv = (ctypes.c_char_p * (len(argv) + 1))(*map(os.fsencode, argv), None)
        env = (ctypes.c_char_p * (len(env) + 1))(*map(os.fsencode, env), None)
        child = self.clone(birth.cgroup_fd, birth.cwd_fd, (ctypes.c_int * 3)(*birth.pipes),
                           os.fsencode(executable), receipt, roles, len(roles), argv, env)
        if child < 0:
            error = ctypes.get_errno()
            raise OSError(error, os.strerror(error))
        return child


def _attempt_group(supervisor, boot, attempt):
    require(supervisor.lifecycle, supervisor.fixture, "lifecycle", actor="S", mode="shared")
    parent = supervisor.parent
    boot, attempt = component(boot), component(attempt)
    if ":" in boot or ":" in attempt:
        raise Held("b0d_invalid_identity")
    name = f"{boot}:{attempt}"
    with acquire(supervisor.fixture, scope="launch-barrier", actor="S", mode="shared"):
        parent.pin.check()
        try:
            os.mkdir(name, mode=0o700, dir_fd=parent.pin.fd)
        except FileExistsError as error:
            raise Held("b3_attempt_name_in_use") from error
        try:
            return parent.attempt(boot, attempt)
        except BaseException:
            os.rmdir(name, dir_fd=parent.pin.fd)
            raise


def _discard_attempt(supervisor, group):
    with acquire(supervisor.fixture, scope="launch-barrier", actor="S", mode="shared"):
        current = os.stat(group.path.name, dir_fd=supervisor.parent.pin.fd, follow_symlinks=False)
        if identity(current) != identity(os.fstat(group.fd)):
            raise Held("b0d_placement_unproved")
        os.rmdir(group.path.name, dir_fd=supervisor.parent.pin.fd)


class DraftSupervisor(Supervisor):
    """Set the frozen supervisor hold on any uncertain creation outcome."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._groups = {}

    def drain(self):
        with self._transition:
            empty_parent(self.parent)
            for key, group in tuple(self._groups.items()):
                _discard_attempt(self, group)
                group.close()
                del self._groups[key]
            super().drain()

    def launch(self, *, create, **inputs):
        def guarded(birth):
            # The frozen caller owns the transition lock and has passed admission.
            self._launch_held = True
            return create(birth)

        return super().launch(create=guarded, **inputs)

    def start(self, *, boot, attempt, reachable, cwd_role, pipes, executable, digest,
              argv, env, authorize, key_absent, backend, view, receipt_seconds,
              launch_inputs=None, observed_cwd=None):
        """Draft producer entry. Its caller must own exact model and sink admission."""
        if view.fixture is not self.fixture or backend.fixture is not self.fixture:
            raise Held("b3_fixture_binding_required")
        executable = Path(executable)
        if (not math.isfinite(receipt_seconds) or receipt_seconds <= 0
                or not argv or Path(argv[0]) != executable):
            raise Held("b3_workload_inputs_unproved")
        with self._transition, ExitStack() as cleanup:
            self.cutover.require_active()
            require(self.lifecycle, self.fixture, "lifecycle", actor="S", mode="shared")
            self.require_launch_healthy()
            if authorize(self.lifecycle) is not True or key_absent() is not True:
                raise Held("b3_launch_authority_unproved")
            expected = cleanup.enter_context(_payload(self.fixture, executable, digest))
            read_fd, write_fd = os.pipe2(os.O_CLOEXEC | os.O_NONBLOCK)
            cleanup.callback(os.close, read_fd)
            cleanup.callback(os.close, write_fd)
            key = boot, attempt
            group = self._groups.get(key)
            if group is None:
                group = _attempt_group(self, boot, attempt)
                self._groups[key] = group

            def create(birth):
                group.check()
                if identity(os.fstat(group.fd)) != identity(os.fstat(birth.cgroup_fd)):
                    raise Held("b0d_placement_unproved")
                if authorize(self.lifecycle) is not True or key_absent() is not True:
                    raise Held("b3_launch_authority_unproved")
                with _payload(self.fixture, executable, digest) as visible:
                    if expected != visible:
                        raise Held("b3_executable_unproved")
                    child_argv, child_env = (argv, env) if launch_inputs is None else launch_inputs(birth)
                    return backend.create(birth, executable, reachable, child_argv, child_env, write_fd)

            def check(child, cwd, pins):
                deadline = time.monotonic() + receipt_seconds
                ready, _, _ = select.select((read_fd,), (), (), receipt_seconds)
                if not ready or os.read(read_fd, 1) != b"1":
                    return False
                while (remaining := deadline - time.monotonic()) > 0:
                    if observed_cwd is not None:
                        observed_cwd.check()
                        cwd = observed_cwd
                    if view.child_matches(child, cwd, pins, expected, group):
                        return True
                    time.sleep(min(remaining, 0.01))
                return False

            try:
                return self.launch(boot=boot, attempt=attempt, reachable=reachable, cwd_role=cwd_role,
                                   pipes=pipes, key_absent=key_absent, create=create, check_child=check)
            except BaseException as error:
                try:
                    _discard_attempt(self, group)
                except (OSError, ValueError) as cleanup_error:
                    error.add_note(f"attempt group retained: {cleanup_error}")
                else:
                    del self._groups[key]
                    group.close()
                raise

    def start_postgres(self, *, workload, program, endpoint, snapshot=None, setting=None,
                       schema_only=False, peer_pid=None, **inputs):
        if workload.namespace is not self.fixture:
            raise Held("b3_workload_inventory_unproved")
        executable, digest = workload.verify(program)
        pins = dict(inputs["reachable"])
        inputs["reachable"] = pins

        def launch_inputs(birth):
            if workload.verify(program) != (executable, digest):
                raise Held("b3_workload_inventory_unproved")
            args = endpoint.launch_inputs(program, executable, birth, pins, inputs["cwd_role"],
                                          snapshot=snapshot, setting=setting, schema_only=schema_only)
            if program in {"pg_dump", "pg_restore"}:
                endpoint.check_peer(peer_pid)
            # This is the last observation before the native create call.
            endpoint.recheck(program)
            return args

        return self.start(executable=executable, digest=digest, argv=(str(executable),), env=(),
                          launch_inputs=launch_inputs,
                          observed_cwd=endpoint.verification_data if program == "postgres" and setting is None else None,
                          **inputs)


class E24Launch:
    """The two endpoints and child creation inputs for one E24 attempt.

    The caller owns admission and the key-free process. It retains this scope
    until both postmasters and all their clients have drained.
    """

    def __init__(self, supervisor, *, source, verification, workload, boot, attempt,
                 authorize, key_absent, backend, view, receipt_seconds):
        if (source.role != "live" or verification.role != "scratch:verify"
                or source.scratch is not verification.scratch or source.data.fixture is not supervisor.fixture):
            raise Held("b3_postgres_endpoint_unproved")
        self.supervisor = supervisor
        self.source = source
        self.verification = verification
        self._inputs = dict(workload=workload, boot=boot, attempt=attempt,
                            authorize=authorize, key_absent=key_absent, backend=backend,
                            view=view, receipt_seconds=receipt_seconds)
        self._postmasters = {}
        self._source_session = None

    def start_postmaster(self, endpoint, *, pipes):
        if endpoint in self._postmasters:
            raise Held("b3_postgres_endpoint_unproved")
        child = self._start(endpoint, "postgres", pipes, cwd_role=endpoint.role)
        self._postmasters[endpoint] = child
        return child

    def connect(self, endpoint):
        self.supervisor.lifecycle.check()
        if (endpoint not in self._postmasters or endpoint is self.source
                and self._source_session is not None and not self._source_session.closed):
            raise Held("b3_postgres_endpoint_unproved")
        conn = endpoint.connect(self._postmasters[endpoint])
        if endpoint is self.source:
            self._source_session = conn
        return conn

    def start_dump(self, endpoint, *, pipes, snapshot, schema_only=False):
        if endpoint is self.source:
            if self._source_session is None or self._source_session.closed:
                raise Held("b3_source_settings_unproved")
            check_source_settings(self._source_session)
        return self._start(endpoint, "pg_dump", pipes, cwd_role=self.verification.role,
                           peer_pid=self._postmasters.get(endpoint), snapshot=snapshot, schema_only=schema_only)

    def start_restore(self, *, pipes):
        endpoint = self.verification
        return self._start(endpoint, "pg_restore", pipes, cwd_role=endpoint.role,
                           peer_pid=self._postmasters.get(endpoint))

    def _start(self, endpoint, program, pipes, **options):
        if endpoint not in (self.source, self.verification):
            raise Held("b3_postgres_endpoint_unproved")
        pins = {endpoint.role: endpoint.data, self.verification.role: endpoint.scratch}
        return self.supervisor.start_postgres(program=program, endpoint=endpoint, reachable=pins,
                                             pipes=pipes, **self._inputs, **options)


@contextmanager
def host_reader(fixture):
    _fixture(fixture)
    with acquire(fixture, scope="lifecycle", actor="H", mode="shared") as held:
        yield held


@contextmanager
def owner_exclusion(fixture, *, roles):
    _fixture(fixture)
    with ExitStack() as locks:
        lifecycle = locks.enter_context(acquire(fixture, scope="lifecycle", actor="O",
                                                mode="exclusive"))
        uses = tuple(locks.enter_context(acquire(fixture, scope="use", actor="O",
                                                mode="exclusive", target=target))
                     for target in sorted({allocation(role) for role in roles}))
        yield lifecycle, uses


class ProcView:
    """Read procfs links through the kernel. Unknown or changing samples hold."""

    def __init__(self, fixture, *, service_uid, devices, cgroup_root=None, actor="O"):
        self.fixture = fixture
        self.root = fixture.root / "proc"
        self.cgroup_root = cgroup_root if cgroup_root is not None else fixture.root
        self.service_uid = service_uid
        self.actor = actor
        self.devices = frozenset(devices)
        if not self.devices or actor not in {"O", "S"}:
            raise Held("b0d_last_use_unproved")

    def _read(self, path, limit=1024 * 1024):
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise Held("b0d_last_use_unproved")
            data = stream.read(limit + 1)
        if len(data) > limit:
            raise Held("b0d_last_use_unproved")
        return data

    def _ids(self, path, *, descriptors=False):
        if path.name == "fd" and path.parent.parent.parent.name == str(os.getpid()):
            names = self._own_fds(path)
        else:
            names = os.listdir(path)
        result = frozenset(int(name) for name in names if name.isascii() and name.isdecimal())
        if descriptors and len(result) != len(names):
            raise Held("b0d_last_use_unproved")
        return result

    @staticmethod
    def _own_fds(path):
        # listdir opens and reports its own transient descriptor. Read through
        # one known descriptor and exclude exactly that observation handle.
        libc = ctypes.CDLL(None, use_errno=True)
        read = libc.getdents64
        read.argtypes = (ctypes.c_int, ctypes.c_void_p, ctypes.c_size_t)
        read.restype = ctypes.c_ssize_t
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        try:
            buffer = ctypes.create_string_buffer(8192)
            names = []
            while (count := read(fd, buffer, len(buffer))) > 0:
                data = buffer.raw[:count]
                offset = 0
                while offset < count:
                    length = struct.unpack_from("=H", data, offset + 16)[0]
                    if length < 20 or offset + length > count:
                        raise Held("b0d_last_use_unproved")
                    name, end, _ = data[offset + 19:offset + length].partition(b"\0")
                    if not end:
                        raise Held("b0d_last_use_unproved")
                    if name not in {b".", b"..", str(fd).encode()}:
                        names.append(name.decode("ascii"))
                    offset += length
            if count < 0:
                error = ctypes.get_errno()
                raise OSError(error, os.strerror(error))
            return names
        finally:
            os.close(fd)

    def _start(self, task, tid):
        before, _, after = self._read(task / "stat", 8192).rpartition(b") ")
        fields = after.split()
        if before.split(b" (", 1)[0] != str(tid).encode() or len(fields) < 20:
            raise Held("b0d_last_use_unproved")
        return int(fields[19])

    def _identity(self, path):
        # procfs magic links refer to objects, which need not have pathnames.
        return identity(path.stat())

    def child_matches(self, child, cwd, pins, executable, group):
        process = self.root / str(child)
        try:
            start = self._start(process, child)
            group.check()
            for pin in pins.values():
                pin.check()
            group_name = group.path.relative_to(self.cgroup_root).as_posix()
            return (self._read(process / "cgroup", 4096) == f"0::/{group_name}\n".encode()
                    and self._identity(process / "cwd") == identity(os.fstat(cwd.fd))
                    and self._identity(process / "exe") == executable
                    and self._start(process, child) == start)
        except (OSError, RuntimeError, ValueError):
            return False

    def _uids(self, task):
        uids = [line.split()[1:] for line in self._read(task / "status").splitlines()
                if line.startswith(b"Uid:")]
        if len(uids) != 1 or len(uids[0]) != 4:
            raise Held("b0d_last_use_unproved")
        return tuple(map(int, uids[0]))

    def _task_refs(self, task, tid):
        start = self._start(task, tid)
        uids = self._uids(task)
        found = set()
        in_scope = self.service_uid in uids or task.parent.parent.name == str(os.getpid())
        try:
            if in_scope:
                self._observe_refs(task, tid, found)
            if self._start(task, tid) != start or self._uids(task) != uids:
                raise Held("b0d_last_use_unproved")
        except FileNotFoundError as error:
            if in_scope or task.exists():
                raise Held("b0d_last_use_unproved") from error
        return tid, start, uids, found, in_scope

    def _observe_refs(self, task, tid, found):
        if self.actor == "S" and task.parent.parent.name != str(os.getpid()):
            raise Held("b0d_last_use_unproved")
        mount_ns = self._identity(task / "ns/mnt")
        if mount_ns != self._identity(self.root / "self/ns/mnt"):
            raise Held("b0d_last_use_unproved")
        for kind in ("cwd", "root", "exe"):
            if self._identity(task / kind)[0] in self.devices:
                found.add(Reference(tid, kind))
        fds = self._ids(task / "fd", descriptors=True)
        for fd in fds:
            if self._identity(task / "fd" / str(fd))[0] in self.devices:
                found.add(Reference(tid, "fd", fd))
        if fds != self._ids(task / "fd", descriptors=True):
            raise Held("b0d_last_use_unproved")
        for line in self._read(task / "maps").splitlines():
            fields = line.split(None, 5)
            if len(fields) < 5:
                raise Held("b0d_last_use_unproved")
            major, minor = (int(value, 16) for value in fields[3].split(b":"))
            if os.makedev(major, minor) in self.devices:
                found.add(Reference(tid, "map"))

    def _scan(self):
        pids = self._ids(self.root)
        if os.getpid() not in pids:
            raise Held("b0d_last_use_unproved")
        sample = []
        for pid in sorted(pids):
            tasks = self.root / str(pid) / "task"
            try:
                tids = self._ids(tasks, descriptors=True)
            except FileNotFoundError:
                if pid == os.getpid() or tasks.parent.exists():
                    raise
                continue
            if pid not in tids and tasks.parent.exists():
                raise Held("b0d_last_use_unproved")
            for tid in sorted(tids):
                task = tasks / str(tid)
                try:
                    sample.append(self._task_refs(task, tid))
                except FileNotFoundError:
                    if pid == os.getpid() or task.exists():
                        raise
        if not any(task[0] == os.getpid() for task in sample):
            raise Held("b0d_last_use_unproved")
        return sample

    def references(self, _cleanup_fds):
        """Return references for the frozen guard to check against its exact exceptions."""
        try:
            first = self._scan()
            second = self._scan()
            before = {(tid, start): uids for tid, start, uids, _, _ in first}
            after = {(tid, start): uids for tid, start, uids, _, _ in second}
            if any(before[key] != after[key] for key in before.keys() & after.keys()):
                raise Held("b0d_last_use_unproved")
            scoped = [task for task in first if task[4]]
            if [task for task in second if task[4]] != scoped:
                raise Held("b0d_last_use_unproved")
            refs = set().union(*(task[3] for task in scoped))
            return tuple(sorted(refs, key=lambda ref: (ref.pid, ref.kind, ref.fd or -1)))
        except (OSError, RuntimeError, ValueError) as error:
            raise Held("b0d_last_use_unproved") from error
