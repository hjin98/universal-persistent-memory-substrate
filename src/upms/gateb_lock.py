"""Revision 7 flock protocol and acquisition-scoped Gate B observations."""

from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
import fcntl
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat
from types import MappingProxyType
import uuid

PROTOCOL = "upms-flock-v7"
_DIRECTORY = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
_FILE = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
ROLES = ("instance", "verify", "decompress", "diag")
OWNER_PUBLICATION = "publication.json"


class LockUnavailable(ValueError):
    pass


def _identity(info):
    return info.st_dev, info.st_ino


@contextmanager
def trusted_directory(root, path, uid):
    """Walk from the configured trust root using directory descriptors."""
    owners = (uid,) if isinstance(uid, int) else uid
    parts = path.relative_to(root).parts
    if ".." in parts:
        raise LockUnavailable("unsafe directory locator")
    with ExitStack() as held:
        fd = os.open(root, _DIRECTORY)
        held.callback(os.close, fd)
        for part in (None, *parts):
            if part is not None:
                fd = os.open(part, _DIRECTORY, dir_fd=fd)
                held.callback(os.close, fd)
            info = os.fstat(fd)
            if info.st_uid not in owners or info.st_mode & 0o022:
                raise LockUnavailable("untrusted lifecycle lock directory")
        yield fd


def _content_version(info):
    return info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _checked_file(info, uid, mode, gid=None):
    return (stat.S_ISREG(info.st_mode) and info.st_uid == uid and info.st_nlink == 1
            and (gid is None or info.st_gid == gid) and stat.S_IMODE(info.st_mode) == mode)


class _Acquisition:
    protocol = PROTOCOL

    def __init__(self, root, target, actor, mode, uid, fd, parent, file_mode, verifier, scope):
        self.root = root
        self.target = target
        self.actor = actor
        self.mode = mode
        self.identity = uuid.uuid4().hex
        self._uid = uid
        self._fd = fd
        self._parent = parent
        self._file_mode = file_mode
        self._verifier = verifier
        self._scope = scope

    def check(self):
        if self._fd is None:
            raise LockUnavailable("acquisition ended")
        info = os.fstat(self._fd)
        with trusted_directory(self.root, self.target.parent, self._uid) as parent:
            visible = os.stat(self.target.name, dir_fd=parent, follow_symlinks=False)
            if (_identity(os.fstat(parent)) != _identity(os.fstat(self._parent))
                    or _identity(info) != _identity(visible)):
                raise LockUnavailable("lock changed while acquired")
        if not _checked_file(info, self._uid, self._file_mode):
            raise LockUnavailable("untrusted lifecycle lock" if self._scope == "lifecycle"
                                  else "untrusted endpoint lock")

    def _legacy_child_fd(self):
        """Pass the revision 7 lock to a legacy child that already requires it."""
        self.check()
        return self._fd


@contextmanager
def acquire(root, target=None, *, actor="H", mode="shared", scope="lifecycle",
            protocol=PROTOCOL, blocking=True, verifier=None, fixture=False):
    """Acquire an existing protocol lock, or use its original actor's create path."""
    root = Path(root)
    if protocol != PROTOCOL:
        raise LockUnavailable("mixed lifecycle lock protocol")
    if fixture and (root == Path("/") or not root.is_absolute()):
        raise LockUnavailable("invalid fixture root")
    uid = os.geteuid() if fixture or scope != "lifecycle" else 0
    if scope == "lifecycle":
        if (actor, mode) not in {("O", "exclusive"), ("S", "shared"), ("H", "shared")}:
            raise LockUnavailable("invalid lifecycle actor or mode")
        lock = root / "run/upms-luks/lifecycle.lock"
        if actor == "O":
            with trusted_directory(root, lock.parent.parent, uid) as parent:
                try:
                    os.mkdir(lock.parent.name, 0o755, dir_fd=parent)
                except FileExistsError:
                    pass
        flags, file_mode = _FILE | (os.O_CREAT if actor == "O" else 0), 0o644
    elif scope in (".cutover", ".lease") and mode == "exclusive" and target is not None:
        endpoint = Path(target)
        lock = endpoint.with_name(endpoint.name + scope)
        endpoint.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
        flags, file_mode = _FILE | os.O_RDWR | os.O_CREAT, 0o600
    else:
        raise LockUnavailable("unknown lock scope")
    if not lock.is_relative_to(root) or ".." in lock.parts:
        raise LockUnavailable("lock outside configured root")
    with trusted_directory(root, lock.parent, uid) as parent:
        if scope != "lifecycle" and stat.S_IMODE(os.fstat(parent).st_mode) != 0o700:
            raise LockUnavailable("untrusted endpoint directory")
        fd = os.open(lock.name, flags, file_mode, dir_fd=parent)
        try:
            if not _checked_file(os.fstat(fd), uid, file_mode):
                raise LockUnavailable("untrusted lifecycle lock" if scope == "lifecycle"
                                      else "untrusted endpoint lock")
            operation = fcntl.LOCK_EX if mode == "exclusive" else fcntl.LOCK_SH
            fcntl.flock(fd, operation | (0 if blocking else fcntl.LOCK_NB))
            acquisition = _Acquisition(root, lock, actor, mode, uid, fd, parent, file_mode, verifier, scope)
            acquisition.check()
            yield acquisition
        finally:
            if "acquisition" in locals():
                acquisition._fd = None
            # Close rather than LOCK_UN. A revision 7 child may still hold the same description.
            os.close(fd)


