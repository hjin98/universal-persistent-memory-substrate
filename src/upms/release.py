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
waits for older rights over the affected scopes in ``sending`` or ``uncertain``. A removal also
waits for the holders in this daemon, and a language-tag correction for those that used an index key of the scope.
At the deadline (2 s, core §14.2) it fails with ``barrier_deadline_failed``. The
barrier's restriction stays committed and the request stays pending (§13.2,
reading I-3): the failure is about the acknowledgement fence, not the commit.
The one deadline runs from the last moment known to be before the barrier commit, on a retry and after a
restart too, and covers the workers below. What ended after it ended too late, however late or early it is
seen; so did what is not known to have ended before it. Until every
such right is settled, no new right over the scope is held: ``hold`` waits and then fails with
``release_unavailable``. The barrier leaves its epoch, its time and its first answer in the rights it waits
for (under ``barrier``, ``barrier_at`` and ``barrier_answer`` in ``barrier_epochs_at_check``), so this holds on
a retry and after a restart.

**Worker leases** (§13.2, Amendment 4). An index attempt that is given keys is one more row
that a barrier waits for: ``sending`` from the transaction that begins the attempt, before any
reply, with its worker's process identity, its scope and its epoch. The leases it is given are
recorded in the row too (under ``leases``): how many there were, and which keys are held until when.

    —          → sending     register_worker()
    sending    → sent        end_worker():   the attempt ended and no barrier revoked it
    sending    → sent        worker_dropped(): the bound process acknowledged that barrier
    sending    → aborted     settle_exited(): the bound process has exited

**Exposure** (§13.3): every write from a session carries one ancestry edge
``exposed_to_session_releases`` naming the session's context-sharing group and
the write's commit position; direct entry carries none.

**Accounting** (§13.1, §10.10; schema version 7). A release record carries the result's
``C_ref`` and ``E_ref`` in the reference tokens its ``size_unit`` names, and the session task
whose returned-content allowance it draws down. The draw-down is checked in the release's own
transaction under the task's lock (a transaction-scoped advisory lock), so the committed content of one task
never exceeds its allowance; a release that would overdraw it is refused with ``Overdrawn``
and reassembled by its caller under the new remainder. A response without memory content
commits a **size-only entry** (``account``): no item, ``C_ref`` 0, its ``E_ref``.

**Revocation** (§13.2). A barrier that fences a right whose release record has committed adds
an attributed ``release_revocation`` control naming that release.

These transitions are internal ``upmsd`` transactions, fenced like every
canonical write, but not client requests, so they carry no idempotency row.
"""
from __future__ import annotations

import contextvars
import datetime
import math
import threading
import time
from dataclasses import dataclass
from typing import Callable

import psycopg
from psycopg.types.json import Jsonb

from .db.serving import connect
from . import authz, crypto, process, sessions
from .committer import Barrier, Committer, Txn, lease_inventory
from .errors import UpmsError
from .ids import new_id

BARRIER_DEADLINE_SECONDS = 2.0
LAST_LOOK_SECONDS = 1.0     # for a wait that begins when its barrier's deadline is near or past
ANSWER_WRITE_SECONDS = 0.05  # to record the verdict after the cutoff, with no more time to clear it
OPEN_STATES = ("held", "committed")
BLOCKING_STATES = ("sending", "uncertain")
WORKER = "worker:"          # the send owner's connection of a worker attempt's row


def _internal(committer: Committer, fn: Callable[[Txn], object], *, answer: bool = False) -> object:
    """One fenced canonical transaction for an internal ``upmsd`` state change. With the commit of an ``answer`` its
    bytes are finished, so that needs the time of what it holds. Nothing else here holds any (D4 §15)."""
    try:
        return committer.internal(fn, apart=not answer)
    except UpmsError as error:
        if error.code != "replica_unavailable":
            raise
        raise UpmsError("release_unavailable") from None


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


def _move(txn: Txn, right_id: str, frm: tuple[str, ...], to: str) -> str:
    state, _, recorded, _ = _state(txn.conn, txn.tenant_id, right_id)
    if state not in frm:
        return state
    txn.conn.execute("UPDATE canonical.release_right SET state = %s WHERE right_id = %s", (to, right_id))
    if to not in BLOCKING_STATES and "barrier" in recorded:
        txn._committer.note_ended(txn.conn, right_id)
    return to


@dataclass(frozen=True)
class Sizes:
    """A result's parts in reference tokens, and the unit they are counted in (§10.10).

    ``c_ref`` is the memory text; ``g_ref`` the structure around it, for a result that counts
    the two apart (a search answer, D-186, I-213), else 0, its whole content being ``c_ref``."""

    c_ref: int
    e_ref: int
    unit: str
    g_ref: int = 0


@dataclass(frozen=True)
class Allowance:
    """The session task a release draws from, and the allowance a new task starts with."""

    task_key: str
    initial: int
    legacy_key: str | None = None
    approved_content: int = 0


class Overdrawn(Exception):
    """The release would take the task past its allowance; ``remaining`` is what is left."""

    def __init__(self, remaining: int) -> None:
        self.remaining = remaining


class _FenceOpen(Exception):
    """A barrier over a scope still waits for a send owner or a worker; ``began`` is its commit."""

    def __init__(self, began: float) -> None:
        self.began = began


class Reassemble(Exception):
    """The response must be assembled again. ``args`` may hold the refusal to give if no attempt is left."""


class RetryReply(Exception):
    """A barrier committed before the provisional reply's size-only entry."""


