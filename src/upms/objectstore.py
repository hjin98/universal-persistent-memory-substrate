"""The payload object store (D4 0.36 §8.2 steps 4–7, §3.2; initial default of §22).

A local directory store with put-if-absent and verified reads. It holds
ciphertext only: callers seal payloads under the unit's data key before
staging them (§15). Directories are mode 0700 (§3.2, evidence S-7).

Lifecycle of one payload:

* ``stage``: write under a run-owned staging name, ``fsync`` the file and its
  directory, read the bytes back and verify their SHA-256.
* ``publish``: after the canonical commit, move the staged object to its
  committed name with put-if-absent semantics (a hard link that fails if the
  name exists, then removal of the staged name), and ``fsync`` both directories.
  Publishing an identical object again is a no-op; different bytes under a
  committed name are refused.
* ``get``: read a committed object and verify its digest; a missing or
  corrupted object raises ``ObjectUnavailable``, never returns other bytes.
* ``expire_staged``: remove staged objects whose run-owned expiry (1 h) has
  passed, so a crash before the commit leaves nothing behind (§8.2 step 6).
* ``find_staged``: start-up recovery looks for a staged object by run and
  digest to complete an interrupted publish (§8.2 step 7).
"""
from __future__ import annotations

import hashlib
import os
import re
import time
from dataclasses import dataclass

STAGING_EXPIRY_SECONDS = 3600
_NAME = re.compile(r"^[a-z2-7]{26}$")
_STAGED = re.compile(r"^(?P<run>[a-z2-7]{26})\.(?P<unit>[a-z2-7]{26})\.(?P<expiry>\d+)$")


class ObjectUnavailable(Exception):
    """A committed object is missing or fails verification (reads as payload_unavailable)."""

    def __init__(self, name: str, reason: str) -> None:
        super().__init__(f"{name}: {reason}")
        self.name, self.reason = name, reason


class ObjectConflict(Exception):
    """Different bytes are already committed under this name."""


@dataclass(frozen=True)
class Staged:
    path: str
    unit: str
    digest: str
    size: int


def _fsync_dir(path: str) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class ObjectStore:
    def __init__(self, root: str, clock=time.time) -> None:
        self.root = root
        self.clock = clock
        self.staging = os.path.join(root, "staging")
        self.objects = os.path.join(root, "objects")
        for d in (root, self.staging, self.objects):
            os.makedirs(d, mode=0o700, exist_ok=True)
            os.chmod(d, 0o700)

    def _committed_path(self, unit: str) -> str:
        if not _NAME.fullmatch(unit):
            raise ValueError("object names are unit identifiers")
        return os.path.join(self.objects, unit[:2], unit)

    # ---------------------------------------------------------------- staging

    def stage(self, run_id: str, unit: str, ciphertext: bytes) -> Staged:
        if not (_NAME.fullmatch(run_id) and _NAME.fullmatch(unit)):
            raise ValueError("run and unit must be identifiers")
        expiry = int(self.clock()) + STAGING_EXPIRY_SECONDS
        path = os.path.join(self.staging, f"{run_id}.{unit}.{expiry}")
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            view = memoryview(ciphertext)
            while view:
                view = view[os.write(fd, view):]
            os.fsync(fd)
        finally:
            os.close(fd)
        _fsync_dir(self.staging)
        digest = _digest(ciphertext)
        with open(path, "rb") as f:                      # read back and verify
            if _digest(f.read()) != digest:
                os.unlink(path)
                raise OSError(f"staged object {path} failed read-back verification")
        return Staged(path, unit, digest, len(ciphertext))

    def find_staged(self, run_id: str, unit: str, digest: str) -> Staged | None:
        for name in os.listdir(self.staging):
            m = _STAGED.fullmatch(name)
            if m and m["run"] == run_id and m["unit"] == unit:
                path = os.path.join(self.staging, name)
                with open(path, "rb") as f:
                    data = f.read()
                if _digest(data) == digest:
                    return Staged(path, unit, digest, len(data))
        return None

    def expire_staged(self) -> list[str]:
        now, removed = self.clock(), []
        for name in os.listdir(self.staging):
            m = _STAGED.fullmatch(name)
            if m and int(m["expiry"]) <= now:
                os.unlink(os.path.join(self.staging, name))
                removed.append(name)
        if removed:
            _fsync_dir(self.staging)
        return removed

    # ---------------------------------------------------------------- committed objects

    def publish(self, staged: Staged) -> None:
        target = self._committed_path(staged.unit)
        shard = os.path.dirname(target)
        if not os.path.isdir(shard):
            os.makedirs(shard, mode=0o700, exist_ok=True)
            _fsync_dir(self.objects)
        try:
            os.link(staged.path, target)
        except FileExistsError:
            with open(target, "rb") as f:
                if _digest(f.read()) != staged.digest:
                    raise ObjectConflict(staged.unit) from None
        except FileNotFoundError:
            # The staged name is gone: an earlier publish completed, or the object is lost.
            if not os.path.exists(target):
                raise ObjectUnavailable(staged.unit, "staged_missing") from None
            with open(target, "rb") as f:
                if _digest(f.read()) != staged.digest:
                    raise ObjectConflict(staged.unit) from None
            return
        _fsync_dir(shard)
        if os.path.exists(staged.path):
            os.unlink(staged.path)
            _fsync_dir(self.staging)

    def get(self, unit: str, digest: str) -> bytes:
        path = self._committed_path(unit)
        try:
            with open(path, "rb") as f:
                data = f.read()
        except FileNotFoundError:
            raise ObjectUnavailable(unit, "missing") from None
        if _digest(data) != digest:
            raise ObjectUnavailable(unit, "digest_mismatch")
        return data

    def exists(self, unit: str) -> bool:
        return os.path.exists(self._committed_path(unit))

    def remove(self, unit: str) -> bool:
        """Remove a committed object (purge, §12); returns whether it existed."""
        path = self._committed_path(unit)
        try:
            os.unlink(path)
        except FileNotFoundError:
            return False
        _fsync_dir(os.path.dirname(path))
        return True
