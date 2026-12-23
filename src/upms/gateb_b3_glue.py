"""B-3 launch and process observation machinery."""

from contextlib import ExitStack, contextmanager
import ctypes
from hashlib import file_digest
import math
import os
from pathlib import Path
import select
import stat
import sys
import time

from .gateb_b0d_launch import CLONE_INTO_CGROUP, SOURCE_SOCKETS, Supervisor, empty_parent
from .gateb_b0d_lock import Held, acquire, allocation, component, identity, require
from .gateb_lock import trusted_directory
from .gateb_proc import ProcView, Reference


_private_intake = False


def begin_private_intake():
    global _private_intake
    _private_intake = True


def key_absent():
    return not _private_intake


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

        admitted = inputs.pop("key_absent")
        return super().launch(create=guarded, key_absent=lambda: key_absent() and admitted(), **inputs)

    def start(self, *, boot, attempt, reachable, cwd_role, pipes, executable, digest,
              argv, env, authorize, key_absent, backend, view, receipt_seconds,
               launch_inputs=None, observe_child=None):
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
                    child = backend.create(birth, executable, reachable, child_argv, child_env, write_fd)
                    if observe_child is not None:
                        observe_child(child)
                    return child

            def check(child, cwd, pins):
                deadline = time.monotonic() + receipt_seconds
                ready, _, _ = select.select((read_fd,), (), (), receipt_seconds)
                if not ready or os.read(read_fd, 1) != b"1":
                    return False
                while (remaining := deadline - time.monotonic()) > 0:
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
                       schema_only=False, peer_pid=None, restore=None, **inputs):
        if workload.namespace is not self.fixture:
            raise Held("b3_workload_inventory_unproved")
        executable, digest = workload.verify(program)
        pins = dict(inputs["reachable"])
        inputs["reachable"] = pins

        def launch_inputs(birth):
            if workload.verify(program) != (executable, digest):
                raise Held("b3_workload_inventory_unproved")
            args = endpoint.launch_inputs(program, executable, birth, pins, inputs["cwd_role"],
                                          snapshot=snapshot, setting=setting, schema_only=schema_only, restore=restore)
            if program == "initdb":
                argv, env = args
                args = argv, (*env, f"PATH={workload.initializer_path()}")
            endpoint.recheck(program, setting=setting, restore=restore)
            if program == "postgres" and setting is None:
                endpoint.require_scope_fit(SOURCE_SOCKETS, payload=4096, inodes=2)
                if endpoint.purpose != "source":
                    endpoint.require_scope_fit(endpoint.data_scope)
            elif program == "initdb":
                endpoint.require_scope_fit(endpoint.data_scope,
                                           empty_child=(endpoint.data_role, endpoint.verification_data))
            elif program == "pg_restore" and restore == "anchor":
                endpoint.require_scope_fit(endpoint.data_scope)
            # Keep the listener proof last, immediately before native birth.
            if program == "pg_dump" or program == "pg_restore" and restore not in {"event", "tombstone"}:
                endpoint.check_peer(peer_pid)
            return args

        return self.start(executable=executable, digest=digest, argv=(str(executable),), env=(),
                          launch_inputs=launch_inputs, **inputs)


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
