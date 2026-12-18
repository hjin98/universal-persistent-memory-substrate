"""The outside fence for a supervised recovery-image attempt.

This stage can establish and verify a prepared pair. Ordinary entry points
refuse while either outside file exists. No transition here authorizes a
migration, releases a fence or deletes attempt evidence.
"""

import json
import os
import stat
from contextlib import contextmanager

from .errors import UpmsError


def path(cfg) -> str:
    # The runtime/socket directory may be volatile or independently moved.
    # The image profile qualifies the filesystem of the instance allocation.
    return os.path.normpath(cfg.data_dir) + ".upgrade-custody"


@contextmanager
def _parent(cfg, *, registration=None):
    directory = os.path.dirname(path(cfg))
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(fd)
        if (opened.st_uid != os.geteuid() or stat.S_IMODE(opened.st_mode) & 0o022
                or not os.path.samestat(opened, os.stat(directory, follow_symlinks=False))):
            raise UpmsError("schema_unsupported", reason="maintenance")
        if registration is not None:
            registration.require_current(fd, "custody", endpoint=cfg.socket)
        yield fd, {"device": opened.st_dev, "inode": opened.st_ino}
    finally:
        os.close(fd)


def parent_identity(cfg, *, registration=None) -> dict:
    with _parent(cfg, registration=registration) as (_, identity):
        return identity


def require_absent(cfg) -> None:
    """Never treat an unreadable authority or an interrupted write as absence."""
    for name in (path(cfg), path(cfg) + ".tmp"):
        try:
            os.lstat(name)
        except FileNotFoundError:
            continue
        except OSError:
            pass
        raise UpmsError("schema_unsupported", reason="maintenance")


def write_prepared(cfg, record: dict) -> None:
    """Create, without replacing, a durable outside authority under both leases."""
    destination = path(cfg)
    with _parent(cfg) as (parent, identity):
        if record["custody_parent"] != identity or record["cluster"]["device"] != identity["device"]:
            raise UpmsError("schema_unsupported", reason="maintenance")
        final_name = os.path.basename(destination)
        temporary = final_name + ".tmp"
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        with os.fdopen(fd, "wb") as handle:
            data = json.dumps(record, sort_keys=True, separators=(",", ":")).encode("ascii")
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temporary, final_name, src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
        os.fsync(parent)
        os.unlink(temporary, dir_fd=parent)
        os.fsync(parent)


def require_prepared(cfg, expected: dict) -> None:
    """Verify exact prepared authority bytes and the settled outside write."""
    try:
        with _parent(cfg) as (parent, identity):
            if expected["custody_parent"] != identity:
                raise ValueError("prepared authority parent mismatch")
            name = os.path.basename(path(cfg))
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
            encoded = json.dumps(expected, sort_keys=True, separators=(",", ":")).encode("ascii")
            with os.fdopen(fd, "rb") as handle:
                info = os.fstat(handle.fileno())
                if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                        or stat.S_IMODE(info.st_mode) != 0o600 or handle.read(len(encoded) + 1) != encoded):
                    raise ValueError("prepared authority mismatch")
            try:
                os.stat(name + ".tmp", dir_fd=parent, follow_symlinks=False)
            except FileNotFoundError:
                os.fsync(parent)
                return
    except (OSError, ValueError):
        pass
    raise UpmsError("schema_unsupported", reason="maintenance")
