"""Stopped live namespace shared by the service and the owner FIRST fixture.

This module uses only the standard library so the isolated owner tool can load
its exact pinned bytes. Callers supply their own role, stop and quota proofs.
"""

from contextlib import ExitStack
from hashlib import sha256
import os
import re
import stat


SERVICES = ("capture", "indexer", "purge", "projection", "recovery", "cli", "mcp")
TOKENIZER_SHA256 = "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"
OBJECT_ID = re.compile(r"^[a-z2-7]{26}$")
STAGED_OBJECT = re.compile(r"^(?P<run>[a-z2-7]{26})\.(?P<unit>[a-z2-7]{26})\.(?P<expiry>\d+)$")
READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
NONCE_NAMES = (".upms-nonce", ".upms-nonce.tmp")
_PG_DIRECTORIES = frozenset((
    "base", "global", "pg_commit_ts", "pg_dynshmem", "pg_logical", "pg_multixact", "pg_notify",
    "pg_replslot", "pg_serial", "pg_snapshots", "pg_stat", "pg_stat_tmp", "pg_subtrans", "pg_tblspc",
    "pg_twophase", "pg_wal", "pg_xact",
))
_PG_FILES = frozenset(("PG_VERSION", "pg_hba.conf", "pg_ident.conf", "postgresql.auto.conf",
                       "postgresql.conf", "postmaster.opts"))
_STATUS_SEGMENT = re.compile(r"[0-9A-F]{4}")
_PAGE = 8192
_LIVE_DIRECTORIES = frozenset(("pg", "keys", "objects", "log"))
_LIVE_OPTIONAL_DIRECTORIES = frozenset(("credentials", "tokenizer", "archive-staging"))


def _require(condition, reason="live_instance_inventory_unproved", refused=ValueError):
    if not condition:
        raise refused(reason)


def lookup(fd, name, *, directory, empty=False, owner=None, refused=ValueError):
    flags = READ | (os.O_DIRECTORY if directory else 0)
    try:
        opened = os.open(name, flags, dir_fd=fd)
    except FileNotFoundError:
        return None
    except PermissionError as error:
        raise refused("recovery_copy_unreadable") from error
    try:
        info = os.fstat(opened)
        expected_type = stat.S_ISDIR if directory else stat.S_ISREG
        _require(expected_type(info.st_mode) and info.st_dev == os.fstat(fd).st_dev and info.st_nlink > 0
                and info.st_uid in ((os.geteuid(),) if owner is None else owner) and bool(info.st_mode & stat.S_IRUSR)
                and not info.st_mode & 0o022 and (not directory or bool(info.st_mode & stat.S_IXUSR)),
                "recovery_copy_unreadable", refused)
        if empty:
            _require(not os.listdir(opened), "recovery_copy_name_unclassifiable", refused)
        _require(os.path.samestat(info, os.stat(name, dir_fd=fd, follow_symlinks=False)),
                 "recovery_copy_identity_changed", refused)
        return info
    finally:
        os.close(opened)


def _check_objects(root, names):
    _require(names == {"objects", "staging"})
    with ExitStack() as held:
        staging = os.open("staging", READ | os.O_DIRECTORY, dir_fd=root)
        held.callback(os.close, staging)
        for entry in os.listdir(staging):
            _require(STAGED_OBJECT.fullmatch(entry) and lookup(staging, entry, directory=False))
        objects = os.open("objects", READ | os.O_DIRECTORY, dir_fd=root)
        held.callback(os.close, objects)
        for name in os.listdir(objects):
            _require(re.fullmatch(r"[a-z2-7]{2}", name))
            shard = os.open(name, READ | os.O_DIRECTORY, dir_fd=objects)
            try:
                for unit in os.listdir(shard):
                    _require(OBJECT_ID.fullmatch(unit) and unit.startswith(name) and lookup(shard, unit, directory=False))
            finally:
                os.close(shard)


