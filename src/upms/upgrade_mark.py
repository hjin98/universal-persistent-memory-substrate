"""The mark of an upgrade attempt (D4 §5.4 point 5): one file in the data directory.

It names the instance, the old registry and the new one, each step with its digest. ``upms upgrade``
writes it before its transaction and removes it after the commit, both durably. While it stands, no
``upmsd`` and no worker starts, whatever it says. The file appears under its name only when it is
written and synced; a temporary file beside it is no mark. A mark that no run accepts stays: the way back
is a restore into another data directory (``src/upms/README.md``, "A way back without the mark").
"""
from __future__ import annotations

import json
import os

from .db import migrate
from .errors import UpmsError

NAME = "upgrade-mark.json"
_LIMIT = 1 << 20


def _path(cfg) -> str:
    return os.path.join(cfg.data_dir, NAME)


def _sync(cfg) -> None:
    fd = os.open(cfg.data_dir, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def require_none(cfg) -> None:
    """The check of every start. What cannot be looked at counts as a mark."""
    try:
        os.lstat(_path(cfg))
    except FileNotFoundError:
        return
    except OSError:
        pass
    raise UpmsError("schema_unsupported", reason="upgrade_mark")


def read(cfg) -> dict | None:
    """The mark, or None without one. One that cannot be read whole is refused and stays."""
    try:
        fd = os.open(_path(cfg), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    except OSError:
        raise UpmsError("schema_unsupported", reason="mark_unreadable") from None
    try:
        with os.fdopen(fd, "rb") as f:
            mark = json.loads(f.read(_LIMIT))
        if set(mark) != {"instance", "cluster", "old", "new"}:
            raise ValueError
        for side in ("old", "new"):
            mark[side] = migrate.step_list(mark[side])
    except (OSError, TypeError, ValueError, RecursionError):
        raise UpmsError("schema_unsupported", reason="mark_unreadable") from None
    return mark


def write(cfg, *, cluster: str, old: dict[int, str], new: dict[int, str], hook=lambda name: None) -> None:
    """Place the mark, replacing one of an earlier attempt; durable before this returns."""
    body = {"instance": cfg.tenant, "cluster": cluster, "old": sorted(old.items()), "new": sorted(new.items())}
    temporary = _path(cfg) + ".tmp"
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w", encoding="ascii") as f:
        json.dump(body, f)
        f.flush()
        os.fsync(f.fileno())
    hook("upgrade.mark_written")
    os.replace(temporary, _path(cfg))
    hook("upgrade.mark_placed")
    _sync(cfg)


def remove(cfg, hook=lambda name: None) -> None:
    os.unlink(_path(cfg))
    hook("upgrade.mark_unlinked")
    _sync(cfg)
