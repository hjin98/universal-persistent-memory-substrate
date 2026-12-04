"""One-use retrieval grants and the task engine ledger (D4 §10.6, R-41)."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from math import ceil
from time import monotonic, time

import psycopg
from psycopg.types.json import Jsonb

from .errors import UpmsError
from .ids import is_id, new_id
from .logged import Prepared

LIFETIME = 3600
KIND = "retrieval_escalation"
REQUEST, APPROVED, USED = 1, 2, 3
# A replay carries only delivery controls and fixed references. In particular the
# recovery log never receives the query, target list, or authored task reference.
REPLAY_FIELDS = frozenset({
    "plan_ref", "page_size", "consequence_class", "detail", "level", "scope", "revision", "span",
    "chunk", "neighbors", "logical_id", "item", "target", "deletion_id", "fresh_preview",
    "preview_ref", "offer_ref", "max_content", "min_position",
})
READS = frozenset({"search", "discover", "get_context", "get_overview", "expand", "get_evidence",
                   "get_history", "explain_access", "delete_preview", "deletion_status",
                   "record_coordination"})
arguments = ContextVar("retrieval_request_arguments", default=None)
grant = ContextVar("retrieval_grant", default=None)


def unavailable():
    return UpmsError("not_found_or_unauthorized")


def estimate(conn, tenant, caller, scopes, request, compiled, sizer):
    """Proposed cold-start planning allowance. Replace at calibration in 17."""
    from . import authz

    examined = 0
    for revision, in conn.execute(
            "SELECT revision_id FROM canonical.record WHERE tenant_id = %s AND home_scope = ANY(%s)"
            " AND kind IN ('event', 'coordination', 'rendering') ORDER BY commit_position, revision_id",
            (tenant, scopes)):
        if authz.readable(conn, caller, revision):
            examined += 1
            if examined == 200:
                break
    n = sizer.count(request.semantic_text or request.query_text)
    work = (len(compiled.members) + len(compiled.identifiers) + 1) * examined
    return {"work": work, "engine_ms": min(10_000, 100 + 20 * work),
            "internal_tokens": max(1, 2 * n + 8), "content_ref": 2 * 42 * min(examined, request.page_size)}


def _lookup(conn, tenant, ref):
    return conn.execute("SELECT phase, state FROM canonical.retrieval_escalation"
                        " WHERE tenant_id = %s AND approval_ref = %s", (tenant, ref)).fetchone()


def _active(conn, tenant, state):
    return (state["expires_at"] > time() and conn.execute(
        "SELECT 1 FROM canonical.session WHERE tenant_id = %s AND principal_id = %s"
        " AND session_id = %s AND ended_by_restore IS NULL",
        (tenant, state["principal"], state["session"])).fetchone() is not None)


class Operation:
    kind = KIND

    def __init__(self, tenant):
        self.tenant = tenant

    def validate(self, args):
        return args

    def authorize(self, conn, principal, args):
        if args["phase"] == REQUEST:
            state = args["state"]
        else:
            row = _lookup(conn, self.tenant, args["ref"])
            if row is None or row[0] != _prior_phase(args["phase"], row[1]):
                raise unavailable()
            state = row[1]
        if state["principal"] != principal or not _active(conn, self.tenant, state):
            raise unavailable()

    def prepare(self, conn, principal, args):
        phase, ref = args["phase"], args["ref"]
        state = args["state"] if phase == REQUEST else _lookup(conn, self.tenant, ref)[1]
        return Prepared({"phase": phase, "ref": ref, "state": state},
                        [ref] if phase == REQUEST else [], [state["session"]], {}, state["scope"])

    def preconditions_hold(self, conn, entry):
        change = entry["replayable_state"]
        row = _lookup(conn, self.tenant, change["ref"])
        phase = change["phase"]
        return ((row is None if phase == REQUEST else row is not None and row[0] == _prior_phase(phase, row[1]))
                and _active(conn, self.tenant, change["state"]))

    def apply_live(self, txn, entry):
        self.apply_decided(txn, entry)
        return {"status": "recorded"}

    def apply_decided(self, txn, entry):
        change = entry["replayable_state"]
        txn.conn.execute(
            "INSERT INTO canonical.retrieval_escalation"
            " (approval_ref, tenant_id, commit_position, committed_at, phase, state)"
            " VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (approval_ref) DO UPDATE"
            " SET phase = EXCLUDED.phase, state = EXCLUDED.state, commit_position = EXCLUDED.commit_position,"
            " committed_at = EXCLUDED.committed_at"
            " WHERE canonical.retrieval_escalation.phase < EXCLUDED.phase",
            (change["ref"], txn.tenant_id, txn.position, txn.committed_at, change["phase"], Jsonb(change["state"])))


def _write(delivery, principal, phase, ref, **fields):
    result = delivery.logged.run(principal=principal, request_id=new_id(), operation=KIND,
                                 args={"phase": phase, "ref": ref, **fields})
    if result.outcome != "committed" or result.result.get("error"):
        raise unavailable()


def _prior_phase(phase, state):
    return REQUEST if phase == USED and state["self_service"] else phase - 1


def offer(delivery, caller, scope, operation, task_ref, budget, args, *, self_service=False, ref=None):
    if caller.session_id is None:
        raise unavailable()
    allowance = delivery.allowance(caller, task_ref)
    if operation not in READS or not set(args) <= REPLAY_FIELDS:
        raise ValueError("invalid retrieval replay")
    ref = new_id() if ref is None else ref
    state = {"principal": caller.principal, "session": caller.session_id, "scope": scope,
             "task_key": allowance.task_key, "operation": operation, "budget": budget,
             "self_service": self_service, "expires_at": int(time()) + LIFETIME, "arguments": args}
    _write(delivery, caller.principal, REQUEST, ref, state=state)
    return ref


def _read(delivery, principal, ref):
    if not is_id(ref):
        raise unavailable()
    committer = delivery.committer
    with psycopg.connect(committer.conninfo, autocommit=True) as conn:
        row = _lookup(conn, committer.tenant_id, ref)
        if row is None or row[1]["principal"] != principal or not _active(conn, committer.tenant_id, row[1]):
            raise unavailable()
        return row


def approve(delivery, principal, ref):
    phase, state = _read(delivery, principal, ref)
    if phase != REQUEST or state["self_service"]:
        raise unavailable()
    _write(delivery, principal, APPROVED, ref)
    return {"approval_ref": ref, "budget": state["budget"],
            "next_call": {"tool": "upms_" + state["operation"], "args": {"approval_ref": ref}}}


def consume(delivery, caller, operation, task_ref, ref, *, self_service=False):
    phase, state = _read(delivery, caller.principal, ref)
    allowance = delivery.allowance(caller, task_ref)
    if (allowance is None or state["session"] != caller.session_id or state["operation"] != operation
            or allowance.task_key != state["task_key"] or state["self_service"] != self_service
            or phase != (REQUEST if self_service else APPROVED)):
        raise unavailable()
    if self_service:
        budget = state["budget"]
        if (engine_remaining(delivery, caller, allowance) < budget["engine_ms"]
                or delivery.remaining(caller, allowance) < budget["content_ref"]):
            required = offer(delivery, caller, state["scope"], operation, task_ref, budget, state["arguments"])
            raise UpmsError("escalation_required", estimate=budget, approval_ref=required)
    _write(delivery, caller.principal, USED, ref)
    return state


def engine_remaining(delivery, caller, allowance):
    if allowance is None:
        return None
    with psycopg.connect(delivery.committer.conninfo, autocommit=True) as conn:
        row = conn.execute(
            "SELECT engine_used_ms FROM canonical.task_allowance WHERE tenant_id = %s"
            " AND session_id = %s AND task_key = %s",
            (delivery.committer.tenant_id, caller.session_id, allowance.task_key)).fetchone()
    return max(0, delivery.initial_engine_ms - (row[0] if row else 0))


def reserve_engine(delivery, caller, allowance, cap_ms, *, approved=False):
    if allowance is None:
        return cap_ms

    def reserve(txn):
        key = (txn.tenant_id, caller.session_id, allowance.task_key)
        # Engine-only reads do not materialize the content grant. Its original
        # admission point remains the transaction of the first content release.
        txn.conn.execute("INSERT INTO canonical.task_allowance"
                         " (tenant_id, session_id, task_key, commit_position, committed_at)"
                         " VALUES (%s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                         (*key, txn.position, txn.committed_at))
        used, = txn.conn.execute(
            "SELECT engine_used_ms FROM canonical.task_allowance WHERE tenant_id = %s"
            " AND session_id = %s AND task_key = %s", key).fetchone()
        amount = cap_ms if approved else min(cap_ms, max(0, delivery.initial_engine_ms - used))
        txn.conn.execute("UPDATE canonical.task_allowance SET engine_used_ms = engine_used_ms + %s"
                         " WHERE tenant_id = %s AND session_id = %s AND task_key = %s", (amount, *key))
        return amount

    return delivery.committer.internal(reserve)


def settle_engine(delivery, caller, allowance, reserved, elapsed):
    if allowance is None:
        return
    refund = max(0, reserved - ceil(elapsed * 1000))
    if refund:
        delivery.committer.internal(lambda txn: txn.conn.execute(
            "UPDATE canonical.task_allowance SET engine_used_ms = engine_used_ms - %s"
            " WHERE tenant_id = %s AND session_id = %s AND task_key = %s",
            (refund, txn.tenant_id, caller.session_id, allowance.task_key)))


@contextmanager
def engine_window(delivery, caller, task_ref, cap):
    allowance = delivery.allowance(caller, task_ref)
    reserved = reserve_engine(delivery, caller, allowance, int(cap * 1000))
    started = monotonic()
    try:
        yield reserved / 1000
    finally:
        settle_engine(delivery, caller, allowance, reserved, monotonic() - started)
