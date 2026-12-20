"""B-0d whole-file record locks and the sealed legacy namespace."""

from contextlib import contextmanager
import errno
import fcntl
from hashlib import sha256
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import threading
import uuid

from . import gateb_lock as legacy_lock
from .gateb_lock import trusted_directory
from .gateb_protocol import PERSISTENT_ROLES, PROFILE_SCRATCH

PROTOCOL = "upms-posix-b0d"
_COMPONENT = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,127}")
_OPEN = os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
_HELD = {}
_REGISTRY = threading.Lock()
_HOST_LOCKS = {"lifecycle": 0o640, "launch-barrier": 0o660,
               "use-instance": 0o660, **{f"use-{role}": 0o660 for role in PROFILE_SCRATCH}}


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


class Namespace:
    """The configured owner and service accounts for one host-wide namespace."""

    def __init__(self, root, *, service_uid, service_gid, owner_uid=0, owner_gid=0):
        self.root = Path(root)
        self.uid = service_uid
        self.gid = service_gid
        self.owner_uid = owner_uid
        self.owner_gid = owner_gid
        self.legacy = self.root / "run/upms-luks/lifecycle.lock"
        self.locks = self.legacy.parent / "b0d"

    def mount_id(self, fd):
        from .gateb_host import HostPaths, _mount_id

        return _mount_id(fd, HostPaths(proc=self.root / "proc"))

    @classmethod
    def observe(cls, root, *, owner_uid=0, owner_gid=0):
        """Resolve O's provisioned directory metadata, or refuse ambiguous handoff."""
        root = Path(root)
        with trusted_directory(root, root / "run/upms-luks", owner_uid) as parent:
            info = os.stat("lifecycle.lock", dir_fd=parent, follow_symlinks=False)
            if _valid(info, owner_uid, owner_gid, 0o644):
                return None
            if not _valid(info, owner_uid, owner_gid, 0):
                raise Held("b0d_mixed_lock_protocol")
            fd = os.open("b0d", _OPEN | os.O_RDONLY | os.O_DIRECTORY, dir_fd=parent)
            try:
                fixed = os.fstat(fd)
                service = os.stat("service", dir_fd=fd, follow_symlinks=False)
                if (not _valid_directory(fixed, owner_uid, fixed.st_gid, 0o750)
                        or not _valid_directory(service, service.st_uid, fixed.st_gid, 0o700)):
                    raise Held("b0d_lock_identity_unproved")
                return cls(root, service_uid=service.st_uid, service_gid=fixed.st_gid,
                           owner_uid=owner_uid, owner_gid=owner_gid)
            finally:
                os.close(fd)

    def provision(self):
        """O creates the fixed inodes before sealing legacy. Resume in place."""
        with trusted_directory(self.root, self.legacy.parent, self.owner_uid) as parent:
            self._provision_dir(parent, self.locks.name, self.owner_uid, 0o750)
        with self.directory(self.locks) as parent:
            self._provision_dir(parent, "service", self.uid, 0o700)
            for name, mode in _HOST_LOCKS.items():
                try:
                    fd = os.open(name, _OPEN | os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                                 0o600, dir_fd=parent)
                except FileExistsError:
                    info = os.stat(name, dir_fd=parent, follow_symlinks=False)
                    if not _valid(info, self.owner_uid, self.gid, mode):
                        raise Held("b0d_lock_identity_unproved") from None
                else:
                    try:
                        os.fchown(fd, self.owner_uid, self.gid)
                        os.fchmod(fd, mode)
                        os.fsync(fd)
                    finally:
                        os.close(fd)
            os.fsync(parent)
        with trusted_directory(self.root, self.legacy.parent, self.owner_uid) as parent:
            os.fsync(parent)

    def _provision_dir(self, parent, name, uid, mode):
        try:
            os.mkdir(name, 0o700, dir_fd=parent)
        except FileExistsError:
            info = os.stat(name, dir_fd=parent, follow_symlinks=False)
            if not _valid_directory(info, uid, self.gid, mode):
                raise Held("b0d_lock_identity_unproved") from None
        else:
            fd = os.open(name, _OPEN | os.O_RDONLY | os.O_DIRECTORY, dir_fd=parent)
            try:
                os.fchown(fd, uid, self.gid)
                os.fchmod(fd, mode)
                os.fsync(fd)
            finally:
                os.close(fd)

    @contextmanager
    def directory(self, path):
        with trusted_directory(self.root, self.locks, self.owner_uid) as parent:
            if not _valid_directory(os.fstat(parent), self.owner_uid, self.gid, 0o750):
                raise Held("b0d_lock_identity_unproved")
            if path == self.locks:
                yield parent
            elif path == self.locks / "service":
                fd = os.open("service", _OPEN | os.O_RDONLY | os.O_DIRECTORY, dir_fd=parent)
                try:
                    if not _valid_directory(os.fstat(fd), self.uid, self.gid, 0o700):
                        raise Held("b0d_lock_identity_unproved")
                    yield fd
                finally:
                    os.close(fd)
            else:
                raise Held("b0d_lock_scope_unproved")


