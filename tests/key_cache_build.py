"""Cache probes shipped only with the test build."""

def snapshot(cache, kinds):
    """Return metadata about the requested key versions in a live daemon cache."""
    with cache._lock:
        return [
            {"kind": kinds[key], "key_id": key[0], "version": key[1], "unwrapped_at": entry.unwrapped_at}
            for key, (_, entry) in cache._entries.items() if key in kinds
        ]


def observe_worker(worker, identify):
    """Instrument the test worker's real lease handoff without retaining any lease."""
    from weakref import ref

    from upms.crypto import KEY_CACHE_SECONDS

    leases = []
    acquire = worker._lease

    def lease(unit=None, *, prior=None):
        value = acquire(unit, prior=prior)
        kind, key_id, version = identify(unit, prior)
        leases.append((ref(value), {"kind": kind, "key_id": key_id, "version": version,
                                    "unwrapped_at": value.deadline - KEY_CACHE_SECONDS}))
        return value

    def snapshot():
        live = [(lease_ref, metadata) for lease_ref, metadata in leases
                if lease_ref() is not None and worker.clock() < metadata["unwrapped_at"] + KEY_CACHE_SECONDS]
        leases[:] = live
        return [dict(metadata) for _, metadata in live]

    worker._lease = lease
    return snapshot


def segments(cache):
    """Metadata from the daemon's live decrypted A-body cache."""
    with cache._lock:
        cache._prune()
        return [{"segment_id": identity, "bytes": entry.size, "unwrapped_at": entry.unwrapped_at}
                for identity, entry in cache._entries.items()]


def daemon_snapshot(instance):
    """Read both cache owners in the test build against the instance's key inventory."""
    from upms.reads import read_snapshot

    with read_snapshot(instance.core_conninfo) as conn:
        kinds = {(identity, version): kind for identity, version, kind in conn.execute(
            "SELECT key_id,key_version,key_kind FROM canonical.key_inventory WHERE tenant_id=%s",
            (instance.committer.tenant_id,))}
    instance.committer.key_cache.purge_expired()
    return {"keys": snapshot(instance.committer.key_cache, kinds),
            "segments": segments(instance.index_jobs.segment_cache)}
