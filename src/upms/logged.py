"""Log-first operations: the recovery log decides, then the canonical store applies (D4 0.36 §14.2).

An operation whose kind the recovery log records runs as:

1. **Validate** in a read transaction, pre-allocate the identities it will
   create, and build its operation entry (replayable state, needed records,
   preconditions, request binding).
2. **Append** the entry locally and off-site. No canonical transaction is open.
   If the off-site copy does not acknowledge, the caller gets
   ``recovery_log_unavailable{pending, request_id}``.
3. **Commit** the canonical transaction through the fenced committer; it
   re-checks the preconditions and applies the operation **from the entry
   alone** (the same function restore uses), writing the idempotency row with
   the entry's position.
4. **Decide**: append a ``commit`` decision (or, if step 3 refused, a ``void``
   decision with the reason class and terminal receipt), then acknowledge.

Each kind is a ``Handler``: ``prepare`` (step 1) and ``apply`` (step 3, also
used to resolve entries at start-up and at restore). Log-first operations of
one tenant are serialized by ``upmsd``; the off-site wait releases nothing but
this module's lock, never a canonical lock.

``resolve_unresolved`` is start-up step (d): an operation entry without a
decision is decided from the canonical store's idempotency row for its
position, or by running step 3 against the current state.
"""
from __future__ import annotations

import datetime as _dt
import threading
from dataclasses import dataclass
from typing import Callable, Protocol

import psycopg
from psycopg.types.json import Jsonb

from . import canonical, recovery_log as rl
from .committer import CommitResult, Committer, Txn
from .errors import UpmsError
from .ids import new_id

# Refusal codes of step 3 and the void reason class each records (§14.1, §14.2 step 4).
VOID_REASON = {
    "revision_conflict": "revision_changed",
    "forbidden": "authorization_changed",
    "not_found_or_unauthorized": "target_absent",
    "preview_changed": "preview_changed",
    "schema_unsupported": "schema",
}


@dataclass
class Prepared:
    """What ``prepare`` returns: the content of the operation entry, without content."""

    replayable_state: dict
    allocated_ids: list[str]
    needed_refs: list[str]
    preconditions: dict
    result_scope: str


class Handler(Protocol):
    kind: str

    def authorize(self, txn: Txn, principal: str, args: dict) -> None: ...

    def prepare(self, conn: psycopg.Connection, args: dict) -> Prepared: ...

    def apply(self, txn: Txn, entry: dict) -> dict: ...


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="microseconds")