def check_live_inventory(live, pg):
    """Check the stopped live instance layout beneath the role and PGDATA pins."""
    names = set(os.listdir(live))
    _require(_LIVE_DIRECTORIES <= names <= (_LIVE_DIRECTORIES | _LIVE_OPTIONAL_DIRECTORIES
                                          | {"pg.log", *NONCE_NAMES}))
    _require(os.path.samestat(os.fstat(pg), os.stat("pg", dir_fd=live, follow_symlinks=False)))
    for name in sorted(names & (_LIVE_DIRECTORIES | _LIVE_OPTIONAL_DIRECTORIES)):
        directory = os.open(name, READ | os.O_DIRECTORY, dir_fd=live)
        try:
            info = os.fstat(directory)
            _require(info.st_uid == os.geteuid() and info.st_dev == os.fstat(live).st_dev
                    and stat.S_IMODE(info.st_mode) == 0o700)
            entries = set(os.listdir(directory))
            if name in ("keys", "log"):
                expected = "kms.json" if name == "keys" else "local.log"
                _require(entries == {expected})
                stored = lookup(directory, expected, directory=False)
                _require(stored is not None and (name != "keys" or stat.S_IMODE(stored.st_mode) == 0o600))
            elif name == "tokenizer":
                _require(entries == {"tokenizer.json"} and lookup(directory, "tokenizer.json", directory=False)
                        is not None)
                with os.fdopen(os.open("tokenizer.json", READ, dir_fd=directory), "rb") as content:
                    first = os.fstat(content.fileno())
                    digest = sha256()
                    while chunk := content.read(1024 * 1024):
                        digest.update(chunk)
                    _require(digest.hexdigest() == TOKENIZER_SHA256
                            and first.st_ctime_ns == os.fstat(content.fileno()).st_ctime_ns
                            and os.path.samestat(first, os.stat("tokenizer.json", dir_fd=directory,
                                                               follow_symlinks=False)))
            elif name == "credentials":
                _require(entries <= {f"{service}.credential" for service in SERVICES})
                for entry in entries:
                    stored = lookup(directory, entry, directory=False)
                    _require(stored is not None and stat.S_IMODE(stored.st_mode) == 0o600)
            elif name == "archive-staging":
                _require(not entries)
            elif name == "objects":
                _check_objects(directory, entries)
            _require(os.path.samestat(info, os.stat(name, dir_fd=live, follow_symlinks=False)))
        finally:
            os.close(directory)
    if "pg.log" in names:
        info = lookup(live, "pg.log", directory=False)
        _require(info is not None and info.st_nlink == 1)
    cluster = set(os.listdir(pg))
    _require(_PG_DIRECTORIES <= cluster <= _PG_DIRECTORIES | _PG_FILES
            and {"PG_VERSION", "postgresql.conf", "pg_hba.conf"} <= cluster)
    for name in sorted(cluster):
        _require(lookup(pg, name, directory=name in _PG_DIRECTORIES, empty=name == "pg_tblspc")
                is not None)
    _require(names == set(os.listdir(live)) and cluster == set(os.listdir(pg)))


def sparse_segments(pg, owner):
    """Read the state of the sparse files that layout rule SP-3 admits, by path from the live root.

    A hole reads as zeros, so a sparse file holds. The exception is a segment
    of pg_subtrans, which nothing reads after a clean stop without prepared
    transactions. With such a file, the state of the directories is part of
    the reading. The caller reads this before and after every other rule for
    the entries. Two equal readings inside one clean stop are one observation.
    """
    def state(info):
        return info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_blocks, info.st_ctime_ns

    found = {}
    with ExitStack() as held:
        segments = os.open("pg_subtrans", READ | os.O_DIRECTORY, dir_fd=pg)
        held.callback(os.close, segments)
        prepared = os.open("pg_twophase", READ | os.O_DIRECTORY, dir_fd=pg)
        held.callback(os.close, prepared)
        for name in os.listdir(segments):
            info = os.stat(name, dir_fd=segments, follow_symlinks=False)
            if stat.S_ISREG(info.st_mode) and info.st_blocks * 512 < info.st_size:
                _require(_STATUS_SEGMENT.fullmatch(name) and info.st_uid == owner and info.st_nlink == 1
                         and info.st_size % _PAGE == 0 and info.st_size <= 32 * _PAGE)
                found[f"./pg/pg_subtrans/{name}"] = state(info)
        if found:
            _require(not os.listdir(prepared))
            found["directories"] = tuple(state(os.fstat(fd)) for fd in (pg, segments, prepared))
    return found


def resident_use(live, pg, owner, sparse):
    """Return each resident's allocated bytes. Only the files that sparse_segments read may be sparse."""
    def fail(error):
        raise error

    residents = {}
    for path, directories, files, parent in os.fwalk(".", dir_fd=live, follow_symlinks=False, onerror=fail):
        _require(path != "./pg" or os.path.samestat(os.fstat(parent), os.fstat(pg)))
        for name in (None, *directories, *files):
            info = os.fstat(parent) if name is None else os.stat(name, dir_fd=parent, follow_symlinks=False)
            _require(info.st_uid == owner and (not stat.S_ISREG(info.st_mode) or info.st_blocks * 512 >= info.st_size
                                               or f"{path}/{name}" in sparse))
            residents[info.st_dev, info.st_ino] = info.st_blocks * 512
    return residents
