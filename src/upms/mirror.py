"""Payload operations on the bound secondary store."""
from __future__ import annotations

from .errors import UpmsError
from .objectstore import ObjectConflict, ObjectUnavailable


def pending_copy(committer):
    """The secondary payload store for the current committed mode."""
    replica = committer.replica
    return replica.mirror if replica is not None and replica.active else None


def stage(store, secondary, staged):
    if secondary is None:
        return
    try:
        secondary.check_available()
        try:
            secondary.make_durable(staged.unit, staged.digest)
        except ObjectUnavailable:
            found = secondary.find_staged(staged.run_id, staged.unit, staged.digest)
            if found is None:
                secondary.stage(staged.run_id, staged.unit, store.read_staged(staged))
            else:
                secondary.sync_staged(found)
    except (OSError, ObjectUnavailable, ObjectConflict):
        raise UpmsError("replica_unavailable") from None


def publish(secondary, unit, digest, run):
    try:
        secondary.check_available()
        try:
            secondary.make_durable(unit, digest)
        except ObjectUnavailable:
            staged = secondary.find_staged(run, unit, digest)
            if staged is None:
                raise
            secondary.publish(staged)
    except (OSError, ObjectUnavailable, ObjectConflict):
        raise UpmsError("replica_unavailable") from None


def copy(source, destination, unit, digest, run, *, repair=False):
    """Copy only ciphertext verified under the canonical payload reference."""
    source.check_available()
    destination.check_available()
    try:
        destination.make_durable(unit, digest)
    except ObjectUnavailable:
        pass
    except ObjectConflict:
        if not repair:
            raise
    else:
        return
    staged = destination.stage(run, unit, source.get(unit, digest))
    if repair:
        destination.publish(staged, repair=True)
    else:
        destination.publish(staged)


def live_references(conn, tenant):
    return conn.execute(
        "SELECT e.revision_id, e.payload_ref FROM canonical.event e"
        " JOIN canonical.record r USING (tenant_id, revision_id) WHERE e.tenant_id = %s"
        " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
        " AND t.logical_or_revision_id IN (e.revision_id, r.logical_id))", (tenant,))


def tombstones(conn, tenant):
    from .purge import LIVE_STATES

    return {ref for ref, in conn.execute(
        "SELECT t.logical_or_revision_id FROM canonical.tombstone t WHERE t.tenant_id = %s"
        " AND NOT EXISTS (SELECT 1 FROM canonical.deletion d WHERE d.tenant_id = t.tenant_id"
        " AND d.deletion_id = t.request_id AND d.state = ANY(%s))", (tenant, list(LIVE_STATES)))}


def purge(store, units):
    store.purge(units)


def current(conn, tenant, secondary):
    if secondary is None:
        return False
    from .capture import parse_payload_ref

    try:
        secondary.check_available()
        for _, ref in live_references(conn, tenant):
            unit, digest, _ = parse_payload_ref(ref)
            secondary.make_durable(unit, digest)
        deleted = tombstones(conn, tenant)
        return not secondary.has_copy(deleted)
    except (OSError, ObjectUnavailable, ObjectConflict):
        return False
