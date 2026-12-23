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
    try:
        return committer.internal(fn)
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


def _move(conn: psycopg.Connection, tenant: str, right_id: str, frm: tuple[str, ...], to: str) -> str:
    state = _state(conn, tenant, right_id)[0]
    if state not in frm:
        return state
    conn.execute("UPDATE canonical.release_right SET state = %s WHERE right_id = %s", (to, right_id))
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


class Reassemble(Exception):
    """An item failed its read at the release commit; the response must be assembled again."""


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


def hold(committer: Committer, *, scopes: list[str], connection_id: str, process_id: str,
         deadline_seconds: float = 30.0, proactive: bool = False) -> Held:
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
            "barrier_epochs_at_check": epochs, "state": "held", "proactive": proactive,
            "deadline": txn.committed_at + datetime.timedelta(seconds=deadline_seconds)})
        return Held(right, epochs)

    return _internal(committer, fn)


def commit(committer: Committer, held: Held, *, caller: authz.Caller, operation: str,
           items: list[str], plan_ref: str | None = None, release_id: str | None = None,
           sizes: Sizes | None = None, allowance: Allowance | None = None,
           require_all: bool = False, hub_lines: list[str] | None = None,
           key_offer_ref: str | None = None, validate: Callable | None = None,
           deletion_preview_ref: str | None = None, inspection_items: frozenset[str] = frozenset(),
           spans: tuple | list = (), search_home_scope: str | None = None,
           prepare_sizes: Callable | None = None) -> dict:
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
    a release that would overdraw the allowance raises ``Overdrawn``.
    """
    try:
        return _internal(committer, lambda txn: _commit(txn, held, caller, operation, items, plan_ref,
                                                        release_id, sizes, allowance, require_all,
                                                        hub_lines, key_offer_ref, validate, deletion_preview_ref,
                                                        inspection_items, spans, search_home_scope, prepare_sizes))
    except UpmsError:
        raise
    except psycopg.Error:
        raise UpmsError("release_unavailable") from None


def _commit(txn: Txn, held: Held, caller: authz.Caller, operation: str, items: list[str],
            plan_ref: str | None, release_id: str | None, sizes: Sizes | None,
            allowance: Allowance | None, require_all: bool, hub_lines: list[str] | None,
            key_offer_ref: str | None, validate: Callable | None, deletion_preview_ref: str | None,
            inspection_items: frozenset[str], spans, search_home_scope, prepare_sizes) -> dict:
    state, scopes, recorded, _ = _state(txn.conn, txn.tenant_id, held.right_id)
    if search_home_scope is not None and state == "fenced":
        raise Reassemble()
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
    # The final eligibility check is the complete one: rights, then containment (§14.6; F-I8B-01).
    inspection = authz.Caller(caller.principal, caller.session_id, "inspection")
    released = [i for i in items if i in same_tenant
                and authz.readable(txn.conn, inspection if i in inspection_items else caller, i)]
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
            key_offer_ref: str | None = None) -> dict:
    """A size-only accounting entry for a result without memory content (§13.1): no item,
    ``C_ref`` 0 and the envelope's ``E_ref``. If it cannot commit, the caller gets
    ``release_unavailable`` and nothing else."""
    def fn(txn: Txn) -> dict:
        txn._committer.require_local(txn.conn, principal=caller.principal, session=caller.session_id)
        if validate is not None:
            validate(txn)
        _release_row(txn, release_id, home_scope, caller, operation, "size_only", [], None,
                     Sizes(0, e_ref, unit), allowance if caller.session_id is not None else None,
                     deletion_preview_ref=deletion_preview_ref, key_offer_ref=key_offer_ref)
        return {"release_id": release_id, "position": txn.position}
    try:
        return _internal(committer, fn)
    except UpmsError:
        if validate is not None:
            raise
        raise UpmsError("release_unavailable") from None
    except psycopg.Error:
        raise UpmsError("release_unavailable") from None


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
    """The fenced rights and their cutoff in each scope. Proactive suppression uses the
    position of its commit for the subsequent wait and leaves the barrier epoch unchanged."""

    fenced: list[str]
    cutoff: dict[str, int]


def fence(txn: Txn, scopes: list[str], by: str | None = None, *, proactive_only: bool = False, segments=None, hub_revisions=()) -> Fence:
    """In a barrier's committing transaction: advance the scopes' barrier epochs and fence every
    ``held`` or ``committed`` right over them recorded at an older epoch (§13.2). ``by`` is the
    principal the barrier is attributed to; each fenced right whose release record has
    committed gets a ``release_revocation`` control by it."""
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


def wait_for_senders(committer: Committer, cutoff: dict[str, int],
                     deadline_seconds: float = BARRIER_DEADLINE_SECONDS,
                     clock=time.monotonic, sleep=time.sleep, *, proactive_only: bool = False,
                     before_position: int | None = None) -> None:
    """After the barrier commits: wait until no right **older than the barrier** (recorded below
    its cutoff epoch) over its scopes is sending or uncertain (§13.2; F-I7-03). Rights taken
    after the barrier do not hold it up. A proactive suppression does not change the
    barrier epoch, so its new requests use the canonical position of the suppression.

    At the deadline raises ``barrier_deadline_failed``; the barrier's restriction is
    already committed and stays so, and the caller's request stays pending.
    """
    end = clock() + deadline_seconds
    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        while True:
            busy = sum(c.execute(
                "SELECT count(*) FROM canonical.release_right WHERE tenant_id = %s"
                " AND state IN ('sending', 'uncertain') AND release_scope_set ? %s"
                " AND (NOT %s OR proactive)"
                " AND (CASE WHEN %s THEN commit_position < %s"
                " ELSE (barrier_epochs_at_check ->> %s)::bigint < %s END)",
                (committer.tenant_id, scope, proactive_only, before_position is not None,
                 before_position, scope, epoch)).fetchone()[0]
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
