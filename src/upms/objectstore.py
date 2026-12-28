"""The payload object store (D4 0.38 §8.2 steps 4–7, §3.2; initial default of §22).

A local directory store with put-if-absent and verified reads. It holds
ciphertext only: callers seal payloads under the unit's data key before
staging them (§15). Directories are mode 0700 and files 0600 (§3.2).

Every file operation is relative to the store's own directory descriptors and
refuses symbolic links, and a staged object is named by its run and unit, never
by a path the caller supplies (F-I2-10).

Lifecycle of one payload:

* ``stage``: write under a run-owned staging name, ``fsync`` the file and its
  directory, read the bytes back and verify their SHA-256.
* ``publish``: after the canonical commit, read the staged file, verify its
  size and digest, and write **those verified bytes** under the committed name
  with put-if-absent semantics (``O_EXCL``), ``fsync`` file and directory, then
  remove the staged name. A staged file changed after staging is refused, and
  a change after verification cannot reach the committed object (F-I2-09).
  Publishing an identical object again is a no-op; other bytes under a
  committed name are refused.
* ``get``: read a committed object and verify its digest; a missing or
  corrupted object raises ``ObjectUnavailable``, never returns other bytes.
* ``expire_staged``: remove staged objects whose run-owned expiry (1 h) has
  passed (§8.2 step 6).
* ``find_staged``: start-up recovery looks for a staged object by run, unit and
  digest to complete an interrupted publish (§8.2 step 7).
"""
from __future__ import annotations

import errno
import hashlib
import os
import re
import secrets
import stat
import time
from collections.abc import Iterable
from contextlib import contextmanager, nullcontext, suppress
from dataclasses import dataclass
from itertools import batched, groupby
from typing import Callable

from . import crypto, mount_io
from .instance_layout import OBJECT_ID as _ID, STAGED_OBJECT as _STAGED

STAGING_EXPIRY_SECONDS = 3600
_RESTORE_BATCH = 128
_NOFOLLOW = os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)


class ObjectUnavailable(Exception):
    """A committed object is missing or fails verification (reads as payload_unavailable)."""

    def __init__(self, name: str, reason: str) -> None:
        super().__init__(f"{name}: {reason}")
        self.name, self.reason = name, reason


class ObjectConflict(Exception):
    """Different bytes are already committed under this name."""


@dataclass(frozen=True)
class Staged:
    """A staged object, named by its run and unit within one store."""

    run_id: str
    unit: str
    expiry: int
    digest: str
    size: int

    @property
    def name(self) -> str:
        return f"{self.run_id}.{self.unit}.{self.expiry}"


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_all(fd: int, data: bytes) -> None:
    view = memoryview(data)
    while view:
        mount_io.checkpoint()
        n = os.write(fd, view)
        if n <= 0:
            raise OSError("write made no progress")
        view = view[n:]


def _names(directory: int) -> list[str]:
    """The names in a directory that threads share. ``os.listdir`` of its descriptor would share the reading position
    with their listings, and miss names (F-RP111-03)."""
    own = os.open(".", os.O_RDONLY | os.O_DIRECTORY, dir_fd=directory)
    try:
        return os.listdir(own)
    finally:
        os.close(own)


def _read_regular(dir_fd: int, name: str) -> bytes:
    """Read a regular file by name relative to ``dir_fd``, refusing links and other file types."""
    fd = os.open(name, os.O_RDONLY | _NOFOLLOW, dir_fd=dir_fd)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError(f"{name} is not a regular file")
        chunks = []
        while True:
            mount_io.checkpoint()
            b = os.read(fd, 1 << 20)
            if not b:
                break
            chunks.append(b)
        return b"".join(chunks)
    finally:
        os.close(fd)


def _check_ids(*values: str) -> None:
    for v in values:
        if not isinstance(v, str) or not _ID.fullmatch(v):
            raise ValueError("run and unit must be identifiers")