class LoggedOperations:
    def __init__(self, committer: Committer, log: rl.RecoveryLog,
                 handlers: dict[str, Handler]) -> None:
        self.committer = committer
        self.log = log
        self.handlers = handlers
        self._lock = threading.Lock()

    # ---------------------------------------------------------------- the operation

    def run(self, *, principal: str, request_id: str, operation: str, args: dict) -> CommitResult:
        handler = self.handlers[operation]
        digest = canonical.argument_digest(operation, args)
        binding = rl.request_binding(self.log.key, principal, request_id, digest)
        with self._lock:
            conn = self.committer._connection()
            stored = self._stored(conn, principal, request_id, operation, args)
            if stored is not None:
                return stored
            entry = self._unresolved_for(binding)
            if entry is None:
                with conn.transaction():
                    conn.execute("SET TRANSACTION READ ONLY")
                    p = handler.prepare(conn, args)
                body = {"kind": handler.kind, "time": _now(), "request_binding": binding,
                        "allocated_ids": p.allocated_ids, "result_id": new_id(),
                        "replayable_state": p.replayable_state,
                        "needed_refs": p.needed_refs, "preconditions": p.preconditions,
                        "result_scope": p.result_scope}
                try:
                    entry = self.log.append(body).body
                except rl.CopyUnavailable:
                    raise UpmsError("recovery_log_unavailable", pending=True,
                                    request_id=request_id) from None
            else:
                try:
                    self.log.flush_pending()
                except rl.CopyUnavailable:
                    raise UpmsError("recovery_log_unavailable", pending=True,
                                    request_id=request_id) from None
            return self._commit_and_decide(entry, principal=principal, request_id=request_id,
                                           operation=operation, args=args)

    def _stored(self, conn, principal, request_id, operation, args) -> CommitResult | None:
        """A request already applied returns its stored result (§6.2) without a new entry,
        but only once its decision is durable in both copies (§14.2: nothing is
        acknowledged before its decision is); a decision lost to a crash is appended."""
        row = conn.execute(
            "SELECT log_position, outcome, result_ref, commit_position FROM canonical.idempotency"
            " WHERE tenant_id = %s AND principal = %s AND request_id = %s",
            (self.committer.tenant_id, principal, request_id)).fetchone()
        if row is None:
            return None
        # The committer compares digests and returns the stored result, or idempotency_conflict.
        handler = self.handlers[operation]
        replay = self.committer.commit(principal=principal, request_id=request_id,
                                       operation=operation, logical_args=args, result_scope="",
                                       authorize=lambda t: handler.authorize(t, principal, args),
                                       apply=_never)
        log_position = row[0]
        if log_position is not None:
            result = CommitResult(row[3], row[1], replay.result, True, row[2])
            if log_position not in self.log.resolved():
                entry = next(e.body for e in self.log.entries() if e.position == log_position)
                self._decide(entry, result, request_id)
            else:
                try:
                    self.log.flush_pending()
                except rl.CopyUnavailable:
                    raise UpmsError("recovery_log_unavailable", pending=True,
                                    request_id=request_id) from None
        return replay

    def _unresolved_for(self, binding: dict) -> dict | None:
        decided = self.log.resolved()
        for e in self.log.entries():
            b = e.body
            if b["kind"] in rl.OPERATION_KINDS and b["position"] not in decided \
                    and b["request_binding"] == binding:
                return b
        return None

    def _commit_and_decide(self, entry: dict, *, principal: str, request_id: str,
                           operation: str, args: dict) -> CommitResult:
        handler = self.handlers[operation]
        result = self.committer.commit(
            principal=principal, request_id=request_id, operation=operation, logical_args=args,
            result_scope=entry["result_scope"],
            authorize=lambda txn: handler.authorize(txn, principal, args),
            apply=lambda txn: handler.apply(txn, entry),
            log_position=entry["position"], result_id=entry["result_id"])
        self._decide(entry, result, request_id)
        return result

    def _decide(self, entry: dict, result: CommitResult, request_id: str | None) -> None:
        if result.outcome == "committed":
            body = {"kind": "commit", "decides": entry["position"], "time": _now(),
                    "canonical_position": result.position, "result_ref": result.result_id,
                    "created": entry["allocated_ids"]}
        else:
            code = result.result.get("error")
            reason = VOID_REASON.get(code)
            if reason is None:
                raise rl.LogError(f"refusal {code!r} has no void reason class")
            receipt = {"error": code, "result_ref": result.result_id,
                       "identities": {k: v for k, v in result.result.items()
                                      if k != "error" and isinstance(v, str)}}
            body = {"kind": "void", "decides": entry["position"], "time": _now(),
                    "reason_class": reason, "receipt": receipt}
        try:
            self.log.append(body)
        except rl.CopyUnavailable:
            # The decision is durable locally; nothing is acknowledged until it is off-site.
            raise UpmsError("recovery_log_unavailable", pending=True, request_id=request_id) from None

    # ---------------------------------------------------------------- start-up step (d)

    def resolve_unresolved(self, request_ids: Callable[[dict], tuple[str, str, dict] | None]
                           = lambda e: None) -> list[tuple[int, str]]:
        """Decide every operation entry that has no decision (§14.2 start-up (d)).

        If the canonical store holds the idempotency row for the entry's position,
        its outcome decides it. Otherwise step 3 runs against the current state,
        which needs the request's identity and logical arguments: ``request_ids``
        supplies them for an entry, or returns ``None``, in which case the entry
        stays unresolved and is reported (it is retried when the request is).
        """
        out = []
        with self._lock:
            conn = self.committer._connection()
            decided = self.log.resolved()
            for e in self.log.entries():
                b = e.body
                if b["kind"] not in rl.OPERATION_KINDS or b["position"] in decided:
                    continue
                row = conn.execute(
                    "SELECT outcome, result_ref, commit_position FROM canonical.idempotency"
                    " WHERE tenant_id = %s AND log_position = %s",
                    (self.committer.tenant_id, b["position"])).fetchone()
                if row is not None:
                    stored = self.committer.open_result(conn, row[1])
                    self._decide(b, CommitResult(row[2], row[0], stored, True, row[1]), None)
                    out.append((b["position"], row[0]))
                    continue
                ident = request_ids(b)
                if ident is None:
                    out.append((b["position"], "unresolved"))
                    continue
                principal, request_id, args = ident
                r = self._commit_and_decide(b, principal=principal, request_id=request_id,
                                            operation=b["kind"], args=args)
                out.append((b["position"], r.outcome))
        return out