def read_owner_file(acquisition, path, *, mode=0o644, group=None, limit=None):
    uid = acquisition._uid
    return _read_scoped_file(acquisition, path, (uid,),
                             lambda info: _checked_file(info, uid, mode, group),
                             "expected a world-readable root-owned regular file"
                             if mode == 0o644 else "untrusted owner file", limit=limit)


def check_owner_publication(acquisition, directory):
    """Require absence without reading or trusting an O-private journal."""
    if acquisition._scope != "lifecycle":
        raise LockUnavailable("lifecycle acquisition required")
    acquisition.check()
    with trusted_directory(acquisition.root, directory, acquisition._uid) as parent:
        try:
            os.stat(OWNER_PUBLICATION, dir_fd=parent, follow_symlinks=False)
        except FileNotFoundError:
            pass
        else:
            raise LockUnavailable("held: owner publication unresolved")
    acquisition.check()


def read_supervisor_file(acquisition, path, uid):
    """Read the externally provisioned ledger slot under lifecycle exclusion."""
    if acquisition._scope != "lifecycle" or acquisition.actor != "O":
        raise LockUnavailable("owner lifecycle acquisition required")
    owners = (acquisition._uid, uid)

    def valid(info):
        return (stat.S_ISREG(info.st_mode) and info.st_uid in owners
                and info.st_nlink == 1 and not info.st_mode & 0o022)

    return _read_scoped_file(acquisition, path, owners, valid, "untrusted external ledger document")


def _read_scoped_file(acquisition, path, owners, valid, error, *, limit=None):
    acquisition.check()
    path = Path(path)
    with trusted_directory(acquisition.root, path.parent, owners) as parent:
        if limit is not None and not stat.S_ISREG(os.stat(path.name, dir_fd=parent, follow_symlinks=False).st_mode):
            raise LockUnavailable(f"{path.name}: {error}")
        with os.fdopen(os.open(path.name, _FILE, dir_fd=parent), "rb") as stream:
            before = os.fstat(stream.fileno())
            if not valid(before):
                raise LockUnavailable(f"{path.name}: {error}")
            raw = stream.read() if limit is None else stream.read(limit + 1)
            if limit is not None and len(raw) > limit:
                raise LockUnavailable(f"{path.name}: oversized owner file")
            after = os.fstat(stream.fileno())
        with trusted_directory(acquisition.root, path.parent, owners) as fresh:
            visible = os.stat(path.name, dir_fd=fresh, follow_symlinks=False)
            if (_identity(os.fstat(parent)) != _identity(os.fstat(fresh))
                    or _identity(before) != _identity(visible)
                    or _content_version(before) != _content_version(after)
                    or _content_version(after) != _content_version(visible)):
                raise LockUnavailable(f"{path.name}: unstable file")
    acquisition.check()
    return raw


def read_gate_b_switch(acquisition):
    if acquisition._scope != "lifecycle":
        return False
    path = acquisition.root / "etc/upms-luks.d/gate-b-enable"
    try:
        gid = os.getegid() if acquisition.root != Path("/") and acquisition._uid else 0
        return read_owner_file(acquisition, path, group=gid) == b"enabled\n"
    except (OSError, ValueError):
        return False