class Fixture(Namespace):
    """Allocate a new unenrolled tree inside the committed fixture binding."""

    def __init__(self):
        host = getattr(sys, "_upms_fixture_bound", None)
        if not isinstance(host, Path) or getattr(sys, "_upms_fixture_host", None) != host:
            raise Held("b0d_fixture_binding_required")
        self._directory = tempfile.TemporaryDirectory(prefix="b0d-", dir=host / "run")
        super().__init__(self._directory.name, owner_uid=os.geteuid(), owner_gid=os.getegid(),
                         service_uid=os.geteuid(), service_gid=os.getegid())
        run = self.root / "run"
        run.mkdir(mode=0o700)
        legacy = run / "upms-luks"
        legacy.mkdir(mode=0o700)
        self.legacy.touch(mode=0o644)
        self.legacy.chmod(0o644)
        self.provision()

    def mount_id(self, fd):
        # Ordinary fixture directories share a synthetic mount identity.
        return 1

    def close(self):
        self._directory.cleanup()


class Acquisition:
    protocol = PROTOCOL

    def __init__(self, fixture, target, actor, mode, scope, fd, spec, verifier):
        self.fixture = fixture
        self.target = target
        self.actor = actor
        self.mode = mode
        self.scope = scope
        self.root = fixture.root
        self._scope = scope
        self._uid = fixture.owner_uid
        self._verifier = verifier
        self._spec = spec
        self.identity = uuid.uuid4().hex
        self._inode = identity(os.fstat(fd))
        self._owner = os.getpid()
        self._fd = fd

    def check(self):
        if (self._owner != os.getpid() or self._fd is None
                or _HELD.get(self._inode) is not self):
            raise Held("b0d_acquisition_ended")
        with self.fixture.directory(self.target.parent) as parent:
            current = os.stat(self.target.name, dir_fd=parent, follow_symlinks=False)
            flags = os.fstat(self._fd)
            if (not _valid(current, *self._spec) or identity(current) != identity(flags)
                    or not _legacy_sealed(self.fixture)):
                raise Held("b0d_lock_identity_unproved")


def _valid(info, uid, gid, mode):
    return (stat.S_ISREG(info.st_mode) and info.st_uid == uid and info.st_nlink == 1
            and info.st_gid == gid and stat.S_IMODE(info.st_mode) == mode)


def _valid_directory(info, uid, gid, mode):
    return (stat.S_ISDIR(info.st_mode) and info.st_uid == uid and info.st_gid == gid
            and stat.S_IMODE(info.st_mode) == mode)


def _legacy_sealed(fixture):
    try:
        with trusted_directory(fixture.root, fixture.legacy.parent, fixture.owner_uid) as parent:
            info = os.stat(fixture.legacy.name, dir_fd=parent, follow_symlinks=False)
            return _valid(info, fixture.owner_uid, fixture.owner_gid, 0)
    except (OSError, ValueError):
        return False


def require_no_pending_close(fixture):
    try:
        (fixture.root / "close-execution").lstat()
    except FileNotFoundError:
        return
    raise Held("interrupted_close")


