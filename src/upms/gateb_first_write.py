"""Pre-START target observation under the Gate B allocation and endpoint pins."""

from contextlib import ExitStack
from dataclasses import replace
import os
import platform
import stat
import struct
import sys

from . import gateb_adapter as adapter, gateb_lock as locks, gateb_protocol as model
from .gateb_b0d_launch import LIVE_PG
from .gateb_ledger import LedgerStore, READ_FILE, require
from .gateb_owner_records import read_owner_records
from .gateb_recovery import _checked_namespace
from .instance_layout import check_live_inventory


# PostgreSQL 16, Linux x86-64 ControlFileData from catalog/pg_control.h.
_CONTROL_VERSION = 1300
_CATALOG_VERSION = 202307071
_CONTROL_SIZE = 8192
_CRC_OFFSET = 288
_SHUTDOWNED = 1


def _crc32c(raw):
    crc = 0xffffffff
    for value in raw:
        crc ^= value
        for _ in range(8):
            crc = (crc >> 1) ^ (0x82f63b78 if crc & 1 else 0)
    return crc ^ 0xffffffff


def _stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _read(directory, name, size, device):
    fd = os.open(name, READ_FILE, dir_fd=directory)
    with os.fdopen(fd, "rb") as stream:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_dev == device
                and before.st_uid == os.fstat(directory).st_uid
                and before.st_nlink == 1 and before.st_size == size, "stopped_source_unproved")
        raw = stream.read(size + 1)
        visible = os.stat(name, dir_fd=directory, follow_symlinks=False)
        require(len(raw) == size and _stamp(before) == _stamp(os.fstat(fd)) == _stamp(visible),
                "stopped_source_unproved")
        return raw


def _no_pid(live):
    try:
        os.stat("postmaster.pid", dir_fd=live, follow_symlinks=False)
    except FileNotFoundError:
        return
    raise model.Refused("stopped_source_unproved")


def _control_identity(pg):
    """Read a stable native PG16 control file beneath the held PGDATA directory."""
    require(sys.platform == "linux" and sys.byteorder == "little" and platform.machine() == "x86_64",
            "stopped_source_unproved")
    owner = os.fstat(pg)
    require(_read(pg, "PG_VERSION", 3, owner.st_dev) == b"16\n", "stopped_source_unproved")
    with ExitStack() as held:
        global_dir = os.open("global", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                             dir_fd=pg)
        held.callback(os.close, global_dir)
        pinned = os.fstat(global_dir)
        require((pinned.st_dev, pinned.st_uid) == (owner.st_dev, owner.st_uid), "stopped_source_unproved")
        raw = _read(global_dir, "pg_control", _CONTROL_SIZE, owner.st_dev)
        require(os.path.samestat(pinned, os.stat("global", dir_fd=pg, follow_symlinks=False)),
                "stopped_source_unproved")
    identifier, version, catalog, state = struct.unpack_from("<QIII", raw)
    require(bool(identifier) and (version, catalog) == (_CONTROL_VERSION, _CATALOG_VERSION),
            "stopped_source_unproved")
    checksum, = struct.unpack_from("<I", raw, _CRC_OFFSET)
    require(checksum == _crc32c(raw[:_CRC_OFFSET]), "stopped_source_unproved")
    return str(identifier), state


def system_identifier(pg):
    """Read identity independently of the cluster's stop state."""
    return _control_identity(pg)[0]


def stopped_system_identifier(pg):
    """Read identity with a positive, clean stopped-state observation."""
    _no_pid(pg)
    identifier, state = _control_identity(pg)
    require(state == _SHUTDOWNED, "stopped_source_unproved")
    _no_pid(pg)
    return identifier


