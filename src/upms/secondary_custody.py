"""Replayable target identities and the cuts at which their bindings changed."""
from __future__ import annotations

import hashlib
import os
from typing import NamedTuple

from psycopg.types.json import Jsonb

from . import canonical

ROLES = ("standby", "mirror")


def identity(role, locator):
    return hashlib.sha256(canonical.dumps([role, locator])).hexdigest()


def path_identity(role, path):
    return identity(role, os.path.realpath(path))


def changed_binding(conn, tenant, replica, *, cut=None):
    targets = replica.targets()
    if not targets:
        return None
    previous = latest(conn, tenant)
    history, _ = conn.execute("SELECT * FROM upms_meta.archive_history(%s)", (tenant,)).fetchone()
    if previous is not None and previous[1:] == (targets, history):
        return None
    if cut is None:
        cut, = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s", (tenant,)).fetchone()
    return {"epoch": previous[0] + 1 if previous else 1, "cut": cut, "history": history, "targets": targets}


def observe_configured(committer, conn, *, short=False):
    """Remember the configured members before attempting off-site work."""
    if not enabled(conn, committer.tenant_id):
        return
    replica = committer.replica
    replica.probe_mirror(short=short)
    with committer._commit_lock:
        if not enabled(conn, committer.tenant_id):
            return
        binding = changed_binding(conn, committer.tenant_id, replica)
        if binding is not None:
            committer.internal(lambda txn: record(txn, binding), local_only=True)
        admit_observed(conn, committer.tenant_id, replica)


def admit_observed(conn, tenant, replica):
    previous = latest(conn, tenant)
    replica.admitted_targets = previous[1] if previous else {}


def valid(state):
    return (isinstance(state, dict) and set(state) == {"epoch", "cut", "history", "targets"}
            and type(state["epoch"]) is int and state["epoch"] > 0
            and type(state["cut"]) is int and state["cut"] >= 0
            and (state["history"] is None or isinstance(state["history"], str))
            and isinstance(state["targets"], dict) and set(state["targets"]).issubset(ROLES)
            and all((role == "mirror" and target is None) or
                    (isinstance(target, str) and len(target) == 64 and not set(target) - set("0123456789abcdef"))
                    for role, target in state["targets"].items()))


def without_history(entry):
    state = entry["replayable_state"]
    if "secondary_history" in state:
        return {**entry, "replayable_state": {k: v for k, v in state.items() if k != "secondary_history"}}
    return entry


def record(txn, binding):
    txn.conn.execute(
        "INSERT INTO canonical.secondary_binding (tenant_id, epoch, commit_position, committed_at, cut, history, targets)"
        " VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (tenant_id, epoch) DO NOTHING",
        (txn.tenant_id, binding["epoch"], txn.position, txn.committed_at, binding["cut"], binding["history"],
         Jsonb(binding["targets"])))


def available(conn):
    """Source-version archive stages can run before the custody migration."""
    return conn.execute("SELECT to_regclass('canonical.secondary_binding') IS NOT NULL").fetchone()[0]


def latest(conn, tenant):
    if not available(conn):
        return None
    return conn.execute(
        "SELECT epoch, targets, history FROM canonical.secondary_binding"
        " WHERE tenant_id = %s ORDER BY epoch DESC LIMIT 1", (tenant,)).fetchone()


def unlogged(conn, tenant, after):
    if not available(conn):
        return []
    return [{"epoch": epoch, "cut": cut, "history": history, "targets": targets}
            for epoch, cut, history, targets in conn.execute(
                "SELECT epoch, cut, history, targets FROM canonical.secondary_binding"
                " WHERE tenant_id = %s AND epoch > %s ORDER BY epoch", (tenant, after))]


class Tenure(NamedTuple):
    role: str
    target: str | None
    epoch: int
    start: int
    history: str | None
    end: int | None = None


def tenures(conn, tenant):
    ended, current = [], {}
    if not available(conn):
        return ended, current
    for epoch, cut, history, targets in conn.execute(
            "SELECT epoch, cut, history, targets FROM canonical.secondary_binding"
            " WHERE tenant_id = %s ORDER BY epoch", (tenant,)):
        for role, entry in list(current.items()):
            if targets.get(role) != entry.target or history != entry.history:
                if entry.target is not None:
                    ended.append(entry._replace(end=cut if history == entry.history else None))
                del current[role]
        for role, target in targets.items():
            current.setdefault(role, Tenure(role, target, epoch, cut, history))
    return ended, current


def enabled(conn, tenant):
    return conn.execute(
        "SELECT replica_enabled FROM canonical.backup_config WHERE tenant_id = %s"
        " ORDER BY revision_no DESC LIMIT 1", (tenant,)).fetchone() == (True,)


def inventory(conn, tenant):
    ended, current = tenures(conn, tenant)
    if not ended and not current:
        return []
    history, _ = conn.execute("SELECT * FROM upms_meta.archive_history(%s)", (tenant,)).fetchone()
    configured = "configured" if enabled(conn, tenant) else "disabled"
    return [{"target_id": entry.target, "role": entry.role, "epoch": entry.epoch,
             "state": "unproved" if entry.target is None else
             configured if current.get(entry.role) == entry
             and history == entry.history else "former",
             "coverage": "unknown" if entry.target is None else "possible",
             "through": entry.end if entry.role == "mirror" else None}
            for entry in [*ended, *current.values()]]