def allowance_remaining(conn: psycopg.Connection, tenant: str, session_id: str, allowance: Allowance,
                        txn: Txn | None = None) -> int:
    """What is left of the task's returned-content allowance: its grant less every committed
    release's ``C_ref`` and structure part for the task (D-186). Inside a release's transaction (``txn``) the task's row is
    created if new and locked, so concurrent releases of one task draw down one after another
    (§10.10)."""
    keys = [allowance.task_key]
    if allowance.legacy_key is not None:
        keys.append(allowance.legacy_key)
    if txn is not None:
        # Serialize the check and debit. Historical grants remain append-only.
        txn.conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                         (f"upms/task_allowance|{tenant}|{session_id}|{allowance.task_key}",))
    row = conn.execute("SELECT content_ref_tokens FROM canonical.task_allowance WHERE tenant_id = %s"
                       " AND session_id = %s AND task_key = ANY(%s) AND content_ref_tokens IS NOT NULL"
                       " ORDER BY (task_key = %s) DESC LIMIT 1",
                       (tenant, session_id, keys, allowance.task_key)).fetchone()
    granted = allowance.initial if row is None else row[0]
    if txn is not None:
        txn.conn.execute(
            "INSERT INTO canonical.task_allowance (tenant_id, session_id, task_key, commit_position,"
            " committed_at, content_ref_tokens) VALUES (%s, %s, %s, %s, %s, %s)"
            " ON CONFLICT (tenant_id, session_id, task_key) DO UPDATE"
            " SET content_ref_tokens = EXCLUDED.content_ref_tokens"
            " WHERE canonical.task_allowance.content_ref_tokens IS NULL",
            (tenant, session_id, allowance.task_key, txn.position, txn.committed_at, granted))
    spent = conn.execute("SELECT coalesce(sum(coalesce(c_ref, 0) + g_ref), 0) FROM canonical.release"
                         " WHERE tenant_id = %s"
                         " AND session_id = %s AND task_key = ANY(%s)",
                         (tenant, session_id, keys)).fetchone()[0]
    return max(0, granted - int(spent)) + allowance.approved_content


@dataclass(frozen=True)
class Held:
    right_id: str
    epochs: dict[str, int]


def _check_open(conn: psycopg.Connection, committer: Committer, scopes: list[str], caller: authz.Caller | None,
                preview_ref: str | None) -> None:
    """Refuse a scope contained at start-up (F-I6-04, F-I7-01), except to the page of a reissued deletion's own
    preview, in the scope of its old entry (§14.6; F-B24-12)."""
    if committer.contained.keys().isdisjoint(scopes):
        return
    reissued = committer.reissued_preview(conn, preview_ref, caller) if preview_ref is not None else None
    for s in scopes:
        if s != reissued:
            committer.check_open(s)


def hold(committer: Committer, *, scopes: list[str], connection_id: str, process_id: str,
         deadline_seconds: float = 30.0, proactive: bool = False, caller: authz.Caller | None = None,
         deletion_preview_ref: str | None = None, reader=None) -> Held:
    """Take a release right at the eligibility check, recording the scopes' barrier epochs.

    An unfinished barrier over a scope blocks the right (§13.2). The wait uses the barrier's
    deadline and returns ``release_unavailable`` if it expires. A later barrier fences the right."""
    right = new_id()
    if committer.contained:
        with connect(committer.conninfo, autocommit=True) as c:
            _check_open(c, committer, scopes, caller, deletion_preview_ref)

    def fn(txn: Txn) -> Held:
        epochs = _epochs(txn.conn, txn.tenant_id, scopes)
        if set(epochs) != set(scopes):
            raise UpmsError("not_found_or_unauthorized")
        if cutoff := _open_fences(txn.conn, committer, scopes):
            raise _FenceOpen(min(b.began for b in _barriers_of(txn.conn, committer, cutoff)))
        txn.insert("release_right", {
            "right_id": right, "send_owner_connection": connection_id,
            "send_owner_process": process_id, "release_scope_set": sorted(scopes),
            "barrier_epochs_at_check": epochs, "state": "held", "proactive": proactive,
            "deadline": txn.committed_at + datetime.timedelta(seconds=deadline_seconds)})
        if reader is not None:
            reader.scopes = reader.scopes.union(epochs)
        return Held(right, epochs)

    started = time.monotonic()
    while True:
        try:
            return _internal(committer, fn)
        except _FenceOpen as fence_open:
            waited = time.monotonic() - min(started, fence_open.began)
        if not settle_exited(committer, scopes):
            if waited >= BARRIER_DEADLINE_SECONDS:
                raise UpmsError("release_unavailable")
            time.sleep(0.02)


def _open_fences(conn: psycopg.Connection, committer: Committer, scopes: list[str] | None = None) -> dict[str, int]:
    """The scopes a barrier has committed over and still waits for, with its epoch; under the commit
    lock. The table grows with every release, so it is read only for a scope that
    ``committer.fences`` cannot rule out: at the first use after a start, and after a barrier."""
    if committer.fences is not None and not any(s in committer.fences for s in (scopes or committer.fences)):
        return {}
    found = {s: e for s, e in conn.execute(
        "SELECT b.scope, max(b.epoch::bigint) FROM canonical.release_right,"
        " jsonb_each_text(barrier_epochs_at_check -> 'barrier') b(scope, epoch)"
        " WHERE tenant_id = %s AND state IN ('sending', 'uncertain') GROUP BY 1", (committer.tenant_id,))}
    committer.fences = dict(found)
    return {s: e for s, e in found.items() if scopes is None or s in scopes}


