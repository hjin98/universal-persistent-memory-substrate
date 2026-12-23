"""Allocation pins, exact-parent observation and isolated launch ordering."""

from contextlib import ExitStack
from dataclasses import dataclass
import fcntl
import os
from pathlib import Path
import re
import stat
from threading import RLock
from types import MappingProxyType
from typing import Mapping

from .gateb_b0d_lock import Held, acquire, allocation, component, identity, require, require_no_pending_close
from .gateb_lock import trusted_directory
from .gateb_project_quota import PROJINHERIT, ProjectQuota
from .gateb_scratch import COPY_STEM_PATTERN, SCOPES, option_a_enabled
from .gateb_storage import INSTANCE_PROJECTS

CLONE_INTO_CGROUP = 1 << 33
LIVE_PG = ("live", "pg")
SOURCE_TMP = ("scratch:verify", "scope-tmp")
SOURCE_SOCKETS = ("scratch:verify", "scope-sockets")
SOURCE_SOCKET = (*SOURCE_SOCKETS, "source-socket")
_SCOPES = MappingProxyType({("scratch:" + allocation, scope.name): scope
                           for allocation, scopes in SCOPES.items() for scope in scopes})
_SUPERVISORS = {}


def scratch_scope(role):
    if not isinstance(role, tuple) or len(role) not in (2, 3):
        return None
    scope = _SCOPES.get(role[:2])
    if scope is None or len(role) == 2:
        return scope
    name = role[-1]
    if (name in scope.directories or name in scope.option_a_directories and option_a_enabled()
            or scope.copy_suffix == ".verify"
            and re.fullmatch(COPY_STEM_PATTERN + re.escape(scope.copy_suffix), name)):
        return scope
    return None


class Pin:
    def __init__(self, fixture, path):
        self.fixture = fixture
        self.path = Path(path)
        self.fd = None
        if not self.path.is_relative_to(fixture.root):
            raise Held("b0d_pin_unproved")
        owners = (fixture.owner_uid, fixture.uid)
        try:
            with trusted_directory(fixture.root, self.path, owners) as opened:
                self._identity = self._stamp(opened)
                self.fd = os.dup(opened)
        except (OSError, RuntimeError, ValueError) as error:
            raise Held("b0d_pin_unproved") from error

    @classmethod
    def from_parent(cls, parent, name):
        component(name)
        pin = cls.__new__(cls)
        pin.fixture, pin.path = parent.fixture, parent.path / name
        pin.fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                         dir_fd=parent.fd)
        try:
            pin._identity = pin._stamp(pin.fd)
            pin.check()
        except BaseException:
            pin.close()
            raise
        return pin

    def _stamp(self, fd):
        info = os.fstat(fd)
        return identity(info), self.fixture.mount_id(fd), info.st_uid, info.st_gid, info.st_mode

    def check(self):
        if self.fd is None:
            raise Held("b0d_pin_unproved")
        try:
            owners = (self.fixture.owner_uid, self.fixture.uid)
            with trusted_directory(self.fixture.root, self.path, owners) as opened:
                if any(self._stamp(fd) != self._identity for fd in (opened, self.fd)):
                    raise Held("b0d_pin_unproved")
        except (OSError, RuntimeError, ValueError) as error:
            raise Held("b0d_pin_unproved") from error

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None


class LivePgPin(Pin):
    """Hold PGDATA directly from the live role for the source launch lifetime."""

    def __init__(self, live):
        self.fixture = live.fixture
        self.path = live.path / "pg"
        self.live = live
        self.fd = None
        if live.path != role_path(self.fixture.root, "live"):
            raise Held("b0d_pin_unproved")
        try:
            live.check()
            self.fd = os.open("pg", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                              dir_fd=live.fd)
            self._identity = self._stamp(self.fd)
            self.check()
        except (OSError, ValueError):
            self.close()
            raise Held("b0d_pin_unproved") from None

    def check(self):
        self.live.check()
        super().check()
        try:
            info = os.fstat(self.fd)
            parent = os.fstat(self.live.fd)
            if (info.st_uid != self.fixture.uid or self.fixture.mount_id(self.fd) != self.fixture.mount_id(self.live.fd)
                    or not os.path.samestat(info, os.stat("pg", dir_fd=self.live.fd, follow_symlinks=False))
                    or not os.path.samestat(parent, os.stat("..", dir_fd=self.fd, follow_symlinks=False))):
                raise Held("b0d_pin_unproved")
            ProjectQuota(self.live.fd, ioctl=fcntl.ioctl).check_tag(self.fd, INSTANCE_PROJECTS["live"][0])
        except (OSError, ValueError):
            raise Held("b0d_pin_unproved") from None


