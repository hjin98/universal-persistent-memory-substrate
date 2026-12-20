"""Isolated cutover, including the legacy lifecycle fence."""

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import stat
from types import MappingProxyType

from . import gateb_lock as legacy
from .gateb_b0d_lock import Held, _legacy_sealed, identity


@dataclass(frozen=True)
class Probe:
    switch_open: bool
    root: Path


def _noop(_):
    pass


class Cutover:
    """The ordinary admission permit exists only in the running verifier."""

    def __init__(self, fixture, expected):
        self.fixture = fixture
        self.expected = MappingProxyType(dict(expected))
        self._verified = False
        self._owner = os.getpid()

    def stage(self, closed_probe, open_probe, *, cut=_noop):
        if os.getpid() != self._owner or self._verified:
            raise Held("b0d_cutover_held")
        self._check_artifacts()
        self._seal_legacy(cut)
        cut("legacy_sealed")
        closed = self.fixture.root / "closed"
        opened = self.fixture.root / "open"
        self._probe(closed, False, closed_probe)
        cut("closed_probe_complete")
        self._probe(opened, True, open_probe)
        cut("open_probe_complete")
        self._check_artifacts()
        cut("before_admission")
        self._verified = True

    def require_active(self):
        if not self._verified or self._owner != os.getpid():
            raise Held("b0d_cutover_held")
        self._check_artifacts()

    def _check_artifacts(self):
        if not self.expected:
            raise Held("b0d_artifact_unverified")
        for name, digest in self.expected.items():
            if name != Path(name).name or name in (".", ".."):
                raise Held("b0d_artifact_unverified")
            path = self.fixture.root / name
            try:
                with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
                    before = os.fstat(stream.fileno())
                    if (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1
                            or before.st_uid != self.fixture.uid or before.st_mode & 0o022):
                        raise Held("b0d_artifact_unverified")
                    observed = hashlib.file_digest(stream, "sha256").hexdigest()
                    after = path.lstat()
            except OSError as error:
                raise Held("b0d_artifact_unverified") from error
            if (observed != digest or identity(before) != identity(after)
                    or before.st_ctime_ns != after.st_ctime_ns):
                raise Held("b0d_artifact_unverified")

    def _seal_legacy(self, cut):
        path = self.fixture.legacy
        if stat.S_IMODE(path.lstat().st_mode) == 0:
            if not _legacy_sealed(self.fixture):
                raise Held("b0d_legacy_seal_unproved")
            return
        try:
            with legacy.acquire(self.fixture.root, actor="O", mode="exclusive", fixture=True,
                                blocking=False) as held:
                fd = held._legacy_child_fd()
                cut("legacy_lock_acquired")
                os.fchmod(fd, 0)
                os.fsync(fd)
                directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                try:
                    os.fsync(directory)
                    if identity(path.lstat()) != identity(os.fstat(fd)):
                        raise Held("b0d_legacy_seal_unproved")
                finally:
                    os.close(directory)
        except BlockingIOError as error:
            raise Held("b0d_legacy_actor_live") from error

    def _probe(self, root, opened, probe):
        root.mkdir(mode=0o700, exist_ok=True)
        with legacy.trusted_directory(self.fixture.root, root, self.fixture.uid) as directory:
            switch = "gate-b-enable"
            if opened:
                try:
                    fd = os.open(switch, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory)
                except FileExistsError:
                    pass
                else:
                    with os.fdopen(fd, "wb") as stream:
                        stream.write(b"enabled\n")
                        stream.flush()
                        os.fsync(stream.fileno())
                    os.fsync(directory)
            try:
                fd = os.open(switch, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
            except FileNotFoundError:
                enabled = False
            else:
                with os.fdopen(fd, "rb") as stream:
                    info = os.fstat(stream.fileno())
                    if (not stat.S_ISREG(info.st_mode) or info.st_uid != self.fixture.uid
                            or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o600
                            or stream.read(9) != b"enabled\n"):
                        raise Held("b0d_cutover_probe_failed")
                enabled = True
        if enabled != opened or probe(Probe(enabled, root)) is not True:
            raise Held("b0d_cutover_probe_failed")