def _barriers_of(conn: psycopg.Connection, committer: Committer, cutoff: dict[str, int]) -> list[Barrier]:
    """Read each barrier's start and first answer from the rights it waited for."""
    found = []
    for scope, epoch in cutoff.items():
        key, barrier = f"{scope}:{epoch}", Barrier(-math.inf, [])
        for right, at, answered in conn.execute(
                "SELECT right_id, barrier_epochs_at_check -> 'barrier_at' ->> %s,"
                " barrier_epochs_at_check -> 'barrier_answer' ? %s FROM canonical.release_right"
                " WHERE tenant_id = %s AND barrier_epochs_at_check -> 'barrier_at' ? %s",
                (key, key, committer.tenant_id, key)):
            barrier.rights.append(right)
            barrier.answered |= bool(answered)
            boot, _, time_of = (at or "").partition(" ")
            try:
                began = float(time_of) if boot == process.boot() else -math.inf
            except ValueError:
                began = -math.inf
            if began <= time.monotonic():           # neither in the future nor "nan"
                barrier.began = max(barrier.began, began)
        found.append(barrier)
    return found


@dataclass(frozen=True)
class Settled:
    """What ``settle_exited`` did: the rights it ended, and those ``left`` that may still go out. ``left`` is
    ``None`` if the commit lock was not had, so that nothing is known. True if it ended one."""
    ended: int
    left: int | None

    def __bool__(self) -> bool:
        return self.ended > 0


def settle_exited(committer: Committer, scopes: list[str], until: float | None = None) -> Settled:
    """Abort the blocking rights over ``scopes`` whose process is shown to have exited. The row names
    the process, so this also settles the rights of an earlier run of ``upmsd``. No statement and no
    wait for the commit lock goes beyond ``until``, on the monotonic clock."""
    until = until or time.monotonic() + BARRIER_DEADLINE_SECONDS

    def bound() -> str:
        return str(max(1, int((until - time.monotonic()) * 1000)))

    with connect(committer.conninfo, autocommit=True, connect_timeout=2) as c:
        c.execute("SELECT set_config('statement_timeout', %s, false)", (bound(),))
        rows = c.execute("SELECT right_id, send_owner_process FROM canonical.release_right"
                         " WHERE tenant_id = %s AND state IN ('sending', 'uncertain')"
                         " AND release_scope_set ?| %s", (committer.tenant_id, scopes)).fetchall()
    gone = {right: owner for right, owner in rows if process.exited(owner)}

    def settle(txn: Txn) -> None:
        txn.conn.execute("SELECT set_config('statement_timeout', %s, true)", (bound(),))
        for right in gone:
            _move(txn, right, BLOCKING_STATES, "aborted")

    if not gone:
        return Settled(0, len(rows))
    if not committer._commit_lock.acquire(timeout=max(0, until - time.monotonic())):
        return Settled(0, None)
    try:
        _internal(committer, settle)
        for owner in gone.values():
            committer.worker_held.pop(owner, None)
    finally:
        committer._commit_lock.release()
    return Settled(len(gone), len(rows) - len(gone))


# ------------------------------------------------------------------ worker leases (§13.2, Amendment 4)

def register_worker(txn: Txn, *, attempt: str, segment: str, process_id: str, scope: str, epoch: int) -> None:
    """In the transaction that begins an index attempt: its process and epoch, before any reply."""
    txn.insert("release_right", {
        "right_id": attempt, "send_owner_connection": WORKER + segment, "send_owner_process": process_id,
        "release_scope_set": [scope], "state": "sending",
        "barrier_epochs_at_check": {scope: epoch, "leases": {"count": 0, "held": []}},
        "proactive": False, "deadline": txn.committed_at + datetime.timedelta(seconds=60)})


def register_lease(committer: Committer, attempt: str, process_id: str, current: Callable[[], None], key: dict) -> int:
    """Authorize and register one lease of ``attempt`` as one operation: no barrier commits between
    ``current``, which refuses an older epoch, and the lease's number. An attempt that has ended
    gets no further lease. Returns that number.

    The attempt's row gets the count and the ``key`` (ID, version, kind, and until when) before the
    key can leave ``upmsd``, so both outlive it. Leases that the worker has let go leave the row
    here, and no other does: a stopped worker still holds one whose time is over (F-B62-05).
    The write takes no commit position: it changes no canonical content."""
    with committer._commit_lock:
        current()
        conn = committer._connection()
        with crypto.transaction(conn):
            conn.execute("SET LOCAL synchronous_commit = local")
            row = conn.execute(
                "SELECT barrier_epochs_at_check -> 'leases' FROM canonical.release_right WHERE tenant_id = %s"
                " AND right_id = %s AND send_owner_process = %s AND state = 'sending' FOR UPDATE",
                (committer.tenant_id, attempt, process_id)).fetchone()
            known = lease_inventory(row[0]) if row else None
            if known is None:
                raise UpmsError("forbidden", reason="index_attempt")
            count = known[0] + 1
            held = [lease for lease in known[1]
                    if not committer.let_go(process_id, attempt, lease["lease"], known[0])] + [{**key, "lease": count}]
            if conn.execute(
                    "UPDATE canonical.release_right SET barrier_epochs_at_check = barrier_epochs_at_check ||"
                    " jsonb_build_object('leases', %s::jsonb) WHERE right_id = %s AND EXISTS (SELECT 1 FROM"
                    " upms_meta.committer WHERE tenant_id = %s AND generation = %s)",
                    (Jsonb({"count": count, "held": held}), attempt, committer.tenant_id,
                     committer.generation)).rowcount != 1:
                raise UpmsError("fenced")
        return count


