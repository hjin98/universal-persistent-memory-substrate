"""Release records, release rights, barriers and exposure (D4 0.38 §13).

**Release rights** (§13.2) track a response from its eligibility check until
its send owner has written it:

    —          → held        hold():         records the barrier epochs of the scopes read
    held       → committed   commit():       epochs unchanged for every released item, read
                                             re-checked per item at the commit; the release
                                             record commits in the same transaction
    committed  → sending     begin_send():   refused with release_revoked if fenced
    sending    → sent        end_send()
    held, committed → fenced barrier():      a barrier commit with a newer epoch
    sending    → uncertain   connection_lost()
    sending, uncertain → aborted process_exited()
    held, committed → cancelled cancel()

A **barrier** advances the scope's barrier epoch and fences every older
``held`` or ``committed`` right over the scope in the same transaction, then
waits until no right over the scope is ``sending`` or ``uncertain``; at the
deadline (2 s, core §14.2) it fails with ``barrier_deadline_failed``. The
barrier's restriction stays committed and the request stays pending (§13.2,
reading I-3): the failure is about the acknowledgement fence, not the commit.

**Exposure** (§13.3): every write from a session carries one ancestry edge
``exposed_to_session_releases`` naming the session's context-sharing group and
the write's commit position; direct entry carries none.

Not here yet: the result's ``C_ref`` and ``E_ref`` and size-only accounting
entries (§13.1, §10.10), which need two release columns the schema adds after
the current review; and the ``revoked`` control on a fenced release's record.
These transitions are internal ``upmsd`` transactions, fenced like every
canonical write, but not client requests, so they carry no idempotency row.
"""
from __future__ import annotations

import datetime
import time
from dataclasses import dataclass
from typing import Callable

import psycopg
from psycopg.types.json import Jsonb

from . import authz, sessions
from .committer import Committer, Txn
from .errors import UpmsError
from .ids import new_id

BARRIER_DEADLINE_SECONDS = 2.0
OPEN_STATES = ("held", "committed")
BLOCKING_STATES = ("sending", "uncertain")


def _internal(committer: Committer, fn: Callable[[Txn], object]) -> object:
    """One fenced canonical transaction for an internal ``upmsd`` state change."""
    return committer.internal(fn)


def _epochs(conn: psycopg.Connection, tenant: str, scopes: list[str]) -> dict[str, int]:
    """Barrier epochs of the tenant's scopes; another tenant's scope is not found (F-I4-06)."""
    rows = conn.execute("SELECT scope_id, barrier_epoch FROM canonical.epoch"
                        " WHERE tenant_id = %s AND scope_id = ANY(%s)", (tenant, scopes)).fetchall()
    return {s: e for s, e in rows}