@contextmanager
def acquire(fixture, *, scope, actor, mode, target=None, protocol=PROTOCOL, verifier=None):
    """One attempt. Borrow an existing token for nested use and never reopen its inode."""
    if (protocol != PROTOCOL or not _legacy_sealed(fixture)):
        raise Held("b0d_mixed_lock_protocol")
    if ((actor == "O" and os.geteuid() != fixture.owner_uid)
            or (actor == "S" and os.geteuid() != fixture.uid)):
        raise Held("b0d_lock_scope_unproved")
    if scope == "lifecycle" and target is None:
        if (actor, mode) not in {("O", "exclusive"), ("S", "shared"), ("H", "shared")}:
            raise Held("b0d_lock_scope_unproved")
        name = scope
    elif scope == "launch-barrier" and target is None and actor == "S" and mode in {"shared", "exclusive"}:
        name = scope
    elif scope == "use" and (actor, mode) in {("S", "shared"), ("S", "exclusive"), ("O", "exclusive")}:
        name = f"use-{component(target)}"
        if name not in _HOST_LOCKS:
            raise Held("b0d_lock_scope_unproved")
    elif scope in {".cutover", ".lease", "instance"} and actor == "S" and mode == "exclusive":
        name = f"{scope.lstrip('.')}-{component(target)}"
    else:
        raise Held("b0d_lock_scope_unproved")
    fixed = name in _HOST_LOCKS
    path = (fixture.locks if fixed else fixture.locks / "service") / name
    spec = ((fixture.owner_uid, fixture.gid, _HOST_LOCKS[name]) if fixed
            else (fixture.uid, fixture.gid, 0o600))
    with fixture.directory(path.parent) as parent:
        with _REGISTRY:
            held = _take(fixture, path, parent, actor, mode, scope, spec, fixed, verifier)
            held.subject = target
        try:
            held.check()
            yield held
        finally:
            with _REGISTRY:
                if held._owner == os.getpid():
                    del _HELD[held._inode]
                os.close(held._fd)
                held._fd = None


def _take(fixture, path, parent, actor, mode, scope, spec, fixed, verifier):
    try:
        visible = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
    except FileNotFoundError:
        if fixed:
            raise Held("b0d_lock_identity_unproved") from None
        visible = None
    if visible is not None and identity(visible) in _HELD:
        raise Held("b0d_nested_acquisition_requires_borrow")
    flags = os.O_RDONLY if mode == "shared" else os.O_RDWR
    if not fixed:
        flags |= os.O_CREAT
    fd = os.open(path.name, _OPEN | flags, 0o600, dir_fd=parent)
    try:
        if not _valid(os.fstat(fd), *spec):
            raise Held("b0d_lock_identity_unproved")
        operation = fcntl.LOCK_SH if mode == "shared" else fcntl.LOCK_EX
        try:
            fcntl.lockf(fd, operation | fcntl.LOCK_NB)
        except OSError as error:
            if error.errno not in (errno.EACCES, errno.EAGAIN):
                raise
            raise Held("b0d_lock_busy") from error
        held = Acquisition(fixture, path, actor, mode, scope, fd, spec, verifier)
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


def endpoint_key(path):
    path = Path(path)
    if not path.is_absolute() or ".." in path.parts:
        raise Held("b0d_lock_scope_unproved")
    return sha256(os.fsencode(path)).hexdigest()


def endpoint_matches(lifecycle, token, path, scope, *, legacy_root=None):
    token.check()
    if lifecycle.protocol == PROTOCOL:
        return (token.protocol == PROTOCOL and token.root == lifecycle.root
                and token.scope == scope and token.subject == endpoint_key(path)
                and token.target == lifecycle.fixture.locks / "service" /
                f"{scope.lstrip('.')}-{token.subject}")
    path = Path(path)
    return (token.protocol == legacy_lock.PROTOCOL
            and (legacy_root is None or token.root == legacy_root)
            and token.target == path.with_name(path.name + scope))


def observe_readiness(acquisition):
    """Read readiness beside the old seal through the held current lock."""
    if acquisition.protocol == legacy_lock.PROTOCOL:
        return legacy_lock.observe_readiness(acquisition)
    if acquisition.scope != "lifecycle":
        return legacy_lock.Readiness("unproved", reason="lifecycle acquisition required")
    namespace = acquisition.fixture
    try:
        with trusted_directory(namespace.root, namespace.legacy.parent, namespace.owner_uid) as fd:
            return legacy_lock.observe_readiness(_ReadinessScope(acquisition, fd))
    except (OSError, ValueError) as error:
        return legacy_lock.Readiness("unproved", reason=str(error))


class _ReadinessScope:
    """Provide just the locators and checks for the existing readiness reader."""

    def __init__(self, acquisition, parent):
        self.root = acquisition.root
        self.target = acquisition.fixture.legacy
        self._scope = acquisition.scope
        self._uid = acquisition._uid
        self._parent = parent
        self.check = acquisition.check
        self._verifier = (None if acquisition._verifier is None
                          else lambda _, marker: acquisition._verifier(acquisition, marker))