_REVOKED = ("(SELECT max(epoch::bigint) FROM jsonb_each_text(barrier_epochs_at_check -> 'barrier') b(scope, epoch)),"
            " barrier_epochs_at_check -> 'leases'")


def _registered(leases) -> int | None:
    """The number of an attempt's last registered lease; None where its row does not show it."""
    known = lease_inventory(leases)
    return None if known is None else known[0]


def _worker_row(conn: psycopg.Connection, tenant: str, attempt: str, process_id: str):
    """The barrier epoch that revoked the attempt, or None, and the number of its last registered
    lease; only for the process bound to it."""
    row = conn.execute(
        "SELECT state, " + _REVOKED + " FROM canonical.release_right WHERE tenant_id = %s AND right_id = %s AND send_owner_process = %s"
        " AND starts_with(send_owner_connection, %s) FOR UPDATE", (tenant, attempt, process_id, WORKER)).fetchone()
    if row is None:
        raise UpmsError("forbidden", reason="index_attempt")
    return row[0], row[1], _registered(row[2])


def end_worker(committer: Committer, attempt: str, process_id: str) -> bool:
    """The attempt ended. False where a barrier has revoked its leases: only the acknowledgement of
    that barrier, or the process's exit, clears them."""
    def fn(txn: Txn) -> bool:
        state, barrier, _ = _worker_row(txn.conn, txn.tenant_id, attempt, process_id)
        if state in BLOCKING_STATES and barrier is not None:
            return False
        _move(txn, attempt, BLOCKING_STATES, "sent")
        return True
    return _internal(committer, fn)


def revoked_workers(conn: psycopg.Connection, committer: Committer, process_id: str) -> list[dict]:
    """The attempts of this process that a barrier revoked: its epoch and the affected leases, by the
    number of the last one (none is registered after the barrier commit). Without that number only the
    process's exit clears the attempt."""
    if committer.fences is None or committer.fences:
        with committer._commit_lock:
            _open_fences(conn, committer)
    if not committer.fences:
        return []
    return [{"attempt": attempt, "epoch": epoch, "leases": _registered(leases)}
            for attempt, epoch, leases in conn.execute(
                "SELECT right_id, " + _REVOKED + " FROM canonical.release_right"
                " WHERE tenant_id = %s AND send_owner_process = %s AND state IN ('sending', 'uncertain')"
                " AND starts_with(send_owner_connection, %s) AND barrier_epochs_at_check ? 'barrier'",
                (committer.tenant_id, process_id, WORKER))]


def worker_dropped(committer: Committer, attempt: str, process_id: str, *, epoch: int, leases: int) -> None:
    """The drop acknowledgement: from the bound process, for this barrier epoch and its leases."""
    def fn(txn: Txn) -> None:
        state, barrier, registered = _worker_row(txn.conn, txn.tenant_id, attempt, process_id)
        if state not in BLOCKING_STATES or barrier is None or barrier != epoch or registered is None or registered != leases:
            raise UpmsError("revision_conflict", reason="e1_barrier")
        _move(txn, attempt, BLOCKING_STATES, "sent")
    _internal(committer, fn)


_DELETION_METADATA_OPERATIONS = {"delete_preview", "delete_confirm", "cancel_deletion", "deletion_status"}


def commit(committer: Committer, held: Held, *, caller: authz.Caller, operation: str,
           items: list[str], plan_ref: str | None = None, release_id: str | None = None,
           sizes: Sizes | None = None, allowance: Allowance | None = None,
           require_all: bool = False, hub_lines: list[str] | None = None,
           key_offer_ref: str | None = None, validate: Callable | None = None,
           deletion_preview_ref: str | None = None, inspection_items: frozenset[str] = frozenset(),
           spans: tuple | list = (), search_home_scope: str | None = None,
           prepare_sizes: Callable | None = None, rebuild: bool = False,
           removed_items: frozenset[str] = frozenset(), deletion_metadata: frozenset[str] = frozenset()) -> dict:
    """Commit the release record for ``items`` (record revisions) under ``held`` (§13.1, §13.2).

    Each item must still be readable by the caller at this commit; an item that
    fails is removed. If a recorded barrier epoch has moved, every item is
    revalidated against the current state (which this read already is) and the
    right records the current epochs. A right that is no longer ``held`` (for
    example fenced) cannot commit: ``release_revoked``. If the release record
    cannot commit, the caller gets ``release_unavailable`` and nothing else.

    An agent-facing result passes its pre-allocated ``release_id`` (its envelope names it),
    its ``sizes`` and its task ``allowance``, and ``require_all``: an item failing its read then
    raises ``Reassemble`` instead of being removed, since the response already carries it, and
    a release that would overdraw the allowance raises ``Overdrawn``. A caller that can ``rebuild``
    its response under a new right gets ``Reassemble`` for a fenced one.
    """
    try:
        return _internal(committer, lambda txn: _commit(txn, held, caller, operation, items, plan_ref,
                                                        release_id, sizes, allowance, require_all,
                                                        hub_lines, key_offer_ref, validate, deletion_preview_ref,
                                                        inspection_items, spans, search_home_scope, prepare_sizes, rebuild,
                                                        removed_items, deletion_metadata),
                         answer=True)
    except UpmsError:
        raise
    except psycopg.Error:
        raise UpmsError("release_unavailable") from None