class Parent:
    """Read the fixed parent's events via its verified directory descriptor."""

    def __init__(self, fixture):
        self.fixture = fixture
        self.pin = Pin(fixture, fixture.root / "upms-alloc")

    def close(self):
        self.pin.close()

    def empty(self):
        try:
            self.pin.check()
            fd = os.open("cgroup.events", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                         dir_fd=self.pin.fd)
            try:
                data = os.read(fd, 4097)
                if not stat.S_ISREG(os.fstat(fd).st_mode) or len(data) > 4096:
                    raise Held("b0d_population_unproved")
                visible = os.stat("cgroup.events", dir_fd=self.pin.fd, follow_symlinks=False)
                if identity(visible) != identity(os.fstat(fd)):
                    raise Held("b0d_population_unproved")
            finally:
                os.close(fd)
            self.pin.check()
        except (OSError, ValueError) as error:
            raise Held("b0d_population_unproved") from error
        entries = {}
        for line in data.splitlines():
            fields = line.split(b" ")
            if len(fields) != 2 or fields[0] in entries or fields[1] not in (b"0", b"1"):
                raise Held("b0d_population_unproved")
            entries[fields[0]] = fields[1]
        if b"populated" not in entries:
            raise Held("b0d_population_unproved")
        return entries[b"populated"] == b"0"

    def attempt(self, boot, attempt):
        self.pin.check()
        boot, attempt = component(boot), component(attempt)
        if ":" in boot or ":" in attempt:
            raise Held("b0d_invalid_identity")
        return Pin(self.fixture, self.pin.path / f"{boot}:{attempt}")


def empty_parent(parent):
    if not parent.empty():
        raise Held("b0d_parent_populated")


@dataclass(frozen=True)
class Birth:
    """Creation input. The native backend must use a verified absolute executable."""

    flags: int
    cgroup_fd: int
    cwd_fd: int
    pipes: tuple[int, int, int]
    paths: Mapping[str | tuple[str, ...], str]


def role_path(root, role):
    """The allocation paths provisioned by O and pinned by the installed entry."""
    if role == LIVE_PG or scratch_scope(role) is not None:
        return role_path(root, role[0]).joinpath(*role[1:])
    if isinstance(role, tuple):
        raise Held("b0d_pin_unproved")
    name = allocation(role)
    mount = root / "mnt/upms" / name.removeprefix("scratch:")
    return mount / role if name == "instance" else mount


class ScratchMismatch(Held):
    """The read completed and the scratch identity differs."""

    def __init__(self, reason, role=None):
        super().__init__(reason)
        if role is not None:
            self.scratch_scope = role[:2]


def check_scratch_pin(role, pin, parent):
    scope = scratch_scope(role)
    if (scope is None or parent is None or pin.fixture is not parent.fixture
            or pin.path != parent.path / role[-1]):
        raise Held("b0d_pin_unproved")
    fixture = pin.fixture
    try:
        info = os.fstat(pin.fd)
        if ((info.st_uid, info.st_gid, info.st_mode) != (fixture.uid, fixture.gid, stat.S_IFDIR | 0o700)
                or fixture.mount_id(pin.fd) != fixture.mount_id(parent.fd)
                or not os.path.samestat(info, os.stat(role[-1], dir_fd=parent.fd, follow_symlinks=False))):
            raise ScratchMismatch("b0d_pin_unproved", role)
        quota = ProjectQuota(parent.fd, ioctl=fcntl.ioctl)
        if len(role) == 2:
            flags, _, _, project, _, _ = quota.attributes(parent.fd)
            if project or flags & PROJINHERIT:
                raise ScratchMismatch("b0d_pin_unproved", role)
        flags, _, _, project, _, _ = quota.attributes(pin.fd)
        if project != scope.project or not flags & PROJINHERIT:
            raise ScratchMismatch("b0d_pin_unproved", role)
    except ScratchMismatch:
        raise
    except (OSError, ValueError) as error:
        raise Held("b0d_pin_unproved") from error
    pin.check()


