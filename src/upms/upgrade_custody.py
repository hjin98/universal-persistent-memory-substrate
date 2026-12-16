"""The outside fence for a supervised recovery-image attempt.

This stage can establish and verify a prepared pair. Ordinary entry points
refuse while either outside file exists. No transition here authorizes a
migration, releases a fence or deletes attempt evidence.
"""

import json
import os
import stat

from .errors import UpmsError


def path(cfg) -> str:
    return cfg.socket + ".upgrade-custody"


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
    directory = os.path.dirname(destination)
    parent = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(parent)
        pinned_data = os.path.realpath(cfg.data_dir)
        if (opened.st_uid != os.geteuid() or stat.S_IMODE(opened.st_mode) != 0o700
                or os.path.commonpath((pinned_data, os.path.realpath(directory))) == pinned_data):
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
    finally:
        os.close(parent)


def require_prepared(cfg, expected: dict) -> None:
    """Verify exact prepared authority bytes and the settled outside write."""
    try:
        name = path(cfg)
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        encoded = json.dumps(expected, sort_keys=True, separators=(",", ":")).encode("ascii")
        with os.fdopen(fd, "rb") as handle:
            info = os.fstat(handle.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                    or stat.S_IMODE(info.st_mode) != 0o600 or handle.read(len(encoded) + 1) != encoded):
                raise ValueError("prepared authority mismatch")
        try:
            os.lstat(name + ".tmp")
        except FileNotFoundError:
            parent = os.open(os.path.dirname(name), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                os.fsync(parent)
            finally:
                os.close(parent)
            return
    except (OSError, ValueError):
        pass
    raise UpmsError("schema_unsupported", reason="maintenance")