def _commit(txn: Txn, held: Held, caller: authz.Caller, operation: str, items: list[str],
            plan_ref: str | None, release_id: str | None, sizes: Sizes | None,
            allowance: Allowance | None, require_all: bool, hub_lines: list[str] | None,
            key_offer_ref: str | None, validate: Callable | None, deletion_preview_ref: str | None,
            inspection_items: frozenset[str], spans, search_home_scope, prepare_sizes, rebuild,
            removed_items, deletion_metadata=frozenset()) -> dict:
    state, scopes, recorded, _ = _state(txn.conn, txn.tenant_id, held.right_id)
    if rebuild and state == "fenced":
        raise Reassemble()
    if state != "held":
        raise UpmsError("release_revoked")
    _check_open(txn.conn, txn._committer, scopes, caller, deletion_preview_ref)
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
    # The final eligibility check is the complete one: rights, then containment (§14.6; F-I8B-01).
    inspection = authz.Caller(caller.principal, caller.session_id, "inspection")
    if deletion_metadata and (validate is None or operation not in _DELETION_METADATA_OPERATIONS
                              or not authz.pilot_owner(txn.conn, txn.tenant_id, caller)):
        raise Reassemble()
    # One look at all: the preview of a large deletion names about 80,000 records in one reply (§12.6).
    readable = authz.readable_revisions(
        txn.conn, caller, same_tenant - deletion_metadata - removed_items - inspection_items)

    def permitted(ref):
        if ref in deletion_metadata:
            return True                         # the deletion projection validates these below
        if ref in removed_items:
            return authz.deleted_link(txn.conn, caller, ref)
        return authz.readable(txn.conn, inspection, ref) if ref in inspection_items else ref in readable

    released = [i for i in items if i in same_tenant and permitted(i)]
    if require_all and len(released) != len(items):
        raise Reassemble()
    item_scopes = {r[0] for r in txn.conn.execute(
        "SELECT DISTINCT home_scope FROM canonical.record WHERE revision_id = ANY(%s)", (released,))}
    if not item_scopes <= set(scopes):
        raise UpmsError("release_unavailable")       # an item outside the right's scopes
    current = _epochs(txn.conn, txn.tenant_id, list(scopes))
    if current != recorded:
        if search_home_scope is not None:
            raise Reassemble()
        # The epochs moved since the check: the read above is the revalidation (§13.2).
        txn.conn.execute("UPDATE canonical.release_right SET barrier_epochs_at_check = %s"
                         " WHERE right_id = %s", (Jsonb(current), held.right_id))
    if validate is not None:
        validate(txn)
    if prepare_sizes is not None:
        sizes = prepare_sizes(txn)
    if allowance is not None:
        if caller.session_id is None or sizes is None:
            raise ValueError("a task allowance belongs to a session's sized release")
        left = allowance_remaining(txn.conn, txn.tenant_id, caller.session_id, allowance, txn)
        if sizes.c_ref + sizes.g_ref > left:
            raise Overdrawn(left)
    release_id = release_id or new_id()
    write_spans = [(rev, start, end) for rev, start, end in spans if rev in released]
    home = min(scopes) if scopes else search_home_scope
    _release_row(txn, release_id, home, caller, operation, "content", released, plan_ref,
                 sizes, allowance, hub_lines, key_offer_ref, deletion_preview_ref, write_spans)
    txn.conn.execute("UPDATE canonical.release_right SET state = 'committed', release_id = %s"
                     " WHERE right_id = %s", (release_id, held.right_id))
    return {"release_id": release_id, "released": released,
            "withheld": [i for i in items if i not in released], "position": txn.position}


def _release_row(txn: Txn, release_id: str, home_scope: str, caller: authz.Caller, operation: str,
                 kind: str, released: list[str], plan_ref: str | None, sizes: Sizes | None,
                 allowance: Allowance | None, hub_lines: list[str] | None = None,
                 key_offer_ref: str | None = None, deletion_preview_ref: str | None = None, spans=()) -> None:
    txn.insert("record", {"revision_id": release_id, "logical_id": release_id, "kind": "release",
                          "home_scope": home_scope, "owner": caller.principal, "schema_version": 1,
                          "source_classes": ["M"] if caller.session_id else ["A"]})
    row = {"release_id": release_id, "principal": caller.principal, "session_id": caller.session_id,
           "operation": operation, "plan_ref": plan_ref, "released_revisions": released,
           "entry_kind": kind,
           "released_spans": Jsonb([{"revision_id": rev, "bytes": [start, end]}
                                    for rev, start, end in sorted(set(spans)) if 0 <= start < end])}
    if hub_lines:
        row["released_hub_lines"] = hub_lines
    if key_offer_ref is not None:
        row["key_offer_ref"] = key_offer_ref
    if deletion_preview_ref is not None:
        row["deletion_preview_ref"] = deletion_preview_ref
    if sizes is not None:
        row.update(c_ref=sizes.c_ref, e_ref=sizes.e_ref, size_unit=sizes.unit, g_ref=sizes.g_ref)
    if allowance is not None:
        row["task_key"] = allowance.task_key
    txn.insert("release", row)


