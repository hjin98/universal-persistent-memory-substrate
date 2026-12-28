"""Payload operations on the bound secondary store."""
from __future__ import annotations

from contextlib import contextmanager, nullcontext
from typing import NamedTuple

from . import mount_io
from .errors import UpmsError
from .objectstore import ObjectConflict, ObjectStore, ObjectUnavailable


class SwitchedOff(Exception):
    """The replica was disabled while a copy for its mirror was made. No copy is owed then."""


class Generation(NamedTuple):
    replica: object
    store: ObjectStore
    epoch: int


def pending_copy(committer):
    """The secondary payload store for the current committed mode."""
    replica = committer.replica
    if replica is not None and replica.active:
        if getattr(replica, "admitted_targets", None) is None or replica.custody_ready():
            return replica.mirror


def generation(committer):
    store = pending_copy(committer)
    if store is not None:
        replica = committer.replica
        return Generation(replica, store, getattr(replica, "mirror_epoch", 0))


def require_generation(committer, binding):
    if binding != generation(committer):
        raise SwitchedOff


def disk(store, operation, /, *args, admit=None, short=False, staging=None, **kwargs):
    """Only the remote filesystem operation runs on the mount worker."""
    # A stage inside a transaction holds the commit lock, for which a publication on the other lane may be waiting.
    lane = getattr(store, "_secondary_io" if staging is None else "_staging_io", None)
    if not isinstance(lane, mount_io.Mount):
        if admit is not None:
            kwargs["admit"] = admit
        return operation(*args, **kwargs)
    if admit is not None:
        kwargs["admit"] = mount_io.admission
    return lane.call(operation, *args, guard=admit, short=short, staging=staging, **kwargs)


@contextmanager
def optional_copy(committer, binding):
    """A request owes a mirror copy only for the generation it is using."""
    try:
        yield
    except SwitchedOff:
        pass
    except UpmsError as error:
        with committer._commit_lock:
            if error.code != "replica_unavailable" or binding == generation(committer):
                raise
    except (OSError, ObjectUnavailable, ObjectConflict):
        with committer._commit_lock:
            if binding == generation(committer):
                raise UpmsError("replica_unavailable") from None


def stage(store, secondary, staged, *, short=False):
    if secondary is None:
        return

    def transfer():
        secondary.check_available()
        try:
            secondary.make_durable(staged.unit, staged.digest)
        except ObjectUnavailable:
            try:
                found = secondary.find_staged(staged.run_id, staged.unit, staged.digest)
            except mount_io.Unavailable:
                raise
            except OSError:
                found = None                    # the primary's copy replaces one that cannot be read
            if found is None or found.expiry <= secondary.staging_time():
                from .capture import payload_io

                with payload_io():
                    data = store.read_staged(staged)
                return secondary.stage(staged.run_id, staged.unit, data)
            else:
                secondary.sync_staged(found)
                return found

    try:
        return disk(secondary, transfer, short=short, staging=secondary if short else None)
    except (OSError, ObjectUnavailable, ObjectConflict):
        raise UpmsError("replica_unavailable") from None


def require_stage(committer, binding, staged):
    current = generation(committer)
    if current is None:
        return
    if binding != current:
        raise UpmsError("replica_unavailable")
    if staged is not None:
        try:
            binding.replica.check_mirror(binding.store.require_staged, staged)
        except (OSError, ObjectUnavailable):
            raise UpmsError("replica_unavailable") from None


def publish(secondary, unit, digest, run, *, admit=nullcontext):
    try:
        try:
            disk(secondary, secondary.make_durable, unit, digest, admit=admit)
        except ObjectUnavailable:
            staged = disk(secondary, secondary.find_staged, run, unit, digest)
            if staged is None:
                raise
            disk(secondary, secondary.publish, staged, admit=admit)
    except (OSError, ObjectUnavailable, ObjectConflict):
        raise UpmsError("replica_unavailable") from None


def copy(source, destination, unit, digest, *, repair=False, admit=nullcontext):
    """Copy only ciphertext verified under the canonical payload reference."""
    disk(source, source.check_available)
    disk(destination, destination.check_available)
    try:
        disk(destination, destination.make_durable, unit, digest, admit=admit)
    except ObjectUnavailable:
        pass
    except mount_io.Unavailable:
        raise
    except (ObjectConflict, OSError):           # other bytes, or none that can be read (F-GP42-01)
        if not repair:
            raise
    else:
        return
    data = disk(source, source.get, unit, digest)
    disk(destination, destination.put, unit, digest, data, repair=repair, admit=admit)


def live_references(conn, tenant, through=None):
    return conn.execute(
        "SELECT e.revision_id, e.payload_ref FROM canonical.event e"
        " JOIN canonical.record r USING (tenant_id, revision_id) WHERE e.tenant_id = %s"
        " AND e.commit_position <= COALESCE(%s, e.commit_position)"
        " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
        " AND t.logical_or_revision_id IN (e.revision_id, r.logical_id))", (tenant, through))


def tombstones(conn, tenant, through=None):
    from .purge import LIVE_STATES

    return {ref for ref, in conn.execute(
        "SELECT t.logical_or_revision_id FROM canonical.tombstone t WHERE t.tenant_id = %s"
        " AND t.commit_position <= COALESCE(%s, t.commit_position)"
        " AND NOT EXISTS (SELECT 1 FROM canonical.deletion d WHERE d.tenant_id = t.tenant_id"
        " AND d.deletion_id = t.request_id AND (d.state = ANY(%s) OR d.purged_position > %s))",
        (tenant, through, list(LIVE_STATES), through))}


def purge(store, units, *, admit):
    disk(store, store.purge, units, admit=admit)


def current(conn, tenant, secondary, through=None):
    """Whether the mirror holds every live text and no purged one. It reads all of them, so no lock is held."""
    if secondary is None:
        return False
    from .capture import live_payload, parse_payload_ref

    try:
        disk(secondary, secondary.check_available)
        for revision, ref in live_references(conn, tenant, through):
            unit, digest, _ = parse_payload_ref(ref)
            try:
                disk(secondary, secondary.make_durable, unit, digest)
            except ObjectUnavailable:
                if live_payload(conn, tenant, revision) is not None:
                    raise                       # else it was deleted since the list was made
        deleted = tombstones(conn, tenant, through)
        clean = not disk(secondary, secondary.has_copy, deleted, durable=True)
        disk(secondary, secondary.check_available)
        return clean
    except (OSError, ObjectUnavailable, ObjectConflict):
        return False
