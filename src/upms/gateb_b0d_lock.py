"""B-0d lock protocol. Reachable only on a fresh, bound fixture root."""

from contextlib import contextmanager
import errno
import fcntl
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import threading
import uuid

from .gateb_lock import trusted_directory
from .gateb_protocol import PERSISTENT_ROLES, PROFILE_SCRATCH

PROTOCOL = "upms-posix-b0d"
_COMPONENT = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,127}")
_OPEN = os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
_HELD = {}
_REGISTRY = threading.Lock()


def _after_fork():
    global _REGISTRY
    _HELD.clear()
    _REGISTRY = threading.Lock()


os.register_at_fork(after_in_child=_after_fork)


class Held(ValueError):
    """A mechanism refusal, with a stable reason."""


def component(value):
    if not isinstance(value, str) or not _COMPONENT.fullmatch(value):
        raise Held("b0d_invalid_identity")
    return value


def identity(info):
    return info.st_dev, info.st_ino


def allocation(role):
    if role in PERSISTENT_ROLES:
        return "instance"
    if role in PROFILE_SCRATCH:
        return role
    raise Held("b0d_lock_scope_unproved")


class Fixture:
    """Allocate a new unenrolled tree inside the committed fixture binding."""

    def __init__(self):
        host = getattr(sys, "_upms_fixture_bound", None)
        if not isinstance(host, Path) or getattr(sys, "_upms_fixture_host", None) != host:
            raise Held("b0d_fixture_binding_required")
        self._directory = tempfile.TemporaryDirectory(prefix="b0d-", dir=host / "run")
        self.root = Path(self._directory.name)
        run = self.root / "run"
        run.mkdir(mode=0o700)
        legacy = run / "upms-luks"
        legacy.mkdir(mode=0o700)
        self.legacy = legacy / "lifecycle.lock"
        self.legacy.touch(mode=0o644)
        self.legacy.chmod(0o644)
        self.locks = self.root / "locks"
        self.locks.mkdir(mode=0o700)
        self.uid = os.geteuid()

    def close(self):
        self._directory.cleanup()


class Acquisition:
    protocol = PROTOCOL

    def __init__(self, fixture, target, actor, mode, scope, fd):
        self.fixture = fixture
        self.target = target
        self.actor = actor
        self.mode = mode
        self.scope = scope
        self.identity = uuid.uuid4().hex
        self._inode = identity(os.fstat(fd))
        self._owner = os.getpid()
        self._fd = fd

    def check(self):
        if (self._owner != os.getpid() or self._fd is None
                or _HELD.get(self._inode) is not self):
            raise Held("b0d_acquisition_ended")
        with trusted_directory(self.fixture.root, self.target.parent, self.fixture.uid) as parent:
            current = os.stat(self.target.name, dir_fd=parent, follow_symlinks=False)
            flags = os.fstat(self._fd)
            if not _valid(current, self.fixture.uid) or identity(current) != identity(flags):
                raise Held("b0d_lock_identity_unproved")


def _valid(info, uid):
    return (stat.S_ISREG(info.st_mode) and info.st_uid == uid and info.st_nlink == 1
            and stat.S_IMODE(info.st_mode) == 0o600)


def _legacy_sealed(fixture):
    info = fixture.legacy.lstat()
    return (stat.S_ISREG(info.st_mode) and info.st_uid == fixture.uid and info.st_nlink == 1
            and stat.S_IMODE(info.st_mode) == 0)


def require_no_pending_close(fixture):
    try:
        (fixture.root / "close-execution").lstat()
    except FileNotFoundError:
        return
    raise Held("interrupted_close")


@contextmanager
def acquire(fixture, *, scope, actor, mode, target=None, protocol=PROTOCOL):
    """One attempt. Borrow an existing token for nested use and never reopen its inode."""
    if (protocol != PROTOCOL or not _legacy_sealed(fixture)):
        raise Held("b0d_mixed_lock_protocol")
    if scope == "lifecycle" and target is None:
        if (actor, mode) not in {("O", "exclusive"), ("S", "shared"), ("H", "shared")}:
            raise Held("b0d_lock_scope_unproved")
        name = scope
    elif scope == "launch-barrier" and target is None and actor == "S" and mode in {"shared", "exclusive"}:
        name = scope
    elif scope == "use" and (actor, mode) in {("S", "shared"), ("S", "exclusive"), ("O", "exclusive")}:
        name = f"use-{component(target)}"
    elif scope in {".cutover", ".lease", "instance"} and actor == "S" and mode == "exclusive":
        name = f"{scope.lstrip('.')}-{component(target)}"
    else:
        raise Held("b0d_lock_scope_unproved")
    path = fixture.locks / name
    with trusted_directory(fixture.root, path.parent, fixture.uid) as parent:
        with _REGISTRY:
            held = _take(fixture, path, parent, actor, mode, scope)
        try:
            held.check()
            yield held
        finally:
            with _REGISTRY:
                if held._owner == os.getpid():
                    del _HELD[held._inode]
                os.close(held._fd)
                held._fd = None


def _take(fixture, path, parent, actor, mode, scope):
    try:
        visible = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
    except FileNotFoundError:
        # Only this helper creates names in the trusted lock directory.
        visible = None
    if visible is not None and identity(visible) in _HELD:
        raise Held("b0d_nested_acquisition_requires_borrow")
    fd = os.open(path.name, _OPEN | os.O_RDWR | os.O_CREAT, 0o600, dir_fd=parent)
    try:
        if not _valid(os.fstat(fd), fixture.uid):
            raise Held("b0d_lock_identity_unproved")
        operation = fcntl.LOCK_SH if mode == "shared" else fcntl.LOCK_EX
        try:
            fcntl.lockf(fd, operation | fcntl.LOCK_NB)
        except OSError as error:
            if error.errno not in (errno.EACCES, errno.EAGAIN):
                raise
            raise Held("b0d_lock_busy") from error
        held = Acquisition(fixture, path, actor, mode, scope, fd)
        _HELD[held._inode] = held
        return held
    except BaseException:
        os.close(fd)
        raise


def require(acquisition, fixture, scope, *, actor=None, mode=None):
    acquisition.check()
    if (acquisition.fixture is not fixture or acquisition.scope != scope
            or (actor is not None and acquisition.actor != actor)
            or (mode is not None and acquisition.mode != mode)):
        raise Held("b0d_lock_scope_unproved")