def account(committer: Committer, *, caller: authz.Caller, operation: str, home_scope: str,
            release_id: str, e_ref: int, unit: str, allowance: Allowance | None = None,
            validate: Callable | None = None, deletion_preview_ref: str | None = None,
            key_offer_ref: str | None = None, answer: bool = True) -> dict:
    """A size-only accounting entry for a result without memory content (§13.1): no item,
    ``C_ref`` 0 and the envelope's ``E_ref``. If it cannot commit, the caller gets
    ``release_unavailable`` and nothing else, or for an ``answer`` that is late the refusal for time."""
    def fn(txn: Txn) -> dict:
        txn._committer.require_local(txn.conn, principal=caller.principal, session=caller.session_id)
        if validate is not None:
            validate(txn)
        _release_row(txn, release_id, home_scope, caller, operation, "size_only", [], None,
                     Sizes(0, e_ref, unit), allowance if caller.session_id is not None else None,
                     deletion_preview_ref=deletion_preview_ref, key_offer_ref=key_offer_ref)
        return {"release_id": release_id, "position": txn.position}
    try:
        return _internal(committer, fn, answer=answer)
    except UpmsError as error:
        if validate is not None or isinstance(error, crypto.LeaseEnded):
            raise
        raise UpmsError("release_unavailable") from None
    except psycopg.Error:
        raise UpmsError("release_unavailable") from None


def begin_send(committer: Committer, right_id: str) -> None:
    """The send owner asks to write; refused with ``release_revoked`` once fenced (§13.2)."""
    def fn(txn: Txn) -> None:
        _, scopes, _, release_id = _state(txn.conn, txn.tenant_id, right_id)
        disclosed = txn.conn.execute(
            "SELECT operation, principal, session_id, released_revisions FROM canonical.release"
            " WHERE tenant_id = %s AND release_id = %s", (txn.tenant_id, release_id)).fetchone()
        if disclosed and disclosed[0] in _DELETION_METADATA_OPERATIONS and disclosed[2] is None:
            caller = authz.Caller(disclosed[1], route="inspection")
            if (disclosed[3] and not authz.pilot_owner(txn.conn, txn.tenant_id, caller)
                    and any(not authz.readable(txn.conn, caller, ref) for ref in disclosed[3])):
                raise UpmsError("release_revoked")
        if committer.contained:
            principal, session, preview = txn.conn.execute(
                "SELECT principal, session_id, deletion_preview_ref FROM canonical.release WHERE tenant_id = %s"
                " AND release_id = %s", (txn.tenant_id, release_id)).fetchone() or (None, None, None)
            _check_open(txn.conn, committer, scopes, authz.Caller(principal, session), preview)
        state = _move(txn, right_id, ("committed",), "sending")
        if state == "fenced":
            raise UpmsError("release_revoked")
        if state != "sending":
            raise UpmsError("release_unavailable")
    _internal(committer, fn)


def end_send(committer: Committer, right_id: str) -> None:
    _internal(committer, lambda txn: _move(txn, right_id, ("sending",), "sent"))


def connection_lost(committer: Committer, right_id: str) -> None:
    _internal(committer, lambda txn: _move(txn, right_id, ("sending",), "uncertain"))


def process_exited(committer: Committer, right_id: str) -> None:
    _internal(committer, lambda txn: _move(txn, right_id, BLOCKING_STATES, "aborted"))


def cancel(committer: Committer, right_id: str) -> None:
    _internal(committer, lambda txn: _move(txn, right_id, OPEN_STATES, "cancelled"))


@dataclass(frozen=True)
class Fence:
    """The fenced rights and their cutoff in each scope. Proactive suppression uses the
    position of its commit for the subsequent wait and leaves the barrier epoch unchanged."""

    fenced: list[str]
    cutoff: dict[str, int]


def fence(txn: Txn, scopes: list[str], by: str | None = None, *, proactive_only: bool = False, segments=None, hub_revisions=(), removal: bool = False, analysis: bool = False) -> Fence:
    """In a barrier's committing transaction: advance the scopes' barrier epochs and fence every
    ``held`` or ``committed`` right over them recorded at an older epoch (§13.2). ``by`` is the
    principal the barrier is attributed to; each fenced right whose release record has
    committed gets a ``release_revocation`` control by it. ``removal`` withdraws units, ``analysis`` only index
    entries of an older analysis (§12.3), which the scope's index keys open."""
    if not proactive_only:
        for s in scopes:
            txn.advance_epoch(s, evidence=False, barrier=True)
    current = _epochs(txn.conn, txn.tenant_id, scopes)
    cutoff = {s: e + 1 for s, e in current.items()}  # include rights held at the current epoch
    if hub_revisions:
        from . import hub_storage

        hub_storage.drop(txn, scopes, list(hub_revisions))
    committer = txn._committer
    if not proactive_only:
        for scope, epoch in cutoff.items():
            committer.key_cache.drop_subject(scope)
            affected = (segments if segments is not None else {ref for ref, in txn.conn.execute(
                "SELECT segment_id FROM canonical.segment WHERE tenant_id=%s AND scope_id=%s"
                " AND tier='A' AND state IN ('building','published')", (txn.tenant_id, scope))})
            for ref in affected:
                committer.key_cache.drop_subject(ref)
            committer.fence_segment_cache(txn.conn, scope, epoch, segments)
            touched = {scope, *affected, *hub_revisions} if removal else {key for key, in txn.conn.execute(
                "SELECT key_id FROM canonical.key_inventory WHERE tenant_id=%s AND key_kind='scope_index'"
                " AND subject_ref=%s", (txn.tenant_id, scope))} if analysis else set()
            committer.note_barrier(txn.conn, scope, epoch, touched=touched)
    fenced = []
    for right, rscopes, recorded, release_id in txn.conn.execute(
            "SELECT right_id, release_scope_set, barrier_epochs_at_check, release_id"
            " FROM canonical.release_right"
            " WHERE tenant_id = %s AND state IN ('held', 'committed')"
            " AND (NOT %s OR proactive) FOR UPDATE",
            (txn.tenant_id, proactive_only)).fetchall():
        if any(s in rscopes and recorded.get(s, -1) < cutoff[s] for s in cutoff):
            txn.conn.execute("UPDATE canonical.release_right SET state = 'fenced' WHERE right_id = %s",
                             (right,))
            fenced.append(right)
            if release_id is not None and by is not None:
                _revoke(txn, release_id, by)
    return Fence(fenced, cutoff)