def _state(conn: psycopg.Connection, tenant: str, right_id: str, lock: bool = True):
    row = conn.execute("SELECT state, release_scope_set, barrier_epochs_at_check, release_id"
                       " FROM canonical.release_right WHERE right_id = %s AND tenant_id = %s"
                       + (" FOR UPDATE" if lock else ""), (right_id, tenant)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    return row


def _move(conn: psycopg.Connection, tenant: str, right_id: str, frm: tuple[str, ...], to: str) -> str:
    state = _state(conn, tenant, right_id)[0]
    if state not in frm:
        return state
    conn.execute("UPDATE canonical.release_right SET state = %s WHERE right_id = %s", (to, right_id))
    return to


@dataclass(frozen=True)
class Held:
    right_id: str
    epochs: dict[str, int]


def hold(committer: Committer, *, scopes: list[str], connection_id: str, process_id: str,
         deadline_seconds: float = 30.0) -> Held:
    """Take a release right at the eligibility check, recording the scopes' barrier epochs."""
    right = new_id()
    for s in scopes:
        committer.check_open(s)                          # contained at start-up (F-I6-04)

    def fn(txn: Txn) -> Held:
        epochs = _epochs(txn.conn, txn.tenant_id, scopes)
        if set(epochs) != set(scopes):
            raise UpmsError("not_found_or_unauthorized")
        txn.insert("release_right", {
            "right_id": right, "send_owner_connection": connection_id,
            "send_owner_process": process_id, "release_scope_set": sorted(scopes),
            "barrier_epochs_at_check": epochs, "state": "held",
            "deadline": txn.committed_at + datetime.timedelta(seconds=deadline_seconds)})
        return Held(right, epochs)

    return _internal(committer, fn)


def commit(committer: Committer, held: Held, *, caller: authz.Caller, operation: str,
           items: list[str], plan_ref: str | None = None) -> dict:
    """Commit the release record for ``items`` (record revisions) under ``held`` (§13.1, §13.2).

    Each item must still be readable by the caller at this commit; an item that
    fails is removed. If a recorded barrier epoch has moved, every item is
    revalidated against the current state (which this read already is) and the
    right records the current epochs. A right that is no longer ``held`` (for
    example fenced) cannot commit: ``release_revoked``. If the release record
    cannot commit, the caller gets ``release_unavailable`` and nothing else.
    """
    try:
        return _internal(committer, lambda txn: _commit(txn, held, caller, operation, items, plan_ref))
    except UpmsError:
        raise
    except psycopg.Error:
        raise UpmsError("release_unavailable") from None


def _commit(txn: Txn, held: Held, caller: authz.Caller, operation: str, items: list[str],
            plan_ref: str | None) -> dict:
    state, scopes, recorded, _ = _state(txn.conn, txn.tenant_id, held.right_id)
    if state != "held":
        raise UpmsError("release_revoked")
    for s in scopes:
        txn._committer.check_open(s)
    # The recipient belongs to this tenant, with or without a session (F-I8-02); a session must
    # be the caller's own.
    txn._committer.require_local(txn.conn, principal=caller.principal, session=caller.session_id)
    if caller.session_id is not None and txn.conn.execute(
            "SELECT 1 FROM canonical.session WHERE session_id = %s AND principal_id = %s",
            (caller.session_id, caller.principal)).fetchone() is None:
        raise UpmsError("not_found_or_unauthorized")
    same_tenant = {r[0] for r in txn.conn.execute(
        "SELECT revision_id FROM canonical.record WHERE tenant_id = %s AND revision_id = ANY(%s)",
        (txn.tenant_id, items))}
    released = [i for i in items if i in same_tenant and "r" in authz.rights_on(txn.conn, caller, i)]
    item_scopes = {r[0] for r in txn.conn.execute(
        "SELECT DISTINCT home_scope FROM canonical.record WHERE revision_id = ANY(%s)", (released,))}
    if not item_scopes <= set(scopes):
        raise UpmsError("release_unavailable")       # an item outside the right's scopes
    current = _epochs(txn.conn, txn.tenant_id, list(scopes))
    if current != recorded:
        # The epochs moved since the check: the read above is the revalidation (§13.2).
        txn.conn.execute("UPDATE canonical.release_right SET barrier_epochs_at_check = %s"
                         " WHERE right_id = %s", (Jsonb(current), held.right_id))
    release_id = new_id()
    scope_of_record = sorted(scopes)[0]
    txn.insert("record", {"revision_id": release_id, "logical_id": release_id, "kind": "release",
                          "home_scope": scope_of_record, "owner": caller.principal, "schema_version": 1,
                          "source_classes": ["M"] if caller.session_id else ["A"]})
    txn.insert("release", {"release_id": release_id, "principal": caller.principal,
                           "session_id": caller.session_id, "operation": operation,
                           "plan_ref": plan_ref, "released_revisions": released})
    txn.conn.execute("UPDATE canonical.release_right SET state = 'committed', release_id = %s"
                     " WHERE right_id = %s", (release_id, held.right_id))
    return {"release_id": release_id, "released": released,
            "withheld": [i for i in items if i not in released], "position": txn.position}


def begin_send(committer: Committer, right_id: str) -> None:
    """The send owner asks to write; refused with ``release_revoked`` once fenced (§13.2)."""
    def fn(txn: Txn) -> None:
        # A right over a scope contained at start-up may not begin sending (F-I7-01).
        _, scopes, _, _ = _state(txn.conn, txn.tenant_id, right_id)
        for s in scopes:
            committer.check_open(s)
        state = _move(txn.conn, txn.tenant_id, right_id, ("committed",), "sending")
        if state == "fenced":
            raise UpmsError("release_revoked")
        if state != "sending":
            raise UpmsError("release_unavailable")
    _internal(committer, fn)


def end_send(committer: Committer, right_id: str) -> None:
    _internal(committer, lambda txn: _move(txn.conn, txn.tenant_id, right_id, ("sending",), "sent"))


def connection_lost(committer: Committer, right_id: str) -> None:
    _internal(committer, lambda txn: _move(txn.conn, txn.tenant_id, right_id, ("sending",), "uncertain"))


def process_exited(committer: Committer, right_id: str) -> None:
    _internal(committer, lambda txn: _move(txn.conn, txn.tenant_id, right_id, BLOCKING_STATES, "aborted"))


def cancel(committer: Committer, right_id: str) -> None:
    _internal(committer, lambda txn: _move(txn.conn, txn.tenant_id, right_id, OPEN_STATES, "cancelled"))


@dataclass(frozen=True)
class Fence:
    """What a barrier's committing transaction fenced, and its cutoff: the barrier epoch each
    scope reaches with this barrier. Only rights recorded below the cutoff are older (§13.2)."""

    fenced: list[str]
    cutoff: dict[str, int]


def fence(txn: Txn, scopes: list[str]) -> Fence:
    """In a barrier's committing transaction: advance the scopes' barrier epochs and fence every
    ``held`` or ``committed`` right over them recorded at an older epoch (§13.2)."""
    for s in scopes:
        txn.advance_epoch(s, evidence=False, barrier=True)   # applied when the transaction finishes
    current = _epochs(txn.conn, txn.tenant_id, scopes)
    cutoff = {s: e + 1 for s, e in current.items()}           # the epoch this barrier establishes
    fenced = []
    for right, rscopes, recorded in txn.conn.execute(
            "SELECT right_id, release_scope_set, barrier_epochs_at_check FROM canonical.release_right"
            " WHERE tenant_id = %s AND state IN ('held', 'committed') FOR UPDATE",
            (txn.tenant_id,)).fetchall():
        if any(s in rscopes and recorded.get(s, -1) < cutoff[s] for s in cutoff):
            txn.conn.execute("UPDATE canonical.release_right SET state = 'fenced' WHERE right_id = %s",
                             (right,))
            fenced.append(right)
    return Fence(fenced, cutoff)


def wait_for_senders(committer: Committer, cutoff: dict[str, int],
                     deadline_seconds: float = BARRIER_DEADLINE_SECONDS,
                     clock=time.monotonic, sleep=time.sleep) -> None:
    """After the barrier commits: wait until no right **older than the barrier** (recorded below
    its cutoff epoch) over its scopes is sending or uncertain (§13.2; F-I7-03). Rights taken
    after the barrier do not hold it up.

    At the deadline raises ``barrier_deadline_failed``; the barrier's restriction is
    already committed and stays so, and the caller's request stays pending.
    """
    end = clock() + deadline_seconds
    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        while True:
            busy = sum(c.execute(
                "SELECT count(*) FROM canonical.release_right WHERE tenant_id = %s"
                " AND state IN ('sending', 'uncertain') AND release_scope_set ? %s"
                " AND (barrier_epochs_at_check ->> %s)::bigint < %s",
                (committer.tenant_id, scope, scope, epoch)).fetchone()[0]
                for scope, epoch in cutoff.items())
            if busy == 0:
                return
            if clock() >= end:
                raise UpmsError("barrier_deadline_failed")
            sleep(0.02)


def exposure_edge(txn: Txn, child_revision: str, session_id: str) -> None:
    """The write's single exposure edge: everything released to its session's group up to
    this commit position (§13.3; reading R-7)."""
    if txn.conn.execute("SELECT 1 FROM canonical.record WHERE revision_id = %s AND tenant_id = %s",
                        (child_revision, txn.tenant_id)).fetchone() is None:
        raise UpmsError("not_found_or_unauthorized")
    group = sessions.group_of(txn.conn, session_id, txn.position, txn.tenant_id)
    if group is None:
        raise UpmsError("not_found_or_unauthorized")      # a session of another tenant (F-I5-05)
    txn.insert("ancestry_edge", {"child_revision": child_revision,
                                 "parent_ref": f"releases:{group}@{txn.position}",
                                 "edge_kind": "exposed_to_session_releases"})


def releases_covered(conn: psycopg.Connection, group: str, up_to_position: int, tenant: str) -> list[str]:
    """The releases an exposure edge covers: those of ``tenant`` to sessions of the group, at or
    before the position, in that tenant's position sequence (F-I5-05)."""
    return [r[0] for r in conn.execute(
        "SELECT r.release_id FROM canonical.release r JOIN canonical.session_group_history g"
        "   ON g.session_id = r.session_id AND g.tenant_id = r.tenant_id"
        " WHERE r.tenant_id = %s AND g.group_id = %s AND r.commit_position <= %s"
        "   AND g.from_position <= r.commit_position"
        "   AND NOT EXISTS (SELECT 1 FROM canonical.session_group_history g2"
        "                   WHERE g2.session_id = g.session_id AND g2.from_position > g.from_position"
        "                     AND g2.from_position <= r.commit_position)"
        " ORDER BY r.commit_position", (tenant, group, up_to_position)).fetchall()]
