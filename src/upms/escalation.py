"""One-use retrieval grants and the task engine ledger (D4 §10.6, R-41)."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from math import ceil
import hmac
from time import monotonic, time

import psycopg
from psycopg.types.json import Jsonb

from .db.serving import connect
from . import canonical
from .errors import UpmsError
from .ids import is_id, new_id

LIFETIME = 3600
REQUEST, APPROVED, USED, ENDED = 1, 2, 3, 4
# Approved replay stores bounded controls and the original signed page cursor.
REPLAY_FIELDS = frozenset({
    "plan_ref", "page_size", "consequence_class", "detail", "level", "scope", "revision", "span",
    "chunk", "neighbors", "logical_id", "item", "target", "deletion_id", "fresh_preview",
    "preview_ref", "offer_ref", "max_content", "min_position", "continuation", "continuation_token",
})
READS = frozenset({"search", "discover", "get_context", "get_overview", "expand", "get_evidence",
                   "get_history", "explain_access", "delete_preview", "deletion_status",
                   "record_coordination"})
arguments = ContextVar("retrieval_request_arguments", default=None)
grant = ContextVar("retrieval_grant", default=None)


def unavailable():
    return UpmsError("not_found_or_unauthorized")


def estimate(conn, tenant, caller, scopes, request, compiled, sizer):
    """Increment 17 can supply a fitted predictor at this boundary."""
    return None


def _lookup(conn, tenant, ref):
    return conn.execute("SELECT phase, state FROM canonical.retrieval_escalation"
                        " WHERE tenant_id = %s AND approval_ref = %s", (tenant, ref)).fetchone()


def _active(conn, tenant, state):
    return (state["expires_at"] > time() and conn.execute(
        "SELECT 1 FROM canonical.session WHERE tenant_id = %s AND principal_id = %s"
        " AND session_id = %s AND ended_by_restore IS NULL",
        (tenant, state["principal"], state["session"])).fetchone() is not None)


def offer(delivery, caller, scope, operation, task_ref, budget, args, *, self_service=False, ref=None, txn=None):
    allowance = delivery.allowance(caller, task_ref)
    if allowance is None:
        raise unavailable()
    if operation not in READS or not set(args) <= REPLAY_FIELDS:
        raise ValueError("invalid retrieval replay")
    state = {"principal": caller.principal, "session": caller.session_id, "scope": scope,
             "task_key": allowance.task_key, "operation": operation, "budget": budget,
             "self_service": self_service, "expires_at": int(time()) + LIFETIME, "arguments": args}
    key = delivery.committer.content_key()
    page = args.get("continuation_token", args.get("continuation"))
    if page is not None:
        state["page_digest"] = hmac.digest(key, canonical.dumps(["retrieval-page", page]), "sha256").hex()
    subject = [
        "retrieval-approval", caller.principal, caller.session_id, scope, allowance.task_key,
        operation, self_service, args]
    if operation == "search" or page is not None and operation in ("get_overview", "get_context"):
        subject.append(budget)
    binding = hmac.digest(key, canonical.dumps(subject), "sha256")

    def write(txn):
        if not _active(txn.conn, txn.tenant_id, state):
            raise unavailable()
        old = txn.conn.execute(
            "SELECT approval_ref, state FROM canonical.retrieval_escalation"
            " WHERE tenant_id = %s AND binding = %s AND phase IN (1, 2)",
            (txn.tenant_id, binding)).fetchone()
        if old is not None:
            if _active(txn.conn, txn.tenant_id, old[1]):
                return old[0]
            _advance(txn, old[0], ENDED)
        ref_value = new_id() if ref is None or _lookup(txn.conn, txn.tenant_id, ref) else ref
        txn.insert("retrieval_escalation", {"approval_ref": ref_value, "binding": binding,
                                           "phase": REQUEST, "state": Jsonb(state)})
        return ref_value

    return delivery.committer.internal(write) if txn is None else write(txn)


def _advance(txn, ref, phase):
    txn.conn.execute("UPDATE canonical.retrieval_escalation SET phase = %s"
                     " WHERE tenant_id = %s AND approval_ref = %s", (phase, txn.tenant_id, ref))


def _request(txn, principal, ref, phase):
    row = _lookup(txn.conn, txn.tenant_id, ref) if is_id(ref) else None
    if row is None or row[0] != phase or row[1]["principal"] != principal or not _active(
            txn.conn, txn.tenant_id, row[1]):
        raise unavailable()
    return row[1]


def approve(delivery, principal, ref):
    def write(txn):
        state = _request(txn, principal, ref, REQUEST)
        if state["self_service"]:
            raise unavailable()
        _advance(txn, ref, APPROVED)
        return state

    state = delivery.committer.internal(write)
    return {"approval_ref": ref, "budget": state["budget"],
            "next_call": {"tool": "upms_" + state["operation"], "args": {"approval_ref": ref}}}


def consume(delivery, caller, operation, task_ref, ref, *, self_service=False, reserve_budget=None):
    allowance = delivery.allowance(caller, task_ref)
    if allowance is None:
        raise unavailable()

    def write(txn):
        state = _request(txn, caller.principal, ref, REQUEST if self_service else APPROVED)
        if (state["session"] != caller.session_id or state["operation"] != operation
                or allowance.task_key != state["task_key"] or state["self_service"] != self_service):
            raise unavailable()
        args = state["arguments"]
        page = args.get("continuation_token", args.get("continuation"))
        if page is not None:
            digest = hmac.digest(delivery.committer.content_key(),
                                 canonical.dumps(["retrieval-page", page]), "sha256").hex()
            if not hmac.compare_digest(state.get("page_digest", ""), digest):
                raise unavailable()
        budget = state["budget"] if reserve_budget is None else reserve_budget
        if self_service and (engine_remaining(delivery, caller, allowance, conn=txn.conn) < budget["engine_ms"]
                             or delivery.remaining(caller, allowance) < budget["content_ref"]):
            # Search re-estimates under its checked release before stating a refusal.
            return None
        if reserve_budget is not None:
            _reserve(txn, delivery, caller, allowance, budget["engine_ms"])
        _advance(txn, ref, USED)
        return {**state, "budget": budget, "ref": ref}

    return delivery.committer.internal(write)


def end_at_restore(txn):
    txn.conn.execute("UPDATE canonical.retrieval_escalation SET phase = %s"
                     " WHERE tenant_id = %s AND phase IN (1, 2)", (ENDED, txn.tenant_id))


def engine_remaining(delivery, caller, allowance, *, conn=None):
    if allowance is None:
        return None
    if conn is None:
        with connect(delivery.committer.conninfo, autocommit=True) as opened:
            return engine_remaining(delivery, caller, allowance, conn=opened)
    row = conn.execute(
        "SELECT engine_used_ms FROM canonical.task_allowance WHERE tenant_id = %s"
        " AND session_id = %s AND task_key = %s",
        (delivery.committer.tenant_id, caller.session_id, allowance.task_key)).fetchone()
    return max(0, delivery.initial_engine_ms - (row[0] if row else 0))


def _reserve(txn, delivery, caller, allowance, cap_ms, *, approved=False):
    key = (txn.tenant_id, caller.session_id, allowance.task_key)
    # Engine-only spending must leave the content grant for the first content release.
    txn.conn.execute("INSERT INTO canonical.task_allowance"
                     " (tenant_id, session_id, task_key, commit_position, committed_at)"
                     " VALUES (%s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                     (*key, txn.position, txn.committed_at))
    amount = cap_ms if approved else min(cap_ms, engine_remaining(delivery, caller, allowance, conn=txn.conn))
    txn.conn.execute("UPDATE canonical.task_allowance SET engine_used_ms = engine_used_ms + %s"
                     " WHERE tenant_id = %s AND session_id = %s AND task_key = %s", (amount, *key))
    return amount


def reserve_engine(delivery, caller, allowance, cap_ms, *, approved=False):
    return delivery.committer.internal(
        lambda txn: _reserve(txn, delivery, caller, allowance, cap_ms, approved=approved))


def settle_engine(delivery, caller, allowance, reserved, elapsed):
    difference = ceil(elapsed * 1000) - reserved
    if difference:
        delivery.committer.internal(lambda txn: txn.conn.execute(
            "UPDATE canonical.task_allowance SET engine_used_ms = engine_used_ms + %s"
            " WHERE tenant_id = %s AND session_id = %s AND task_key = %s",
            (difference, txn.tenant_id, caller.session_id, allowance.task_key)), apart=True)


@contextmanager
def engine_window(delivery, caller, task_ref, cap):
    approved = grant.get()
    if approved is None:
        yield cap
        return
    allowance = delivery.allowance(caller, task_ref)
    reserved = reserve_engine(delivery, caller, allowance, approved["budget"]["engine_ms"], approved=True)
    started = monotonic()
    try:
        yield reserved / 1000
    finally:
        settle_engine(delivery, caller, allowance, reserved, min(reserved / 1000, monotonic() - started))