class Supervisor:
    """Retain shared lifecycle exclusion until the exact parent drains."""

    def __init__(self, fixture, cutover, parent, endpoint, instance):
        self.fixture = fixture
        self.cutover = cutover
        self.parent = parent
        self._transition = RLock()
        self._launch_held = False
        self._locks = ExitStack()
        cutover.require_active()
        try:
            for scope, target in ((".cutover", endpoint), (".lease", endpoint), ("instance", instance)):
                self._locks.enter_context(acquire(fixture, scope=scope, actor="S",
                                                  mode="exclusive", target=target))
            self.lifecycle = self._locks.enter_context(
                acquire(fixture, scope="lifecycle", actor="S", mode="shared"))
            cutover.require_active()
            empty_parent(parent)
            require_no_pending_close(fixture)
        except BaseException:
            self._locks.close()
            raise
        _SUPERVISORS[self.lifecycle.identity] = self

    def drain(self):
        self.lifecycle.check()
        with self._transition:
            self.lifecycle.check()
            empty_parent(self.parent)
            self._locks.close()
            del _SUPERVISORS[self.lifecycle.identity]

    def launch(self, *, boot, attempt, reachable, cwd_role, pipes, key_absent, create, check_child):
        """Verify first access to each role in the child's view while exclusion holds."""
        self.cutover.require_active()
        require(self.lifecycle, self.fixture, "lifecycle", actor="S", mode="shared")
        with self._transition:
            with ExitStack() as stack:
                self.lifecycle.check()
                self.require_launch_healthy()
                if key_absent() is not True:
                    raise Held("b0d_live_recovery_key")
                stack.enter_context(acquire(self.fixture, scope="launch-barrier", actor="S", mode="shared"))
                group = self.parent.attempt(boot, attempt)
                stack.callback(group.close)
                reachable = MappingProxyType(dict(reachable))
                for target in sorted({allocation(role[0] if isinstance(role, tuple) else role)
                                      for role in reachable}):
                    stack.enter_context(acquire(self.fixture, scope="use", target=target, actor="S", mode="shared"))
                for role, pin in reachable.items():
                    if pin.fixture is not self.fixture or pin.path != role_path(self.fixture.root, role):
                        raise Held("b0d_pin_unproved")
                    if role == LIVE_PG and (not isinstance(pin, LivePgPin) or pin.live is not reachable.get("live")):
                        raise Held("b0d_pin_unproved")
                    if scratch_scope(role) is not None:
                        check_scratch_pin(role, pin, reachable.get(role[0] if len(role) == 2 else role[:-1]))
                    else:
                        pin.check()
                if cwd_role not in reachable:
                    raise Held("b0d_pin_unproved")
                cwd = reachable[cwd_role]
                paths = MappingProxyType({role: os.path.relpath(pin.path, cwd.path)
                                          for role, pin in reachable.items()})
                if (len(pipes) != 3 or len(set(pipes)) != 3
                        or any(fd < 3 or not stat.S_ISFIFO(os.fstat(fd).st_mode) for fd in pipes)):
                    raise Held("b0d_pipe_unproved")
                group.check()
                self.lifecycle.check()
                try:
                    # The backend must place at creation. There is no child-side placement path.
                    child = create(Birth(CLONE_INTO_CGROUP, group.fd, cwd.fd, pipes, paths))
                except OSError as error:
                    raise Held("b0d_placement_unproved") from error
                # Once creation returns, keep the hold unless the entire check passes.
                self._launch_held = True
                if type(child) is not int or child <= 0:
                    raise Held("b0d_placement_unproved")
                if check_child(child, cwd, reachable) is not True:
                    raise Held("b0d_postlaunch_identity_unproved")
            self._launch_held = False
            return child

    def require_launch_healthy(self):
        if self._launch_held:
            raise Held("b0d_postlaunch_hold")
