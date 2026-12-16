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

import hashlib
import os
import re
import secrets
import stat
import time
from dataclasses import dataclass
from typing import Callable

STAGING_EXPIRY_SECONDS = 3600
_ID = re.compile(r"^[a-z2-7]{26}$")
_STAGED = re.compile(r"^(?P<run>[a-z2-7]{26})\.(?P<unit>[a-z2-7]{26})\.(?P<expiry>\d+)$")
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
        n = os.write(fd, view)
        if n <= 0:
            raise OSError("write made no progress")
        view = view[n:]


def _read_regular(dir_fd: int, name: str) -> bytes:
    """Read a regular file by name relative to ``dir_fd``, refusing links and other file types."""
    fd = os.open(name, os.O_RDONLY | _NOFOLLOW, dir_fd=dir_fd)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError(f"{name} is not a regular file")
        chunks = []
        while True:
            b = os.read(fd, 1 << 20)
            if not b:
                break
            chunks.append(b)
        return b"".join(chunks)
    finally:
        os.close(fd)


def new_run_placeholder() -> str:
    """A syntactically valid run identifier for checks that do not name a staged object."""
    return "a" * 26


def _check_ids(*values: str) -> None:
    for v in values:
        if not isinstance(v, str) or not _ID.fullmatch(v):
            raise ValueError("run and unit must be identifiers")