def observe(target, acquisition, observed, endpoint, endpoint_locks, projections):
    """Contribute the observed live identity and first-write fact to the adapter.

    A first settled preparation can witness absence under the pre-launch
    exclusion. The later physical producer is outside this observer's scope.
    """
    try:
        session = observed.descriptor_session
        pins = _checked_namespace(acquisition, session, endpoint, *endpoint_locks)
        role_fd = pins["live"][1]
        fd = pins[LIVE_PG][1]
        live = observed.directories[0]
        require(live.role == "live" and os.fstat(role_fd).st_ino == target.live.inode == live.inode,
                "target_allocation_unproved")
        identifier = system_identifier(fd)
        session.revalidate(acquisition)
    except (OSError, ValueError, KeyError, locks.LockUnavailable):
        return replace(observed, migration_writes=None)
    object_id = locks.directory_object_id(live.filesystem, live.protection, live.protection_identity,
                                          live.inode, live.inode_generation, identifier)
    live = replace(live, object_id=object_id, system_identifier=identifier)
    observed = replace(observed, directories=(live, *observed.directories[1:]), migration_writes=None)

    try:
        require(stopped_system_identifier(fd) == identifier, "stopped_source_unproved")
        check_live_inventory(role_fd, fd)
        owner = read_owner_records(acquisition)
        line = owner.manifest.enrollment
        require(line is not None and line[-1] == "active" and target.instance == owner.instance,
                "first_write_enrollment_unproved")
        require(owner.serials(acquisition)[1] == 0 and not owner.manifest.restores, "first_write_restore_unproved")
        store = LedgerStore(acquisition.root / owner.ledger_path.lstrip("/"), acquisition)
        _, stage, custody = observed.directories
        require(adapter._matches_directory(projections.authority.parent, pins, custody)
                and adapter._matches_directory(projections.journal.parent, pins, custody)
                and adapter._matches_directory(projections.marker.parent, pins, stage),
                "projection_directory_pin_does_not_match")
        with store._document() as ledger:
            require(adapter._different_filesystems(ledger.parent, pins["custody"][1]),
                    "external_ledger_filesystem_unproved")
        chains = store.read()
        projection = projections.read()
        history = model._history(chains.ledger)
        head = history.head
        require(bool(chains.ledger.records) and chains.ledger.records[0] ==
                model._record("enrolled", 0, line[:-1], model.ZERO), "first_write_enrollment_unproved")
        require(head is not None and head.kind == model.Phase.PREPARED and head.attempt == 1
                and history.canceled is None and history.phases == (head,)
                and not any(row.kind in (model.Phase.STARTED, "migration_write") for row in chains.ledger.records),
                "first_write_prepared_unproved")
        settled = history.fact("prepared_settled")
        require(settled is not None and settled.data == (head.digest,), "first_write_prepared_unproved")
        require(projection.authority == head.digest and projection.journal == head.digest
                and projection.stage_marker == head.attempt and projection.retained_intent is None,
                "first_write_projection_unproved")
        residue_attempts = {attempt for attempt, _ in observed.capture_residue}
        residue_attempts.update(attempt for slot in observed.scratches for attempt in slot.capture_staging)
        require(not residue_attempts
                or residue_attempts == {head.attempt} and history.fact("reader_authorized") is not None,
                "first_write_capture_scope_unproved")
        binding = next((row for row in head.data[1] if row.role == "live"), None)
        require(binding is not None and model._aid_location(live, binding) and live.object_id == binding.object_id,
                "first_write_target_unproved")
        intent = projection.phase_intent
        if intent is not None:
            image = history.fact("image")
            require(image is not None and intent == model._record(
                model.Phase.STARTED, head.attempt, (image.digest,), chains.ledger.tail),
                "first_write_start_intent_unproved")
            projections.confirm_intent(projection)
        require(stopped_system_identifier(fd) == identifier, "first_write_target_changed")
        _checked_namespace(acquisition, session, endpoint, *endpoint_locks)
        require(store.read() == chains and projections.read() == projection
                and read_owner_records(acquisition) == owner, "first_write_observation_changed")
    except (OSError, ValueError, AttributeError, IndexError, TypeError, locks.LockUnavailable):
        return observed

    attest = observed.attest

    def bind_peers(state, lock):
        require(lock is acquisition and state.enrollment == model.Enrollment(*line)
                and state.ledger == chains.ledger and state.policy_log == chains.policy
                and adapter._projection(state.container) == projection, "first_write_observation_changed")
        return attest(state, lock)

    return replace(observed, migration_writes=(), attest=bind_peers)