class ObjectStore:
    def __init__(self, root: str, clock=time.time) -> None:
        self.root = root
        self.clock = clock
        self._staging_floor = 0
        parent = os.path.dirname(os.path.abspath(root)) or "/"
        if not os.path.isdir(parent):
            # Only the root is created here, inside a provisioned, durable parent: ancestors
            # created recursively would need their own entries made durable (F-I6-02).
            raise FileNotFoundError(f"the object store's parent {parent} must already exist")
        for d in (root, os.path.join(root, "staging"), os.path.join(root, "objects")):
            try:
                os.mkdir(d, 0o700)
            except FileExistsError:
                pass
            info = os.stat(d, follow_symlinks=False)
            if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid():
                raise PermissionError("object-store directory must be owned by the service user")
            os.chmod(d, 0o700)
        # The store's own directory entries are durable before it accepts anything (F-I5-03):
        # the root's entry in its parent, and the staging and objects entries in the root. This
        # also repairs an earlier initialization whose synchronization failed.
        for d in (parent, root):
            fd = os.open(d, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        self._staging = os.open(os.path.join(root, "staging"), os.O_RDONLY | os.O_DIRECTORY | _NOFOLLOW)
        self._objects = os.open(os.path.join(root, "objects"), os.O_RDONLY | os.O_DIRECTORY | _NOFOLLOW)
        self.staging = os.path.join(root, "staging")
        self.objects = os.path.join(root, "objects")

    def custody_locator(self):
        """A mark on the pinned directory leaves the live namespace unchanged."""
        self.check_available()
        name = "user.upms.replica_custody"
        try:
            mark = os.getxattr(self._staging, name)
        except OSError as error:
            if error.errno != errno.ENODATA:
                raise
            try:
                os.setxattr(self._staging, name, secrets.token_hex(16).encode(), os.XATTR_CREATE)
            except OSError as raced:
                if raced.errno != errno.EEXIST:
                    raise
            mark = os.getxattr(self._staging, name)
        if not re.fullmatch(rb"[0-9a-f]{32}", mark):
            raise OSError("invalid replica custody mark")
        os.fsync(self._staging)
        self.check_available()
        return [mark.decode(), *(os.fstat(fd).st_ino for fd in (self._staging, self._objects))]

    def check_available(self, unit=None, shard=None) -> None:
        bindings = [(self.staging, self._staging), (self.objects, self._objects)]
        if shard is not None:
            bindings.append((os.path.join(self.objects, unit[:2]), shard))
        for path, fd in bindings:
            mount_io.checkpoint()
            if not os.path.samestat(os.stat(path, follow_symlinks=False), os.fstat(fd)):
                raise OSError("the bound object store has changed")
        mount_io.checkpoint()

    @contextmanager
    def _bound(self, unit, shard, admit):
        with admit():
            self.check_available(unit, shard)
            yield

    def close(self) -> None:
        os.close(self._staging)
        os.close(self._objects)

    def _shard(self, unit: str, create: bool, *, sync_parent=True) -> int | None:
        name = unit[:2]
        try:
            fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | _NOFOLLOW, dir_fd=self._objects)
        except FileNotFoundError:
            if not create:
                return None
            try:
                os.mkdir(name, 0o700, dir_fd=self._objects)
            except FileExistsError:
                pass
            fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | _NOFOLLOW, dir_fd=self._objects)
        if create and sync_parent:
            # The shard's own name must be durable before anything is published in it; a shard
            # found existing may be one whose parent synchronization failed (F-I4-04).
            os.fsync(self._objects)
        return fd

    def _committed_path(self, unit: str) -> str:
        """For tests and diagnostics only."""
        _check_ids(unit)
        return os.path.join(self.objects, unit[:2], unit)

    # ---------------------------------------------------------------- staging

    def stage(self, run_id: str, unit: str, ciphertext: bytes) -> Staged:
        _check_ids(run_id, unit)
        self.check_available()
        expiry = int(self.staging_time()) + STAGING_EXPIRY_SECONDS
        while True:
            st = Staged(run_id, unit, expiry, _digest(ciphertext), len(ciphertext))
            try:
                mount_io.checkpoint()
                fd = os.open(st.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW,
                                           0o600, dir_fd=self._staging)
                break
            except FileExistsError:
                expiry += 1             # the copy of the same second may be one that cannot be read (F-B33-05)
        try:
            try:
                try:
                    crypto.admit()                  # the last wait before the write is over (D4 §15)
                except crypto.LeaseEnded:
                    os.unlink(st.name, dir_fd=self._staging)
                    raise
                mount_io.checkpoint()
                _write_all(fd, ciphertext)
                mount_io.checkpoint()
                os.fsync(fd)
            finally:
                os.close(fd)
            mount_io.checkpoint()
            os.fsync(self._staging)
            if _digest(_read_regular(self._staging, st.name)) != st.digest:     # read back and verify
                os.unlink(st.name, dir_fd=self._staging)
                raise OSError(f"staged object {st.name} failed read-back verification")
            self.check_available()
        except mount_io.Unavailable:
            with suppress(FileNotFoundError):
                os.unlink(st.name, dir_fd=self._staging)
            raise
        return st

    def find_staged(self, run_id: str, unit: str, digest: str) -> Staged | None:
        """``None`` only if no such object is there. One that cannot be read raises, unless another is good: it is
        not lost, and the look can be repeated (F-B29-04)."""
        _check_ids(run_id, unit)
        unread = None
        mount_io.checkpoint()
        for name in _names(self._staging):
            mount_io.checkpoint()
            m = _STAGED.fullmatch(name)
            if m and m["run"] == run_id and m["unit"] == unit:
                try:
                    data = _read_regular(self._staging, name)
                except FileNotFoundError:
                    continue
                except OSError as error:
                    unread = error
                    continue
                if _digest(data) == digest:
                    return Staged(run_id, unit, int(m["expiry"]), digest, len(data))
        if unread is not None:
            raise unread
        return None

    def read_staged(self, staged: Staged) -> bytes:
        _check_ids(staged.run_id, staged.unit)
        data = _read_regular(self._staging, staged.name)
        if len(data) != staged.size or _digest(data) != staged.digest:
            raise ObjectUnavailable(staged.unit, "staged_object_changed")
        return data

    def sync_staged(self, staged: Staged) -> None:
        mount_io.checkpoint()
        fd = os.open(staged.name, os.O_RDONLY | _NOFOLLOW, dir_fd=self._staging)
        try:
            self.read_staged(staged)
            mount_io.checkpoint()
            os.fsync(fd)
        finally:
            os.close(fd)
        mount_io.checkpoint()
        os.fsync(self._staging)
        self.check_available()

    def has_staged(self, units: set[str]) -> bool:
        return any(match["unit"] in units for name in _names(self._staging)
                   if (match := _STAGED.fullmatch(name)))

    def require_staged(self, staged: Staged) -> None:
        """An unpublished unit cannot commit after its staging name has expired."""
        self.check_available()
        if staged.expiry <= self.staging_time():
            raise ObjectUnavailable(staged.unit, "staged_expired")
        try:
            info = os.stat(staged.name, dir_fd=self._staging, follow_symlinks=False)
        except FileNotFoundError:
            raise ObjectUnavailable(staged.unit, "staged_missing") from None
        if not stat.S_ISREG(info.st_mode):
            raise ObjectUnavailable(staged.unit, "staged_object_changed")

    def staging_time(self):
        return max(self.clock(), self._staging_floor)

    def staging_cutoff(self):
        # Expiry runs off-lock. A backward clock step cannot allow a later
        # commit to name an object already selected by that sweep.
        self._staging_floor = self.staging_time()
        return self._staging_floor

    def expire_staged(self, protected: Callable[[str, str], bool] | None = None, *, cutoff=None) -> list[str]:
        """Remove staged objects past their run-owned expiry, and publication temporaries older
        than that expiry (left by attempts that crashed)."""
        now, removed = self.clock() if cutoff is None else cutoff, []
        for name in _names(self._staging):
            m = _STAGED.fullmatch(name)
            if m and int(m["expiry"]) <= now:
                if protected is not None and protected(m["run"], m["unit"]):
                    continue
                try:
                    mount_io.checkpoint()
                    os.unlink(name, dir_fd=self._staging)
                except FileNotFoundError:
                    continue                    # an overlapping publisher consumed it
                removed.append(name)
        if removed:
            os.fsync(self._staging)
        for shard_name in _names(self._objects):
            mount_io.checkpoint()
            shard = os.open(shard_name, os.O_RDONLY | os.O_DIRECTORY | _NOFOLLOW, dir_fd=self._objects)
            try:
                changed = False
                for name in os.listdir(shard):
                    mount_io.checkpoint()
                    if not name.startswith(".tmp."):
                        continue
                    try:
                        if os.stat(name, dir_fd=shard, follow_symlinks=False).st_mtime + STAGING_EXPIRY_SECONDS > now:
                            continue
                        mount_io.checkpoint()
                        os.unlink(name, dir_fd=shard)
                    except FileNotFoundError:
                        continue
                    removed.append(f"{shard_name}/{name}")
                    changed = True
                if changed:
                    os.fsync(shard)
            finally:
                os.close(shard)
        return removed

    # ---------------------------------------------------------------- committed objects

    def restore_payloads(self, refs: Iterable[tuple[str, str, str]],
                         read: Callable[[str, str], bytes]) -> int:
        """Load sealed archive payloads in shard order into an exclusive, non-serving store.

        A durability error aborts the caller's stage. A new restore after that error uses a fresh stage.
        """
        def shard_of(ref):
            unit, _, run = ref
            _check_ids(unit, run)
            return unit[:2]

        count = 0
        self.check_available()
        for prefix, shard_refs in groupby(refs, key=shard_of):
            shard = self._shard(prefix, create=True, sync_parent=False)
            try:
                self.check_available(prefix, shard)
                # Establish the shard binding even if an earlier attempt left it behind.
                os.fsync(self._objects)
                for batch in batched(shard_refs, _RESTORE_BATCH):
                    for unit, digest, _ in batch:
                        self._restore_payload(shard, unit, digest, read(unit, digest))
                    os.fsync(shard)
                    for unit, digest, _ in batch:
                        if _digest(_read_regular(shard, unit)) != digest:
                            raise ObjectUnavailable(unit, "digest_mismatch")
                    self.check_available(prefix, shard)
                    count += len(batch)
            finally:
                os.close(shard)
        return count

    def _restore_payload(self, shard: int, unit: str, digest: str, data: bytes) -> None:
        temp = f".tmp.{unit}.restore"
        # The stage has a single owner. Discard an interrupted temp, and write a fresh inode
        # from the archive so an earlier writeback failure can never be credited on retry.
        with suppress(FileNotFoundError):
            os.unlink(temp, dir_fd=shard)
        fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o600, dir_fd=shard)
        try:
            try:
                crypto.admit()
                _write_all(fd, data)
                os.fsync(fd)
            finally:
                os.close(fd)
            if _digest(_read_regular(shard, temp)) != digest:
                raise ObjectUnavailable(unit, "digest_mismatch")
            with suppress(FileNotFoundError):
                if _digest(_read_regular(shard, unit)) != digest:
                    raise ObjectConflict(unit)
            self.check_available(unit, shard)
            crypto.admit()
            os.replace(temp, unit, src_dir_fd=shard, dst_dir_fd=shard)
        finally:
            with suppress(FileNotFoundError):
                os.unlink(temp, dir_fd=shard)

    def publish(self, staged: Staged, *, admit=nullcontext) -> None:
        """Publish the verified staged bytes under the committed name (F-I2-09, F-I3-02). A retry that finds
        the committed object establishes its durability before returning."""
        if not isinstance(staged, Staged) or _STAGED.fullmatch(staged.name) is None:
            raise ValueError("not a staged object of this store")
        _check_ids(staged.run_id, staged.unit)
        try:
            data = _read_regular(self._staging, staged.name)
        except FileNotFoundError:
            # The staged name is gone: an earlier publish completed, or the object is lost.
            self.make_durable(staged.unit, staged.digest, admit=admit)
            return
        if len(data) != staged.size or _digest(data) != staged.digest:
            raise ObjectUnavailable(staged.unit, "staged_object_changed")
        self.put(staged.unit, staged.digest, data, admit=admit, consume=staged.name)

    def put(self, unit: str, digest: str, data: bytes, *, repair=False, admit=nullcontext,
            consume=None, discard_stages=False) -> None:
        """Give the bytes the committed name, unless a matching object has it.

        The bytes are written to a temporary file in the shard and made durable,
        then linked to the committed name, which fails if the name exists (an
        atomic put-if-absent); a crash or error mid-write leaves only the temporary
        file, never a partial object under the committed name.

        ``admit`` is entered for each step that gives the bytes a name, and for nothing else. It holds
        what excludes a deletion and refuses a text that is not wanted any more. So no read or write waits
        inside it, and a purge finds every name that the text has or will have (F-P42R-01).
        """
        _check_ids(unit)
        if consume is not None:
            staged = _STAGED.fullmatch(consume)
            if staged is None or staged["unit"] != unit:
                raise ValueError("not a staging name for this unit")
        if _digest(data) != digest:
            raise ObjectUnavailable(unit, "digest_mismatch")
        mount_io.checkpoint()
        shard = self._shard(unit, create=True)
        installed = False
        try:
            # Each attempt owns its temporary file (F-I9-01): a unique name, never another
            # attempt's, and the link names only the file this attempt wrote and synchronized.
            tmp = f".tmp.{unit}.{secrets.token_hex(8)}"
            with self._bound(unit, shard, admit):
                fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o600, dir_fd=shard)
            try:
                try:
                    mount_io.checkpoint()
                    _write_all(fd, data)                           # the verified bytes, not the file
                    os.fsync(fd)
                finally:
                    os.close(fd)
                try:
                    with self._bound(unit, shard, admit):
                        crypto.admit()          # what follows only finishes the publication (D4 §15)
                        mount_io.checkpoint()
                        os.link(tmp, unit, src_dir_fd=shard, dst_dir_fd=shard, follow_symlinks=False)
                        installed = True
                        mount_io.checkpoint()
                        installed = False       # the final name arrived in time
                except FileExistsError:
                    try:
                        self._check_existing(shard, unit, digest)
                    except (ObjectConflict, OSError):       # other bytes, or none that can be read (F-B33-05)
                        if not repair:
                            raise
                        # Readers see either the old object or the fsynced replacement.
                        with self._bound(unit, shard, admit):
                            crypto.admit()
                            mount_io.checkpoint()
                            os.replace(tmp, unit, src_dir_fd=shard, dst_dir_fd=shard)
                            installed = True
                            mount_io.checkpoint()
                            installed = False
            finally:
                try:
                    os.unlink(tmp, dir_fd=shard)
                except FileNotFoundError:
                    pass
            self._durable_binding(unit, shard, admit, consume=consume, discard_stages=discard_stages)
        except mount_io.Unavailable:
            if installed:
                # No later operation can use this lane while the timed-out install is being undone.
                with suppress(FileNotFoundError):
                    os.unlink(unit, dir_fd=shard)
                os.fsync(shard)
            raise
        finally:
            os.close(shard)

    def _check_existing(self, shard: int, unit: str, digest: str) -> None:
        """The committed object must hold these bytes; then its durability is established."""
        try:
            fd = os.open(unit, os.O_RDONLY | _NOFOLLOW, dir_fd=shard)
        except FileNotFoundError:
            raise ObjectUnavailable(unit, "staged_missing") from None
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ObjectConflict(unit)
            chunks = []
            while True:
                mount_io.checkpoint()
                b = os.read(fd, 1 << 20)
                if not b:
                    break
                chunks.append(b)
            if _digest(b"".join(chunks)) != digest:
                raise ObjectConflict(unit)
            os.fsync(fd)
        finally:
            os.close(fd)

    def _durable_binding(self, unit, shard, admit, *, consume=None, discard_stages=False):
        mount_io.checkpoint()
        os.fsync(shard)
        mount_io.checkpoint()
        os.fsync(self._objects)
        with self._bound(unit, shard, admit):
            if consume is not None:
                try:
                    os.unlink(consume, dir_fd=self._staging)
                except FileNotFoundError:
                    pass
        if consume is not None:
            os.fsync(self._staging)
        if discard_stages:
            self.remove_staged({unit})
        if consume is not None or discard_stages:
            with self._bound(unit, shard, admit):
                pass

    def make_durable(self, unit: str, digest: str, *, admit=nullcontext) -> None:
        """Establish that a committed object holding ``digest`` is durable: the file, its shard
        directory and the objects directory are synchronized (F-I4-04). A readable object is
        not enough after an uncertain publish."""
        _check_ids(unit)
        self.check_available()
        shard = self._shard(unit, create=False)
        if shard is None:
            raise ObjectUnavailable(unit, "missing")
        try:
            self._check_existing(shard, unit, digest)
            self._durable_binding(unit, shard, admit)
        finally:
            os.close(shard)

    def get(self, unit: str, digest: str) -> bytes:
        _check_ids(unit)
        self.check_available()
        shard = self._shard(unit, create=False)
        if shard is None:
            raise ObjectUnavailable(unit, "missing")
        try:
            data = _read_regular(shard, unit)
            self.check_available(unit, shard)
        except FileNotFoundError:
            raise ObjectUnavailable(unit, "missing") from None
        finally:
            os.close(shard)
        if _digest(data) != digest:
            raise ObjectUnavailable(unit, "digest_mismatch")
        return data

    def recovery_inventory(self) -> set[str]:
        """List committed units in a frozen store without repairing its files.

        An interrupted publication or unrecognized entry leaves custody
        unresolved. The maintenance owner must exclude writers for the scan.
        """
        root = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY | _NOFOLLOW)
        try:
            if set(os.listdir(root)) != {"objects", "staging"}:
                raise ObjectUnavailable("objects", "unknown_store_entry")
            for name, fd in (("objects", self._objects), ("staging", self._staging)):
                if not os.path.samestat(os.stat(name, dir_fd=root, follow_symlinks=False), os.fstat(fd)):
                    raise ObjectUnavailable("objects", "store_changed")
        finally:
            os.close(root)
        if _names(self._staging):
            raise ObjectUnavailable("staging", "unfinished_publication")
        units = set()
        for shard_name in _names(self._objects):
            if re.fullmatch(r"[a-z2-7]{2}", shard_name) is None:
                raise ObjectUnavailable("objects", "unknown_store_entry")
            shard = os.open(shard_name, os.O_RDONLY | os.O_DIRECTORY | _NOFOLLOW, dir_fd=self._objects)
            try:
                for unit in os.listdir(shard):
                    info = os.stat(unit, dir_fd=shard, follow_symlinks=False)
                    if (_ID.fullmatch(unit) is None or unit[:2] != shard_name
                            or not stat.S_ISREG(info.st_mode)):
                        raise ObjectUnavailable("objects", "unknown_store_entry")
                    units.add(unit)
            finally:
                os.close(shard)
        return units

    def exists(self, unit: str) -> bool:
        _check_ids(unit)
        return os.path.exists(self._committed_path(unit))

    def remove_staged(self, units: set[str], *, admit=nullcontext) -> None:
        """Remove every staged name of the purged units, including unexpired copies."""
        self.check_available()
        for name in _names(self._staging):
            match = _STAGED.fullmatch(name)
            if match and match["unit"] in units:
                try:
                    with admit():
                        mount_io.checkpoint()
                        os.unlink(name, dir_fd=self._staging)
                except FileNotFoundError:
                    pass
        os.fsync(self._staging)
        if self.has_staged(units):
            raise OSError("purged payload staging remains")
        self.check_available()

    @staticmethod
    def _publication_temps(shard, unit):
        return [name for name in os.listdir(shard) if name.startswith(f".tmp.{unit}.")]

    @staticmethod
    def _has_committed(shard, unit):
        try:
            os.stat(unit, dir_fd=shard, follow_symlinks=False)
        except FileNotFoundError:
            return False
        return True

    def has_copy(self, units: set[str], *, durable=False) -> bool:
        """Check committed objects, run staging and interrupted publication files."""
        self.check_available()
        if self.has_staged(units):
            return True
        if durable and units:
            mount_io.checkpoint()
            os.fsync(self._staging)
        for unit in units:
            mount_io.checkpoint()
            _check_ids(unit)
            shard = self._shard(unit, create=False)
            if shard is not None:
                try:
                    if self._has_committed(shard, unit) or self._publication_temps(shard, unit):
                        return True
                    if durable:
                        mount_io.checkpoint()
                        os.fsync(shard)
                    self.check_available(unit, shard)
                finally:
                    os.close(shard)
        if durable and units:
            mount_io.checkpoint()
            os.fsync(self._objects)
        self.check_available()
        return False

    def purge(self, units: set[str], *, admit=nullcontext) -> None:
        """Remove one batch and verify its exit under the caller's purge exclusion."""
        self.check_available()
        by_shard: dict[str, set[str]] = {}
        for unit in units:
            _check_ids(unit)
            by_shard.setdefault(unit[:2], set()).add(unit)
        self.remove_staged(units, admit=admit)

        missing_shard = False
        for refs in by_shard.values():
            unit = next(iter(refs))
            shard = self._shard(unit, create=False)
            if shard is None:
                missing_shard = True
                continue

            def belongs(name):
                if name.startswith(".tmp."):
                    unit, dot, _ = name[5:].partition(".")
                    return bool(dot) and unit in refs
                return name in refs

            try:
                self.check_available(unit, shard)
                for name in os.listdir(shard):
                    if belongs(name):
                        try:
                            with admit():
                                mount_io.checkpoint()
                                os.unlink(name, dir_fd=shard)
                        except FileNotFoundError:
                            pass
                os.fsync(shard)
                if any(belongs(name) for name in os.listdir(shard)):
                    raise OSError("purged payload publication remains")
                self.check_available(unit, shard)
            finally:
                os.close(shard)
        if missing_shard:
            os.fsync(self._objects)
        self.check_available()

    def remove(self, unit: str) -> bool:
        """Remove a committed object and its publication temporaries under purge exclusion."""
        _check_ids(unit)
        shard = self._shard(unit, create=False)
        if shard is None:
            os.fsync(self._objects)
            return False
        try:
            existed = self._has_committed(shard, unit)
            for name in [unit, *self._publication_temps(shard, unit)]:
                try:
                    os.unlink(name, dir_fd=shard)
                except FileNotFoundError:
                    pass
            os.fsync(shard)
            if self._has_committed(shard, unit) or self._publication_temps(shard, unit):
                raise OSError("purged payload publication remains")
            return existed
        finally:
            os.close(shard)