class ObjectStore:
    def __init__(self, root: str, clock=time.time) -> None:
        self.root = root
        self.clock = clock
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

    def check_available(self) -> None:
        for path, fd in ((self.staging, self._staging), (self.objects, self._objects)):
            if not os.path.samestat(os.stat(path, follow_symlinks=False), os.fstat(fd)):
                raise OSError("the bound object store has changed")

    def close(self) -> None:
        os.close(self._staging)
        os.close(self._objects)

    def _shard(self, unit: str, create: bool) -> int | None:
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
        if create:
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
        st = Staged(run_id, unit, int(self.clock()) + STAGING_EXPIRY_SECONDS,
                    _digest(ciphertext), len(ciphertext))
        fd = os.open(st.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o600,
                     dir_fd=self._staging)
        try:
            _write_all(fd, ciphertext)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.fsync(self._staging)
        if _digest(_read_regular(self._staging, st.name)) != st.digest:     # read back and verify
            os.unlink(st.name, dir_fd=self._staging)
            raise OSError(f"staged object {st.name} failed read-back verification")
        return st

    def find_staged(self, run_id: str, unit: str, digest: str) -> Staged | None:
        _check_ids(run_id, unit)
        for name in os.listdir(self._staging):
            m = _STAGED.fullmatch(name)
            if m and m["run"] == run_id and m["unit"] == unit:
                try:
                    data = _read_regular(self._staging, name)
                except OSError:
                    continue
                if _digest(data) == digest:
                    return Staged(run_id, unit, int(m["expiry"]), digest, len(data))
        return None

    def read_staged(self, staged: Staged) -> bytes:
        _check_ids(staged.run_id, staged.unit)
        data = _read_regular(self._staging, staged.name)
        if len(data) != staged.size or _digest(data) != staged.digest:
            raise ObjectUnavailable(staged.unit, "staged_object_changed")
        return data

    def sync_staged(self, staged: Staged) -> None:
        fd = os.open(staged.name, os.O_RDONLY | _NOFOLLOW, dir_fd=self._staging)
        try:
            self.read_staged(staged)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.fsync(self._staging)

    def has_staged(self, units: set[str]) -> bool:
        return any(match["unit"] in units for name in os.listdir(self._staging)
                   if (match := _STAGED.fullmatch(name)))

    def require_staged(self, staged: Staged) -> None:
        """An unpublished unit cannot commit after its staging name has expired."""
        if staged.expiry <= self.clock():
            raise ObjectUnavailable(staged.unit, "staged_expired")
        try:
            info = os.stat(staged.name, dir_fd=self._staging, follow_symlinks=False)
        except FileNotFoundError:
            raise ObjectUnavailable(staged.unit, "staged_missing") from None
        if not stat.S_ISREG(info.st_mode):
            raise ObjectUnavailable(staged.unit, "staged_object_changed")

    def expire_staged(self, protected: Callable[[str, str], bool] | None = None) -> list[str]:
        """Remove staged objects past their run-owned expiry, and publication temporaries older
        than that expiry (left by attempts that crashed)."""
        now, removed = self.clock(), []
        for name in os.listdir(self._staging):
            m = _STAGED.fullmatch(name)
            if m and int(m["expiry"]) <= now:
                if protected is not None and protected(m["run"], m["unit"]):
                    continue
                try:
                    os.unlink(name, dir_fd=self._staging)
                except FileNotFoundError:
                    continue                    # an overlapping publisher consumed it
                removed.append(name)
        if removed:
            os.fsync(self._staging)
        for shard_name in os.listdir(self._objects):
            shard = os.open(shard_name, os.O_RDONLY | os.O_DIRECTORY | _NOFOLLOW, dir_fd=self._objects)
            try:
                changed = False
                for name in os.listdir(shard):
                    if not name.startswith(".tmp."):
                        continue
                    try:
                        if os.stat(name, dir_fd=shard, follow_symlinks=False).st_mtime + STAGING_EXPIRY_SECONDS > now:
                            continue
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

    def publish(self, staged: Staged, *, repair=False) -> None:
        """Publish the verified staged bytes under the committed name (F-I2-09, F-I3-02).

        The bytes are written to a temporary file in the shard and made durable,
        then linked to the committed name, which fails if the name exists (an
        atomic put-if-absent); a crash or error mid-write leaves only the temporary
        file, never a partial object under the committed name. A retry that finds
        the committed object establishes its durability before returning.
        """
        if not isinstance(staged, Staged) or _STAGED.fullmatch(staged.name) is None:
            raise ValueError("not a staged object of this store")
        _check_ids(staged.run_id, staged.unit)
        shard = self._shard(staged.unit, create=True)
        try:
            try:
                data = _read_regular(self._staging, staged.name)
            except FileNotFoundError:
                # The staged name is gone: an earlier publish completed, or the object is lost.
                self._check_existing(shard, staged)
                return
            if len(data) != staged.size or _digest(data) != staged.digest:
                raise ObjectUnavailable(staged.unit, "staged_object_changed")
            # Each attempt owns its temporary file (F-I9-01): a unique name, never another
            # attempt's, and the link names only the file this attempt wrote and synchronized.
            tmp = f".tmp.{staged.unit}.{secrets.token_hex(8)}"
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o600, dir_fd=shard)
            try:
                try:
                    _write_all(fd, data)                           # the verified bytes, not the file
                    os.fsync(fd)
                finally:
                    os.close(fd)
                try:
                    os.link(tmp, staged.unit, src_dir_fd=shard, dst_dir_fd=shard, follow_symlinks=False)
                except FileExistsError:
                    try:
                        self._check_existing(shard, staged)
                    except ObjectConflict:
                        if not repair:
                            raise
                        # The repair owner holds the commit lock and verified the canonical
                        # digest. Readers see either the old object or the fsynced replacement.
                        os.replace(tmp, staged.unit, src_dir_fd=shard, dst_dir_fd=shard)
            finally:
                try:
                    os.unlink(tmp, dir_fd=shard)
                except FileNotFoundError:
                    pass
            os.fsync(shard)
            # The staged copy goes only now, once a matching committed object is durable; another
            # attempt may already have removed it.
            try:
                os.unlink(staged.name, dir_fd=self._staging)
            except FileNotFoundError:
                pass
            os.fsync(self._staging)
        finally:
            os.close(shard)

    def _check_existing(self, shard: int, staged: Staged) -> None:
        """The committed object must hold the staged bytes; then its durability is established."""
        try:
            fd = os.open(staged.unit, os.O_RDONLY | _NOFOLLOW, dir_fd=shard)
        except FileNotFoundError:
            raise ObjectUnavailable(staged.unit, "staged_missing") from None
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ObjectConflict(staged.unit)
            chunks = []
            while True:
                b = os.read(fd, 1 << 20)
                if not b:
                    break
                chunks.append(b)
            if _digest(b"".join(chunks)) != staged.digest:
                raise ObjectConflict(staged.unit)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.fsync(shard)

    def make_durable(self, unit: str, digest: str) -> None:
        """Establish that a committed object holding ``digest`` is durable: the file, its shard
        directory and the objects directory are synchronized (F-I4-04). A readable object is
        not enough after an uncertain publish."""
        _check_ids(unit)
        shard = self._shard(unit, create=False)
        if shard is None:
            raise ObjectUnavailable(unit, "missing")
        try:
            self._check_existing(shard, Staged(new_run_placeholder(), unit, 0, digest, 0))
        finally:
            os.close(shard)
        os.fsync(self._objects)

    def get(self, unit: str, digest: str) -> bytes:
        _check_ids(unit)
        shard = self._shard(unit, create=False)
        if shard is None:
            raise ObjectUnavailable(unit, "missing")
        try:
            data = _read_regular(shard, unit)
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
        if os.listdir(self._staging):
            raise ObjectUnavailable("staging", "unfinished_publication")
        units = set()
        for shard_name in os.listdir(self._objects):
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

    def remove_staged(self, units: set[str]) -> None:
        """Remove every staged name of the purged units, including unexpired copies."""
        for name in os.listdir(self._staging):
            match = _STAGED.fullmatch(name)
            if match and match["unit"] in units:
                try:
                    os.unlink(name, dir_fd=self._staging)
                except FileNotFoundError:
                    pass
        os.fsync(self._staging)
        if self.has_staged(units):
            raise OSError("purged payload staging remains")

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

    def has_copy(self, units: set[str]) -> bool:
        """Check committed objects, run staging and interrupted publication files."""
        self.check_available()
        if self.has_staged(units):
            return True
        for unit in units:
            _check_ids(unit)
            shard = self._shard(unit, create=False)
            if shard is not None:
                try:
                    if self._has_committed(shard, unit) or self._publication_temps(shard, unit):
                        return True
                finally:
                    os.close(shard)
        return False

    def purge(self, units: set[str]) -> None:
        """Remove one batch and verify its exit under the caller's purge exclusion."""
        self.check_available()
        by_shard: dict[str, set[str]] = {}
        for unit in units:
            _check_ids(unit)
            by_shard.setdefault(unit[:2], set()).add(unit)
        self.remove_staged(units)

        missing_shard = False
        for refs in by_shard.values():
            shard = self._shard(next(iter(refs)), create=False)
            if shard is None:
                missing_shard = True
                continue

            def belongs(name):
                if name.startswith(".tmp."):
                    unit, dot, _ = name[5:].partition(".")
                    return bool(dot) and unit in refs
                return name in refs

            try:
                for name in os.listdir(shard):
                    if belongs(name):
                        try:
                            os.unlink(name, dir_fd=shard)
                        except FileNotFoundError:
                            pass
                os.fsync(shard)
                if any(belongs(name) for name in os.listdir(shard)):
                    raise OSError("purged payload publication remains")
            finally:
                os.close(shard)
        if missing_shard:
            os.fsync(self._objects)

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
