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
        live = [(lease_ref, metadata) for lease_ref, metadata in leases if lease_ref() is not None]
        leases[:] = live
        return [dict(metadata) for _, metadata in live]

    worker._lease = lease
    return snapshot
