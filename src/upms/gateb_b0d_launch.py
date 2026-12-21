"""Allocation pins, exact-parent observation and isolated launch ordering."""

from contextlib import ExitStack
from dataclasses import dataclass
import fcntl
import os
from pathlib import Path
import stat
from threading import RLock
from types import MappingProxyType
from typing import Mapping

from .gateb_b0d_lock import Held, acquire, allocation, component, identity, require, require_no_pending_close
from .gateb_lock import trusted_directory
from .gateb_project_quota import ProjectQuota
from .gateb_storage import INSTANCE_PROJECTS

CLONE_INTO_CGROUP = 1 << 33
LIVE_PG = ("live", "pg")
SOURCE_TMP = ("scratch:verify", "scope-tmp")
SOURCE_SOCKETS = ("scratch:verify", "scope-sockets")
SOURCE_SOCKET = (*SOURCE_SOCKETS, "source-socket")
_DESCENDANTS = frozenset((LIVE_PG, SOURCE_TMP, SOURCE_SOCKETS, SOURCE_SOCKET))
_SUPERVISORS = {}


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
                self._identity = identity(os.fstat(opened)), fixture.mount_id(opened)
                self.fd = os.dup(opened)
        except (OSError, RuntimeError, ValueError) as error:
            raise Held("b0d_pin_unproved") from error

    def check(self):
        if self.fd is None:
            raise Held("b0d_pin_unproved")
        try:
            owners = (self.fixture.owner_uid, self.fixture.uid)
            with trusted_directory(self.fixture.root, self.path, owners) as opened:
                if any((identity(os.fstat(fd)), self.fixture.mount_id(fd)) != self._identity
                       for fd in (opened, self.fd)):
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
            self._identity = identity(os.fstat(self.fd)), self.fixture.mount_id(self.fd)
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
    if role in _DESCENDANTS:
        return role_path(root, role[0]).joinpath(*role[1:])
    name = allocation(role)
    mount = root / "mnt/upms" / name.removeprefix("scratch:")
    return mount / role if name == "instance" else mount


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
                for target in sorted({allocation(role[0] if role in _DESCENDANTS else role)
                                      for role in reachable}):
                    stack.enter_context(acquire(self.fixture, scope="use", target=target, actor="S", mode="shared"))
                for role, pin in reachable.items():
                    if pin.fixture is not self.fixture or pin.path != role_path(self.fixture.root, role):
                        raise Held("b0d_pin_unproved")
                    if role == LIVE_PG and (not isinstance(pin, LivePgPin) or pin.live is not reachable.get("live")):
                        raise Held("b0d_pin_unproved")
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