def _revoke(txn: Txn, release_id: str, by: str) -> None:
    """The attributed ``revoked`` control on a fenced release's record (§13.2)."""
    home = txn.conn.execute("SELECT home_scope FROM canonical.record WHERE revision_id = %s AND tenant_id = %s",
                            (release_id, txn.tenant_id)).fetchone()[0]
    control = new_id()
    txn.insert("record", {"revision_id": control, "logical_id": control, "kind": "control",
                          "home_scope": home, "owner": by, "schema_version": 1, "source_classes": ["A"]})
    txn.insert("control", {"revision_id": control, "control_kind": "release_revocation",
                           "target_refs": [release_id], "state": "revoked", "reason_class": "barrier"})


def cutoff_at(conn, tenant, position):
    """The cutoff of a committing request, without opening its result or waiting for the log."""
    return dict(conn.execute(
        "SELECT split_part(b.key, ':', 1), max(split_part(b.key, ':', 2)::bigint)"
        " FROM canonical.release_right r, jsonb_each_text(r.barrier_epochs_at_check -> 'barrier_position') b"
        " WHERE r.tenant_id = %s AND b.value = %s GROUP BY 1",
        (tenant, str(position))))


def wait_for_senders(committer: Committer, cutoff: dict[str, int],
                     deadline_seconds: float = BARRIER_DEADLINE_SECONDS,
                     clock=time.monotonic, sleep=time.sleep, *, proactive_only: bool = False,
                     before_position: int | None = None) -> None:
    """After commit, wait for local readers of a removal and for older worker and send rights
    in sending or uncertain state over its scopes (below the cutoff epoch in §13.2;
    F-I7-03). Rights taken after the barrier do not hold it up. A proactive suppression does not
    change the barrier epoch, so its new requests use the canonical position of the suppression.

    The one deadline runs from the barrier commit (``Barrier.began``), whatever the wait is spent on: the
    wait runs in a thread of its own, and this answers without it when the time is over. A wait that
    begins when little or nothing is left of the time gets ``LAST_LOOK_SECONDS`` to look.
    At the deadline raises ``barrier_deadline_failed``; the barrier's restriction is already committed and
    stays so, and the caller's request stays pending. The barrier's first answer is that too if what it
    waited for is not known to have ended in time; a retry then finds the fence clear, and one
    that finds it open fails at once. That a barrier was answered stays in the rows it waited for.
    """
    now = time.monotonic()
    known = [committer.barriers.get(barrier) for barrier in cutoff.items()]
    if before_position is not None:
        known = [Barrier(now, [])]
    else:
        _wait_for_predecessor(committer, known, deadline_seconds)
        _wait_for_readers(known, deadline_seconds)
        if all(b is not None and not b.rights for b in known):
            return
    latest = max((b.began if b is not None else now for b in known), default=now)
    until = max(latest + deadline_seconds, now + LAST_LOOK_SECONDS)
    answer = []

    def wait() -> None:
        try:
            answer.append(_wait(committer, cutoff, known if before_position is not None else None,
                                deadline_seconds, until, clock, sleep, proactive_only, before_position))
        except BaseException as error:
            answer.append(error)

    waiting = threading.Thread(target=contextvars.copy_context().run, args=(wait,), daemon=True)
    waiting.start()
    waiting.join(max(0, until + ANSWER_WRITE_SECONDS - time.monotonic()))
    if answer and answer[0] is not False:
        if answer[0] is not None:
            raise answer[0]
        return
    # The caller is bounded even when the database cannot take its answer. A retry records
    # this failure durably before it can use the now-clear fence.
    if before_position is None:
        for barrier in known:
            if barrier is not None and barrier.began + BARRIER_DEADLINE_SECONDS <= time.monotonic():
                barrier.timed_out = True
    raise UpmsError("barrier_deadline_failed")


def _wait_for_predecessor(committer, barriers, seconds):
    """A process that lost its lease and still runs may hold what was removed: only its exit shows that it does not (§13.2)."""
    deadline = max((b.began for b in barriers if b is not None), default=-math.inf) + seconds
    before = committer.predecessor
    while before is not None and not process.exited(before):
        if time.monotonic() >= deadline:
            for barrier in barriers:
                if barrier is not None:
                    barrier.timed_out = True
            raise UpmsError("barrier_deadline_failed")
        time.sleep(0.02)
    committer.predecessor = None


def _wait_for_readers(barriers, seconds):
    for barrier in barriers:
        if barrier is None or not barrier.readers:
            continue
        deadline = barrier.began + seconds
        while any(reader.ended is None for reader in barrier.readers) and time.monotonic() < deadline:
            time.sleep(min(0.02, max(0, deadline - time.monotonic())))
        ends = [reader.ended for reader in barrier.readers]
        if None in ends or (not barrier.reader_timeout and max(ends) > deadline):
            barrier.reader_timeout = barrier.timed_out = True
            raise UpmsError("barrier_deadline_failed")