@dataclass(frozen=True)
class Readiness:
    status: str
    _projection: tuple | None = None
    observations: tuple = ()
    reason: str = ""

    @property
    def projection(self):
        if self.status == "unproved":
            raise LockUnavailable("held: readiness unproved: " + self.reason)
        return self._projection


def readiness_bytes(boot, generations):
    return (boot + "\n" + "".join(f"{name} {number} {fs}\n"
                                   for name, number, fs in generations)).encode("ascii")


def observe_readiness(acquisition):
    """Use a held lifecycle acquisition and its physical readiness verifier."""
    try:
        if acquisition._scope != "lifecycle":
            raise LockUnavailable("lifecycle acquisition required")
        acquisition.check()
        path = acquisition.target.with_name("ready")
        try:
            marker = read_owner_file(acquisition, path, limit=1024)
        except FileNotFoundError:
            with trusted_directory(acquisition.root, path.parent, acquisition._uid) as parent:
                if _identity(os.fstat(parent)) != _identity(os.fstat(acquisition._parent)):
                    raise LockUnavailable("readiness parent changed")
                try:
                    os.stat(path.name, dir_fd=parent, follow_symlinks=False)
                except FileNotFoundError:
                    acquisition.check()
                    return Readiness("absent")
            raise LockUnavailable("readiness appeared during observation")
        if acquisition._verifier is None:
            raise LockUnavailable("physical readiness verifier required")
        boot, rows, observations = acquisition._verifier(acquisition, marker)
        if tuple(name for name, _, _ in rows) != ROLES:
            raise LockUnavailable("ready: incomplete generation projection")
        if read_owner_file(acquisition, path, limit=1024) != marker:
            raise LockUnavailable("ready: publication changed during observation")
        projection = boot, tuple(("scratch:" + name, number) for name, number, _ in rows[1:])
        return Readiness("current", projection, tuple(observations))
    except (OSError, RuntimeError, ValueError) as error:
        return Readiness("unproved", reason=str(error))


def directory_object_id(filesystem, protection, protection_identity, inode,
                        inode_generation, system_identifier):
    raw = json.dumps(["upms-directory-object-v1", filesystem, protection,
                      protection_identity, inode, inode_generation, system_identifier],
                     ensure_ascii=True, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(raw).hexdigest()


class _DescriptorSession:
    def __init__(self, acquisition, pins, verify):
        self._identity = secrets.randbits(256) + 1
        self._scope = (acquisition.root, acquisition.target)
        self._pins = MappingProxyType(pins)
        self._verify = verify
        self._pid = os.getpid()
        self._valid = True

    @property
    def pins(self):
        """Read-only role to (path relative to the acquisition root, fd) mapping."""
        return self._pins

    def revalidate(self, acquisition):
        if not self._valid:
            raise LockUnavailable("descriptor session ended")
        try:
            if (os.getpid() != self._pid or acquisition._scope != "lifecycle"
                    or (acquisition.root, acquisition.target) != self._scope):
                raise LockUnavailable("descriptor session scope changed")
            acquisition.check()
            for role, (path, fd) in self._pins.items():
                with ExitStack() as observed:
                    visible = os.open(acquisition.root, _DIRECTORY)
                    observed.callback(os.close, visible)
                    for part in path.parts:
                        visible = os.open(part, _DIRECTORY, dir_fd=visible)
                        observed.callback(os.close, visible)
                    same = os.path.samestat(os.fstat(visible), os.fstat(fd))
                if not same or not self._verify(acquisition, role, fd):
                    raise LockUnavailable("directory path no longer resolves to its pin")
            acquisition.check()
        except BaseException:
            self._valid = False
            raise
        return self._identity


@contextmanager
def descriptor_session(acquisition, pins, verify):
    """Hold role -> (absolute configured path, fd) pins across reacquisition.

    The helper checks path identity. Verify supplies the remaining §B2.2
    topology checks on each pinned descriptor under the acquisition.
    """
    with ExitStack() as held:
        duplicates = {}
        for role, (path, fd) in pins.items():
            path = Path(path).relative_to(acquisition.root)
            if not path.parts or ".." in path.parts:
                raise LockUnavailable("unsafe descriptor pin locator")
            duplicate = os.dup(fd)
            held.callback(os.close, duplicate)
            duplicates[role] = path, duplicate
        if not duplicates:
            raise LockUnavailable("descriptor session requires pins")
        session = _DescriptorSession(acquisition, duplicates, verify)
        session.revalidate(acquisition)
        try:
            yield session
        finally:
            session._valid = False