def _never(txn: Txn) -> dict:
    raise AssertionError("a stored request is never applied again")


# -------------------------------------------------------------------- one kind: permission_revision

class PermissionRevision:
    """``set_permissions`` (§7.3) as a log-first operation of kind ``permission_revision``.

    The replayable state is the scope, the new revision number and the complete
    entry list (§14.1). The precondition is the expected current revision. The
    caller's authorization (owner, direct entry only, §7.3) is checked by the
    operation layer, which is not in this increment.
    """

    kind = "permission_revision"

    def authorize(self, txn: Txn, principal: str, args: dict) -> None:
        """Only the scope's owner may revise its permissions (§7.3; direct entry is checked
        by the operation layer once sessions exist)."""
        row = txn.conn.execute("SELECT owner FROM canonical.scope WHERE scope_id = %s",
                               (args.get("scope_id"),)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        if row[0] != principal:
            raise UpmsError("forbidden")

    def prepare(self, conn: psycopg.Connection, args: dict) -> Prepared:
        scope, entries = args["scope_id"], args["entries"]
        for e in entries:
            if e.get("who") not in ("owner", "other") or not _rights(e.get("rights")):
                raise UpmsError("plan_invalid", reason="permission_entry")
        current = conn.execute("SELECT max(revision_no) FROM canonical.permission_revision"
                               " WHERE scope_id = %s", (scope,)).fetchone()[0]
        if current is None:
            raise UpmsError("not_found_or_unauthorized")
        control_id = new_id()
        return Prepared(
            replayable_state={"scope_id": scope, "revision_no": current + 1, "entries": entries},
            allocated_ids=[control_id], needed_refs=[scope],
            preconditions={"current_revision": current}, result_scope=scope)

    def apply(self, txn: Txn, entry: dict) -> dict:
        s, pre = entry["replayable_state"], entry["preconditions"]
        current = txn.conn.execute("SELECT max(revision_no) FROM canonical.permission_revision"
                                   " WHERE scope_id = %s", (s["scope_id"],)).fetchone()[0]
        if current is None:
            raise UpmsError("not_found_or_unauthorized")
        if current != pre["current_revision"]:
            raise UpmsError("revision_conflict", current_revision=str(current))
        control_id = entry["allocated_ids"][0]
        txn.insert("record", {"revision_id": control_id, "logical_id": control_id, "kind": "control",
                              "home_scope": s["scope_id"],
                              "owner": entry["request_binding"]["principal"], "schema_version": 1,
                              "source_classes": ["A"]})
        txn.insert("control", {"revision_id": control_id, "control_kind": "permission_revision",
                               "target_refs": [s["scope_id"]], "state": "applied"})
        txn.conn.execute(
            "INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id,"
            " commit_position, committed_at, entries) VALUES (%s, %s, %s, %s, %s, %s)",
            (s["scope_id"], s["revision_no"], txn.tenant_id, txn.position, txn.committed_at,
             Jsonb(s["entries"])))
        txn.advance_epoch(s["scope_id"], evidence=False, barrier=True)
        txn.outbox("permission_revised", [s["scope_id"]])
        return {"scope_id": s["scope_id"], "revision_no": s["revision_no"],
                "control_id": control_id}


def _rights(r: object) -> bool:
    return isinstance(r, str) and len(r) == 4 and all(c in (x, "-") for c, x in zip(r, "rwcm"))