def _wait(committer, cutoff, proactive, deadline_seconds, until, clock, sleep, proactive_only, before_position):
    def look(c, scope, epoch):
        """Whether a right is still open, and when that was known: a pause after it does not make a clear fence late."""
        return _blocking(c, committer, {scope: epoch}, proactive_only, before_position), time.monotonic()

    pending = None
    failed = False
    while True:
        try:
            with connect(committer.conninfo, autocommit=True, connect_timeout=2) as c:
                c.execute("SELECT set_config('statement_timeout', %s, false)",
                          (str(max(1, int((until - time.monotonic()) * 1000))),))
                if pending is None:
                    barriers = proactive * len(cutoff) if proactive else _barriers_of(c, committer, cutoff)
                    pending = {pair: (b, clock() + deadline_seconds - (time.monotonic() - b.began))
                               for pair, b in zip(cutoff.items(), barriers, strict=True)}
                while pending:
                    for (scope, epoch), (barrier, end) in list(pending.items()):
                        blocked, seen = look(c, scope, epoch)
                        deadline = barrier.began + BARRIER_DEADLINE_SECONDS
                        if blocked and barrier.rights and not barrier.answered and time.monotonic() >= deadline:
                            # The look above can be older than the deadline: look again. The failure is stored
                            # before the slower step, which can outlast the caller's wait.
                            blocked, seen = look(c, scope, epoch)
                            if blocked and not all(committer.right_ends.get(right, math.inf) <= deadline
                                                   for right in barrier.rights):
                                _answer(c, committer, scope, epoch, barrier.rights, "failed")
                        if blocked and settle_exited(committer, [scope], until):
                            blocked, seen = look(c, scope, epoch)
                        if blocked and clock() < end:
                            continue
                        if blocked and time.monotonic() < deadline:
                            # A short poll can defer its work while the barrier still has time.
                            failed = True
                            del pending[scope, epoch]
                            continue
                        if blocked:                     # the last word needs a look from after the deadline too
                            blocked, seen = look(c, scope, epoch)
                        known = committer.barriers.get((scope, epoch)) if proactive is None else None
                        timed_out = known is not None and known.timed_out
                        in_time = not blocked and (barrier.answered or not barrier.rights or
                                                   not timed_out and (seen <= deadline or all(
                                                       committer.right_ends.get(right, math.inf) <= deadline
                                                       for right in barrier.rights)))
                        if barrier.rights and not barrier.answered:
                            first = _answer(c, committer, scope, epoch, barrier.rights,
                                            "clear" if in_time and not timed_out else "failed")
                            in_time = not blocked and (first == "clear" or first == "failed" and timed_out)
                        failed |= not in_time
                        del pending[scope, epoch]
                    if pending:
                        sleep(0.02)
                if failed:
                    raise UpmsError("barrier_deadline_failed")
                return
        except psycopg.Error:                           # nothing is known then: look again while there is time
            if time.monotonic() >= until:
                return False
            sleep(0.02)


def _blocking(c, committer, cutoff, proactive_only, before_position) -> bool:
    return any(c.execute(
        "SELECT count(*) FROM canonical.release_right WHERE tenant_id = %s"
        " AND state IN ('sending', 'uncertain') AND release_scope_set ? %s"
        " AND (NOT %s OR proactive)"
        " AND (CASE WHEN %s THEN commit_position < %s"
        " ELSE (barrier_epochs_at_check ->> %s)::bigint < %s END)",
        (committer.tenant_id, scope, proactive_only, before_position is not None,
         before_position, scope, epoch)).fetchone()[0]
        for scope, epoch in cutoff.items())


def _answer(c, committer, scope, epoch, rights, answer) -> str | None:
    """Write the first answer once under the right's row lock, and return the stored result."""
    key = f"{scope}:{epoch}"
    with c.transaction():
        c.execute("SET LOCAL synchronous_commit = local")
        rows = c.execute(
            "UPDATE canonical.release_right SET barrier_epochs_at_check = barrier_epochs_at_check ||"
            " jsonb_build_object('barrier_answer', coalesce(barrier_epochs_at_check -> 'barrier_answer', '{}')"
            " || jsonb_build_object(%s::text, %s::text))"
            " WHERE tenant_id = %s AND right_id = ANY(%s) AND EXISTS (SELECT 1 FROM"
            " upms_meta.committer WHERE tenant_id = %s AND generation = %s)"
            " AND NOT coalesce(barrier_epochs_at_check -> 'barrier_answer' ? %s, false)"
            " RETURNING barrier_epochs_at_check -> 'barrier_answer' ->> %s",
            (key, answer, committer.tenant_id, rights, committer.tenant_id, committer.generation, key, key)).fetchall()
        if not rows:
            rows = c.execute("SELECT barrier_epochs_at_check -> 'barrier_answer' ->> %s"
                             " FROM canonical.release_right WHERE tenant_id = %s AND right_id = ANY(%s)",
                             (key, committer.tenant_id, rights)).fetchall()
    return max((first for first, in rows if first is not None), default=None)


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


def releases_covered(conn: psycopg.Connection, group: str, up_to_position: int, tenant: str,
                     *, limit: int | None = None) -> list[str]:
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
        " ORDER BY r.commit_position LIMIT %s", (tenant, group, up_to_position, limit)).fetchall()]
