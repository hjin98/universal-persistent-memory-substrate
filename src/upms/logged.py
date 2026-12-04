"""Log-first operations: the recovery log decides, then the canonical store applies (D4 0.38 §14.2).

An operation whose kind the recovery log records runs as:

1. **Validate**: the request's shape and its closed, content-free state
   (``Handler.validate``); then, in a read transaction, authorization and the
   caller's expected revision (``Handler.authorize``, ``Handler.prepare``),
   pre-allocating the identities the operation will create. A refusal here is
   stored as the request's void result, and nothing is logged.
2. **Append** the operation entry locally and off-site. No canonical
   transaction is open. If the off-site copy does not acknowledge, the caller
   gets ``recovery_log_unavailable{pending, request_id}``.
3. **Commit** through the fenced committer, by the entry's request binding
   alone: authorization and the preconditions are checked again and the effect
   applied from the entry (``Handler.apply_live``); the idempotency row carries
   the entry's position.
4. **Decide**: append a ``commit`` decision, or, if step 3 refused, a ``void``
   decision with its reason class and a typed, content-free receipt; then
   acknowledge.

**Request identity.** The entry's request binding is the committer's: the
principal, the keyed request reference and the keyed request digest (reading
I-13). The idempotency row is keyed by the same reference, so every step can
run from the entry alone, at start-up as at run time (F-I2-02). A retry is
matched to a pending entry by principal and reference; different arguments
under one reference are ``idempotency_conflict``, and nothing new is logged
(F-I2-03).

**Order.** Before a new entry is appended, and before a pending entry is
completed, every earlier unresolved entry is resolved in position order
(F-I2-04): its decision comes from the canonical row for its position, or from
step 3 run now.

**Start-up** (D4 0.48 §14.2(d); D-150). An unresolved entry is decided from the
canonical row for its position (``committed``, ``void`` or ``dispositioned``), or
else by running steps 3 and 4 against the current state; at ordinary start-up
that state is the latest committed one, so an entry whose preconditions fail is
decided ``void`` with its reason class and receipt. **An entry a restore left
unresolved** (listed in a restore record's ``unresolved_entries`` or a ``restore``
log entry, and not yet decided) is decided by no rule: it is never committed,
voided or executed, and its scope stays contained (``restore_unresolved``) in
``Committer.contained``, which every capture, release and log-first path checks,
until a decision for it is recovered or the owner dispositions it (§14.4 step 3;
SC-D446-01). ``reload_restore_state`` rebuilds both from the canonical store and
the log.

**After a commit.** A handler with ``after_commit`` runs it once the entry's
``commit`` decision is durable; ``restore_resolution`` appends the old entry's
``disposition`` there. Whenever a committed ``restore_resolution`` is found without
the disposition it implies, the disposition is appended (SC-D445-01).

**Replay.** ``Handler.apply_decided`` re-establishes an already-decided effect
from the entry alone, idempotently, honouring newer revisions; restore (§14.4)
will use it. It is separate from ``apply_live``'s precondition check (F-I2-08).
"""
from __future__ import annotations

import datetime as _dt
import re
import threading
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Protocol

import psycopg
from psycopg.types.json import Jsonb

from . import authz, crypto, recovery_log as rl
from .committer import TERMINAL, CommitResult, Committer, Txn
from .errors import UpmsError
from .ids import is_id, new_id

# Refusal codes of step 3 and the void reason class each records (§14.1, §14.2 step 4).
VOID_REASON = {
    "revision_conflict": "revision_changed",
    "forbidden": "authorization_changed",
    "not_found_or_unauthorized": "target_absent",
    "preview_changed": "preview_changed",
    "deletion_too_late": "revision_changed",
    "schema_unsupported": "schema",
    "capture_rejected": "schema",
}
# Fields a void receipt may carry: identities only (§14.1 "content-free fields").
RECEIPT_IDENTITY_FIELDS = ("current_revision", "fresh_confirmation_token_id")


@dataclass
class Prepared:
    """What ``prepare`` returns: the content of the operation entry, without content."""

    replayable_state: dict
    allocated_ids: list[str]
    needed_refs: list[str]
    preconditions: dict
    result_scope: str
    stage: dict | None = None
    reserved_bytes: int | None = None


class Handler(Protocol):
    kind: str

    def validate(self, args: dict) -> dict: ...

    def authorize(self, conn: psycopg.Connection, principal: str, state: dict) -> None: ...

    def prepare(self, conn: psycopg.Connection, principal: str, state: dict) -> Prepared: ...

    def preconditions_hold(self, conn: psycopg.Connection, entry: dict) -> bool: ...

    def apply_live(self, txn: Txn, entry: dict) -> dict: ...

    def apply_decided(self, txn: Txn, entry: dict) -> None: ...


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="microseconds")


class LoggedOperations:
    def __init__(self, committer: Committer, log: rl.RecoveryLog,
                 handlers: dict[str, Handler], *, hook=lambda _: None) -> None:
        self.committer = committer
        self.log = log
        self.handlers = handlers
        self.replica = committer.replica
        self.hook = hook
        self.contained = committer.contained     # shared: capture and release check it too (F-I6-04)
        # Positions of operation entries a restore left unresolved and nothing has decided since
        # (§14.2 (d), §14.4 step 3): no rule decides them.
        self.unresolved: set[int] = set()
        self._lock = threading.Lock()
        # Serializes whole restore resolutions, child delivery included (restore.resolve; F-R6U-01).
        # Separate from ``_lock``, which the ordinary path takes inside a resolution.
        self.resolution_lock = threading.Lock()
        committer.pending_request = self._pending_reference   # one request identity across operations
        for h in handlers.values():             # handlers that read the log (restore_resolution)
            if hasattr(h, "ops"):
                h.ops = self
        self.reload_restore_state()

    def reload_restore_state(self) -> None:
        """Rebuild the restore-unresolved entries and their contained scopes (§14.2 (d)).

        An entry is restore-unresolved if a restore record or a ``restore`` log entry lists it
        and the log holds no decision for it; its scope is contained until it is decided."""
        conn = self.committer._connection()
        listed: set[int] = set()
        for (positions,) in conn.execute("SELECT unresolved_entries FROM canonical.restore_record"
                                         " WHERE tenant_id = %s", (self.committer.tenant_id,)):
            listed |= {p for p in positions if isinstance(p, int)}
        entries = {e.position: e.body for e in self.log.entries()}
        for b in entries.values():
            if b["kind"] == "restore":
                listed |= set(b["replayable_state"].get("unresolved_entries", []))
        decided = self.log.resolved()
        self.unresolved = {p for p in listed if p not in decided and p in entries}
        if listed & decided.keys():
            from .restore import _row_for, outcome_conflicts

            for position in listed & decided.keys() & entries.keys():
                body = entries[position]
                if body["kind"] not in rl.OPERATION_KINDS:
                    continue
                row = _row_for(conn, self.committer.tenant_id, body["request_binding"])
                if row is not None and outcome_conflicts(row, decided[position].body):
                    self.unresolved.add(position)
        self.recontain()

    def recontain(self) -> None:
        """Each scope holding a restore-unresolved entry is contained, by its first such entry; a
        scope stays contained until every unresolved entry in it is decided (§14.4 step 3)."""
        entries = {e.position: e.body for e in self.log.entries()}
        self.contained.clear()
        for p in sorted(self.unresolved):
            self.contained.setdefault(entry_scope(entries[p]), p)

    # ---------------------------------------------------------------- the operation

    @contextmanager
    def _operation_lock(self):
        with self._lock:
            if self.replica is not None and self.replica.log_conflicted:
                raise rl.PositionConflict("replica log requires recovery")
            try:
                yield
            except rl.PositionConflict:
                if self.replica is not None:
                    self.replica.log_conflicted = self.replica.startup_replay = True
                raise

    def run(self, *, principal: str, request_id: str, operation: str, args: dict,
            transmitter: str | None = None) -> CommitResult:
        handler = self.handlers[operation]
        binding = self.committer.binding(principal, request_id, operation, args)   # validates request_id
        with self._operation_lock(), psycopg.connect(self.committer.conninfo, autocommit=True) as conn:
            if self.replica is not None and self.replica.configuration_pending:
                self._reconcile_replica_configuration(conn)
            if self.replica is not None and self.replica.startup_pending:
                if operation != "backup_config" or args.get("replica_enabled") is not False:
                    raise UpmsError("recovery_log_unavailable", pending=True, request_id=request_id)
            if operation == SessionGrant.kind:
                handler.require_transmitter(conn, principal, transmitter)
                args = {**args, "transmitter": transmitter}
            # The request's durable identity comes first (F-I3-01): a pending entry under this
            # reference with other arguments is a conflict, and a stored result is replayed or
            # conflicts, before validation could store a refusal under the reference.
            pending = self._pending_for(binding)
            row = self.committer.stored(conn, binding)
            try:
                state = handler.validate(args)
            except UpmsError as e:
                return self._refuse_unlogged(binding, operation, e, scope=None)
            if operation == "backup_config" and state["replica_enabled"] and self.replica is None:
                return self._refuse_unlogged(binding, operation,
                                             UpmsError("plan_invalid", reason="replica_unconfigured"), scope=None)
            scope = state.get("scope_id")
            if scope in self.contained and operation not in RESTORE_OPERATIONS:
                raise UpmsError("restore_unresolved", scope=scope)
            if pending is not None and pending["position"] in self.unresolved:
                # A retry of an entry restore left unresolved is never executed (F-R6A-01).
                raise UpmsError("restore_unresolved", scope=entry_scope(pending))
            if row is not None:
                if row[4] is not None and operation not in SCOPE_ADMISSION_EXEMPT:
                    logged = next((e.body for e in self.log.entries() if e.position == row[4]), None)
                    if logged is not None and entry_scope(logged) in self.contained:
                        raise UpmsError("restore_unresolved", scope=entry_scope(logged))
                return self._stored(binding, operation, handler, state, row, request_id)
            if pending is None:
                try:
                    with conn.transaction():
                        conn.execute("SET TRANSACTION READ ONLY")
                        # The principal and scope belong to this committer's tenant, before the
                        # entry can be appended (F-I8-01).
                        self.committer.require_local(conn, principal=principal, scope=state.get("scope_id"))
                        handler.authorize(conn, principal, state)
                        p = handler.prepare(conn, principal, state)
                except UpmsError as e:
                    if e.code not in TERMINAL:
                        raise
                    return self._refuse_unlogged(binding, operation, e, scope=scope)
                # Scope-level admission by the scope the entry would contain, which for kinds that
                # name no scope is its result scope (F-R6A-01).
                admit = scope or p.result_scope
                if admit in self.contained and operation not in SCOPE_ADMISSION_EXEMPT:
                    raise UpmsError("restore_unresolved", scope=admit)
                if p.stage is not None:
                    try:
                        handler.stage(p)
                    except UpmsError as e:
                        if e.code not in TERMINAL:
                            raise
                        return self._refuse_unlogged(binding, operation, e, scope=admit)
                body = {"kind": handler.kind, "time": _now(), "request_binding": binding,
                        "allocated_ids": p.allocated_ids, "result_id": new_id(),
                        "replayable_state": p.replayable_state, "needed_refs": p.needed_refs,
                        "preconditions": p.preconditions, "result_scope": p.result_scope}
                try:
                    wire_body = self.log.prepare_operation(body, self.hook)
                except rl.CopyUnavailable:
                    raise UpmsError("recovery_log_unavailable", pending=True, request_id=request_id) from None
                # Admission (F-I5-01): under the committer's commit lock, which every non-logged
                # commit holds while it checks the reservation, confirm that no result was stored
                # meanwhile and append the entry locally. The off-site send follows, outside it.
                with self.committer._commit_lock:
                    row = self.committer.stored(conn, binding)
                    if row is None:
                        entry = self.log.append(wire_body, flush=False).body
                        if "state_parts" in entry:
                            entry = {**entry, "replayable_state": body["replayable_state"]}
                if row is not None:
                    return self._stored(binding, operation, handler, state, row, request_id)
            else:
                entry = pending
            if self.replica is not None and self.replica.active:
                self.replica.hook("replica.after_local_append")
            switched = self._switch_replica(entry, conn)
            if switched is not None:
                if self.replica.active:
                    try:
                        self.log.flush_pending()
                    except rl.CopyUnavailable:
                        raise UpmsError("recovery_log_unavailable", pending=True, request_id=request_id) from None
                return switched
            try:
                self.log.flush_pending()
            except rl.CopyUnavailable:
                raise UpmsError("recovery_log_unavailable", pending=True,
                                request_id=request_id) from None
            if self.replica is not None and self.replica.active:
                self.replica.hook("replica.before_canonical")
            self._resolve_before(entry["position"])
            result = self._resolve(entry, request_id=request_id)
            return result

    def _reconcile_replica_configuration(self, conn):
        """Use the latest committed mode, including after an uncertain switch."""
        from .backup import current_config

        with self.committer._commit_lock:
            cfg = current_config(conn, self.committer.tenant_id)
            replica = self.replica
            if cfg and cfg["replica_enabled"]:
                if self.log.offsite is None and not replica.startup_pending:
                    self.log.configure_offsite(replica.log_copy)
                try:
                    replica.enable(self.committer.kms)
                except crypto.KmsUnavailable:
                    # The committed mode applies. Canonical writes wait for the member.
                    pass
            else:
                replica.disable(self.committer.kms)
                if self.log.offsite is not None:
                    self.log.configure_offsite(None)
            replica.configuration_pending = False

    def _switch_replica(self, entry, conn):
        """Record the owner's switch locally before processing queued operations.

        A disable must overtake pending replication work. Entries already in
        the authenticated chain keep their positions and receive decisions later.
        """
        replica = self.replica
        if replica is None or entry["kind"] != "backup_config":
            return None
        enabled = entry["replayable_state"]["replica_enabled"]
        if enabled == replica.active:
            return None
        handler = self.handlers["backup_config"]
        # A stored outcome is resolved from its row, irrespective of its old precondition.
        if self.committer.stored(conn, entry["request_binding"]) is not None:
            return None
        if not handler.preconditions_hold(conn, entry):
            return None
        handler.authorize(conn, entry["request_binding"]["principal"], entry["replayable_state"])
        if not enabled:
            replica.hook("replica.mid_disable")
        with self.committer._commit_lock:
            replica.configuration_pending = True
            try:
                result = self._resolve(entry, request_id=None, local_switch=True)
            finally:
                # COMMIT may have succeeded before its reply was lost. Until
                # this read succeeds, ordinary commits cannot use the old mode.
                self._reconcile_replica_configuration(conn)
            if result.outcome == "committed" and enabled:
                replica.hook("replica.mid_resync")
            self._decide(entry, result, None, local_switch=True)
        return result

    def retry_replica(self):
        """Resolve logged work after reconnect, preserving startup's serve gate."""
        with self._operation_lock():
            if self.replica is None:
                return
            with psycopg.connect(self.committer.conninfo, autocommit=True) as conn:
                self._reconcile_replica_configuration(conn)
            if self.replica.active:
                self._finish_pending_disable()
            if self.replica.active:
                if self.replica.startup_pending:
                    if self.replica.log_copy is None:
                        raise rl.CopyUnavailable
                    self.log.reconcile_offsite(self.replica.log_copy)
                    self.reload_restore_state()
                    self.replica.startup_pending = False
                with self.committer._commit_lock:
                    self.replica.enable(self.committer.kms)
            try:
                self.log.flush_pending()
            except rl.CopyUnavailable:
                if not self.replica.active:
                    raise
                self.log.reconcile_offsite(self.replica.log_copy)
                self.reload_restore_state()
            self._resolve_before(self.log.head + 1)
            self.complete_implied()

    def _finish_pending_disable(self):
        decided = self.log.resolved()
        with psycopg.connect(self.committer.conninfo, autocommit=True) as conn:
            for entry in self.log.entries():
                if entry.position in decided or entry.position in self.unresolved:
                    continue
                if entry.body["kind"] == "backup_config" and not entry.body["replayable_state"]["replica_enabled"]:
                    if self._switch_replica(entry.body, conn) is not None:
                        return

    def _refuse_unlogged(self, binding: dict, operation: str, e: UpmsError,
                         scope: str | None) -> CommitResult:
        """A refusal before step 2 is the request's stored void result; nothing is logged."""
        def refuse(txn: Txn) -> dict:
            raise e
        with psycopg.connect(self.committer.conninfo, autocommit=True) as conn:
            result_scope = self.committer.result_scope_for(conn, binding["principal"],
                                                           scope if scope and is_id(scope) else None)
        return self.committer.commit_bound(binding=binding, operation=operation,
                                           result_scope=result_scope,
                                           authorize=lambda t: None, apply=refuse)

    def _stored(self, binding, operation, handler, state, row, request_id) -> CommitResult:
        """A request with a canonical row returns its stored result (§6.2) once its decision,
        if it has a log entry, is durable in both copies; a lost decision is appended."""
        if self.replica is not None and operation == "backup_config" and row[1] == "committed":
            with psycopg.connect(self.committer.conninfo, autocommit=True) as conn:
                self._reconcile_replica_configuration(conn)
        replay = self.committer.commit_bound(
            binding=binding, operation=operation, result_scope="",
            authorize=lambda t: handler.authorize(t.conn, binding["principal"], state),
            apply=_never)                       # compares digests: idempotency_conflict if different
        log_position = row[4]
        if log_position is not None:
            entry = next((e.body for e in self.log.entries() if e.position == log_position), None)
            if entry is not None and log_position not in self.log.resolved():
                self._decide(entry, CommitResult(row[3], row[1], replay.result, True, row[2]),
                             request_id)
            if entry is not None:
                # Before a stored result returns, what it implies is durable too (F-R6A-02).
                self._after_commit(entry, CommitResult(row[3], row[1], replay.result, True, row[2]),
                                   request_id)
            decision = self.log.resolved().get(log_position)
            if decision is not None:
                try:
                    self.log.flush_pending(through=decision.position)
                except rl.CopyUnavailable:
                    raise UpmsError("recovery_log_unavailable", pending=True,
                                    request_id=request_id) from None
        return replay

    def _pending_reference(self, principal: str, ref: bytes) -> bool:
        """Whether an unresolved operation entry holds this request reference (F-I4-01)."""
        decided = self.log.resolved()
        return any(e.body["kind"] in rl.OPERATION_KINDS and e.position not in decided
                   and e.body["request_binding"]["principal"] == principal
                   and e.body["request_binding"]["request_ref"] == ref.hex()
                   for e in self.log.entries())

    def _pending_for(self, binding: dict) -> dict | None:
        """The unresolved entry of this request, matched by principal and reference (F-I2-03)."""
        decided = self.log.resolved()
        for e in self.log.entries():
            b = e.body
            if b["kind"] not in rl.OPERATION_KINDS or b["position"] in decided:
                continue
            rb = b["request_binding"]
            if rb["principal"] == binding["principal"] and rb["request_ref"] == binding["request_ref"]:
                if rb["request_digest"] != binding["request_digest"]:
                    raise UpmsError("idempotency_conflict")
                return b
        return None

    def _resolve(self, entry: dict, *, request_id: str | None, local_switch=False) -> CommitResult:
        """Steps 3 and 4 for one entry, from the entry alone; None if its scope is contained."""
        if entry["position"] in self.unresolved:
            # No rule decides an entry restore left unresolved, at start-up or on a retry (F-R6A-01).
            raise UpmsError("restore_unresolved", scope=entry_scope(entry))
        handler = self.handlers[entry["kind"]]
        binding = entry["request_binding"]
        with psycopg.connect(self.committer.conninfo, autocommit=True) as conn:
            row = conn.execute("SELECT outcome, result_ref, commit_position FROM canonical.idempotency"
                               " WHERE tenant_id = %s AND log_position = %s",
                               (self.committer.tenant_id, entry["position"])).fetchone()
            if row is not None:
                if self.replica is not None and entry["kind"] == "backup_config" and row[0] == "committed":
                    self._reconcile_replica_configuration(conn)
                stored = self.committer.open_result(conn, row[1])
        if row is not None:                     # step 3 already ran: decide from its row
            if self.replica is not None and not local_switch:
                with self.committer._commit_lock:
                    self.replica.confirm(self.committer._connection(), self.committer.tenant_id)
            recorded = CommitResult(row[2], row[0], stored, True, row[1])
            if not local_switch and entry["position"] not in self.log.resolved():
                self._decide(entry, recorded, request_id)
            self._after_commit(entry, recorded, request_id)
            if request_id is None:
                # Internal resolution decides from the recorded outcome; it does not execute the
                # completed operation again, so it needs no current authorization (F-I10-01).
                return recorded
            return self.committer.commit_bound(                  # a caller's retry: authorized
                binding=binding, operation=entry["kind"], result_scope="",
                authorize=lambda txn: handler.authorize(txn.conn, binding["principal"],
                                                        entry["replayable_state"]),
                apply=_never)
        result = self.committer.commit_bound(
            binding=binding, operation=entry["kind"], result_scope=entry["result_scope"],
            authorize=lambda txn: self._authorize_entry(txn, handler, entry),
            apply=lambda txn: handler.apply_live(txn, entry),
            log_position=entry["position"], result_id=entry["result_id"], local_only=local_switch)
        if not local_switch:
            if self.replica is not None and self.replica.active:
                self.replica.hook("replica.before_decision")
            self._decide(entry, result, request_id)
        self._after_commit(entry, result, request_id)
        return result

    def _after_commit(self, entry: dict, result: CommitResult, request_id: str | None) -> None:
        """What a committed entry implies once its decision is durable (SC-D445-01)."""
        handler = self.handlers.get(entry["kind"])
        if result.outcome == "committed" and hasattr(handler, "after_commit"):
            try:
                handler.after_commit(self, entry, result)
            except rl.CopyUnavailable:
                raise UpmsError("recovery_log_unavailable", pending=True, request_id=request_id) from None

    def _authorize_entry(self, txn: Txn, handler: Handler, entry: dict) -> None:
        """Step 3's authorization, from the entry alone: the tenant binding, then the handler's."""
        principal = entry["request_binding"]["principal"]
        self.committer.require_local(txn.conn, principal=principal,
                                     scope=entry["replayable_state"].get("scope_id"))
        handler.authorize(txn.conn, principal, entry["replayable_state"])

    def _resolve_before(self, position: int) -> list[tuple[int, str]]:
        """Resolve every unresolved operation entry before ``position``, in position order."""
        out = []
        decided = self.log.resolved()
        for e in self.log.entries():
            b = e.body
            if b["position"] >= position:
                break
            if b["kind"] not in rl.OPERATION_KINDS or b["position"] in decided:
                continue
            if b["position"] in self.unresolved:        # decided by no rule (§14.2 (d))
                out.append((b["position"], "restore_unresolved"))
                continue
            scope = b["replayable_state"].get("scope_id")
            if scope in self.contained:
                out.append((b["position"], "contained"))
                continue
            if self.replica is not None and b["kind"] == "backup_config":
                with psycopg.connect(self.committer.conninfo, autocommit=True) as conn:
                    switched = self._switch_replica(b, conn)
                if switched is not None:
                    self.log.flush_pending()
                    out.append((b["position"], switched.outcome))
                    continue
            r = self._resolve(b, request_id=None)
            out.append((b["position"], r.outcome))
        return out

    def _decide(self, entry: dict, result: CommitResult, request_id: str | None, *, local_switch=False) -> None:
        if result.outcome == "dispositioned":
            # The row's receipt names the resolution R that dispositioned the entry (§14.2 (d)).
            r = result.result
            if not isinstance(r.get("dispositioned_by"), int):
                raise rl.LogError("a dispositioned outcome names its resolution")
            body = {"kind": "disposition", "decides": entry["position"], "time": _now(),
                    "resolution": r["dispositioned_by"], "choice": r.get("choice"),
                    "receipt": {"error": "unresolved_historical", "dispositioned_by": r["dispositioned_by"],
                                "result_ref": result.result_id}}
        elif result.outcome == "committed":
            body = {"kind": "commit", "decides": entry["position"], "time": _now(),
                    "canonical_position": result.position, "result_ref": result.result_id,
                    "created": entry["allocated_ids"]}
        else:
            code = result.result.get("error")
            reason = VOID_REASON.get(code)
            if reason is None:
                raise rl.LogError(f"refusal {code!r} has no void reason class")
            identities = {k: result.result[k] for k in RECEIPT_IDENTITY_FIELDS
                          if isinstance(result.result.get(k), str)
                          and (is_id(result.result[k]) or result.result[k].isdigit())}
            body = {"kind": "void", "decides": entry["position"], "time": _now(),
                    "reason_class": reason,
                    "receipt": {"error": code, "result_ref": result.result_id, "identities": identities}}
        try:
            self.log.append(body, flush=not local_switch)
        except rl.CopyUnavailable:
            # The decision is durable locally; nothing is acknowledged until it is off-site.
            raise UpmsError("recovery_log_unavailable", pending=True, request_id=request_id) from None

    # ---------------------------------------------------------------- start-up step (d)

    def resolve_unresolved(self) -> list[tuple[int, str]]:
        """Decide every operation entry that has no decision, in position order (§14.2 (d)),
        from the log and the canonical store alone."""
        with self._lock:
            self.log.flush_pending()
            out = self._resolve_before(self.log.head + 1)
            self.complete_implied()
            return out

    def complete_implied(self) -> None:
        """Every committed entry's implications, appended where a crash left them out: a
        ``restore_resolution`` whose disposition is missing gets it (SC-D445-01, F-R6A-02)."""
        decided = self.log.resolved()
        for e in self.log.entries():
            b = e.body
            d = decided.get(b["position"])
            if b["kind"] in rl.OPERATION_KINDS and d is not None and d.body["kind"] == "commit" \
                    and hasattr(self.handlers.get(b["kind"]), "after_commit"):
                self._after_commit(b, CommitResult(d.body.get("canonical_position"), "committed", {}, True,
                                                   d.body.get("result_ref")), None)


# Operations that act on restore's own state and may run while a scope is contained: the owner's
# resolutions and reviews, and the restore record (§14.4 step 3, §14.6).
RESTORE_OPERATIONS = frozenset({"restore", "restore_resolution", "restore_review"})
# Kinds admitted by scope even while their result scope is contained: the backup writer's
# inventory, which keeps running (§14.6) and names no scope of its own (reading I-49).
SCOPE_ADMISSION_EXEMPT = RESTORE_OPERATIONS | {"archive_copy"}


def entry_scope(body: dict) -> str:
    """The scope an operation entry's containment applies to: its target scope, else the scope
    protecting its result (configuration and inventory entries name none)."""
    s = body["replayable_state"]
    return s.get("scope_id") or s.get("review_scope") or body["result_scope"]


def _never(txn: Txn) -> dict:
    raise AssertionError("a stored request is never applied again")


# -------------------------------------------------------------------- one kind: permission_revision

_RIGHTS = re.compile(r"^[r-][w-][c-][m-]$")


class PermissionRevision:
    """``set_permissions`` (§7.3) as a log-first operation of kind ``permission_revision``.

    Arguments: ``scope_id``, ``expected_revision`` (the caller's current
    revision) and ``entries`` (exactly one ``owner`` and at most one ``other``
    entry, each only ``who`` and ``rights``). The replayable state is the scope,
    the new revision number and the complete entry list (§14.1); nothing else
    from the caller enters the log. Only the scope's owner may revise its
    permissions; that direct entry is the only route (§7.3) is checked by the
    operation layer once the command line exists.
    """

    kind = "permission_revision"

    def validate(self, args: dict) -> dict:
        if set(args) != {"scope_id", "expected_revision", "entries"}:
            raise UpmsError("plan_invalid", reason="permission_arguments")
        scope, expected, entries = args["scope_id"], args["expected_revision"], args["entries"]
        if not is_id(scope) or not isinstance(expected, int) or isinstance(expected, bool) or expected < 1:
            raise UpmsError("plan_invalid", reason="permission_arguments")
        if not isinstance(entries, list) or not 1 <= len(entries) <= 2:
            raise UpmsError("plan_invalid", reason="permission_entries")
        clean = []
        for e in entries:
            if not isinstance(e, dict) or set(e) != {"who", "rights"} \
                    or e["who"] not in ("owner", "other") or not isinstance(e["rights"], str) \
                    or not _RIGHTS.fullmatch(e["rights"]):
                raise UpmsError("plan_invalid", reason="permission_entries")
            clean.append({"who": e["who"], "rights": e["rights"]})
        whos = [e["who"] for e in clean]
        if len(set(whos)) != len(whos) or "owner" not in whos:
            raise UpmsError("plan_invalid", reason="permission_entries")
        return {"scope_id": scope, "expected_revision": expected,
                "entries": sorted(clean, key=lambda e: e["who"])}

    def authorize(self, conn: psycopg.Connection, principal: str, state: dict) -> None:
        """The scope's owner, holding the current ``manage`` right on it (§7.3; F-I3-06)."""
        row = conn.execute("SELECT owner FROM canonical.scope WHERE scope_id = %s",
                           (state["scope_id"],)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        if row[0] != principal:
            raise UpmsError("forbidden")
        authz.require_scope(conn, authz.Caller(principal), state["scope_id"], "m")

    def _current(self, conn: psycopg.Connection, scope: str) -> int | None:
        return conn.execute("SELECT max(revision_no) FROM canonical.permission_revision"
                            " WHERE scope_id = %s", (scope,)).fetchone()[0]

    def prepare(self, conn: psycopg.Connection, principal: str, state: dict) -> Prepared:
        current = self._current(conn, state["scope_id"])
        if current is None:
            raise UpmsError("not_found_or_unauthorized")
        if current != state["expected_revision"]:           # the caller's expected revision (§6.2)
            raise UpmsError("revision_conflict", current_revision=str(current))
        return Prepared(
            replayable_state={"scope_id": state["scope_id"], "revision_no": current + 1,
                              "entries": state["entries"]},
            allocated_ids=[new_id()], needed_refs=[state["scope_id"]],
            preconditions={"current_revision": current}, result_scope=state["scope_id"])

    def preconditions_hold(self, conn: psycopg.Connection, entry: dict) -> bool:
        return self._current(conn, entry["replayable_state"]["scope_id"]) == \
            entry["preconditions"]["current_revision"]

    def _insert_revision(self, txn: Txn, s: dict) -> None:
        txn.conn.execute(
            "INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id,"
            " commit_position, committed_at, entries) VALUES (%s, %s, %s, %s, %s, %s)",
            (s["scope_id"], s["revision_no"], txn.tenant_id, txn.position, txn.committed_at,
             Jsonb(s["entries"])))

    def _write(self, txn: Txn, entry: dict) -> None:
        s = entry["replayable_state"]
        control_id = entry["allocated_ids"][0]
        txn.insert("record", {"revision_id": control_id, "logical_id": control_id, "kind": "control",
                              "home_scope": s["scope_id"],
                              "owner": entry["request_binding"]["principal"], "schema_version": 1,
                              "source_classes": ["A"]})
        txn.insert("control", {"revision_id": control_id, "control_kind": "permission_revision",
                               "target_refs": [s["scope_id"]], "state": "applied"})
        self._insert_revision(txn, s)
        txn.advance_epoch(s["scope_id"], evidence=False, barrier=True)
        txn.outbox("permission_revised", [s["scope_id"]])

    def apply_live(self, txn: Txn, entry: dict) -> dict:
        s = entry["replayable_state"]
        current = self._current(txn.conn, s["scope_id"])
        if current is None:
            raise UpmsError("not_found_or_unauthorized")
        if current != entry["preconditions"]["current_revision"]:
            raise UpmsError("revision_conflict", current_revision=str(current))
        self._write(txn, entry)
        return {"scope_id": s["scope_id"], "revision_no": s["revision_no"],
                "control_id": entry["allocated_ids"][0]}

    def apply_decided(self, txn: Txn, entry: dict) -> None:
        """Re-establish a decided revision from the entry alone (restore, §14.4), idempotently.

        If that revision is present it must hold the entry's list; a newer revision
        stands (only newer permission state replaces older, §14.4). If it is missing,
        it and its control record are written with the entry's identities.
        """
        s = entry["replayable_state"]
        row = txn.conn.execute("SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                               " AND revision_no = %s", (s["scope_id"], s["revision_no"])).fetchone()
        if row is not None:
            if row[0] != s["entries"]:
                raise rl.LogError(f"permission revision {s['revision_no']} differs from its log entry")
            return
        current = self._current(txn.conn, s["scope_id"])
        if current is not None and current > s["revision_no"]:
            return                              # a newer revision stands; the older one is history
        exists = txn.conn.execute("SELECT 1 FROM canonical.record WHERE revision_id = %s",
                                  (entry["allocated_ids"][0],)).fetchone()
        if exists is None:
            self._write(txn, entry)
        else:
            self._insert_revision(txn, s)


class SessionGrant:
    """Log-first revisions of an owner's grant to one session (D4 §§4.4, 7.3, 14.1)."""

    kind = "session_grant"

    def validate(self, args: dict) -> dict:
        from .bootstrap import DEFAULT_SESSION_GRANT

        if (set(args) != {"scope_id", "session_id", "expected_revision", "grant", "transmitter"}
                or not is_id(args.get("scope_id")) or not is_id(args.get("session_id"))
                or not is_id(args.get("transmitter"))
                or type(args.get("expected_revision")) is not int or args["expected_revision"] < 0):
            raise UpmsError("plan_invalid", reason="session_grant_arguments")
        grant = args["grant"]
        if (not isinstance(grant, dict) or set(grant) != set(DEFAULT_SESSION_GRANT)
                or any(type(v) is not bool for v in grant.values())):
            raise UpmsError("plan_invalid", reason="session_grant_rights")
        return args

    def require_transmitter(self, conn, principal: str, transmitter: str | None) -> None:
        if conn.execute(
                "SELECT 1 FROM canonical.principal p JOIN canonical.principal h USING (tenant_id)"
                " WHERE h.principal_id = %s AND p.principal_id = %s"
                " AND p.principal_kind = 'service' AND p.service_name = 'cli'",
                (principal, transmitter)).fetchone() is None:
            raise UpmsError("forbidden", reason="transmitter")

    def authorize(self, conn, principal: str, state: dict) -> None:
        scope, session = state["scope_id"], state["session_id"]
        # Older authenticated log entries were admitted by the daemon's transmitter gate.
        if "transmitter" in state:
            self.require_transmitter(conn, principal, state["transmitter"])
        if conn.execute(
                "SELECT 1 FROM canonical.scope c JOIN canonical.session s ON s.tenant_id = c.tenant_id"
                " WHERE c.scope_id = %s AND s.session_id = %s AND c.owner = %s AND s.principal_id = c.owner"
                " AND s.ended_by_restore IS NULL", (scope, session, principal)).fetchone() is None:
            raise UpmsError("forbidden")
        authz.require_scope(conn, authz.Caller(principal), scope, "m")
        if state["grant"]["manage"]:
            raise UpmsError("forbidden", reason="session_manage")

    def _current(self, conn, state: dict) -> int:
        return conn.execute(
            "SELECT coalesce(max(revision_no), 0) FROM canonical.session_grant"
            " WHERE session_id = %s AND scope_id = %s", (state["session_id"], state["scope_id"])).fetchone()[0]

    def prepare(self, conn, principal: str, state: dict) -> Prepared:
        del principal
        current = self._current(conn, state)
        if current != state["expected_revision"]:
            raise UpmsError("revision_conflict", current_revision=str(current))
        return Prepared(replayable_state={"scope_id": state["scope_id"], "session_id": state["session_id"],
                                          "revision_no": current + 1, "grant": state["grant"],
                                          "transmitter": state["transmitter"]},
                        allocated_ids=[], needed_refs=[state["session_id"], state["scope_id"]],
                        preconditions={"current_revision": current}, result_scope=state["scope_id"])

    def preconditions_hold(self, conn, entry: dict) -> bool:
        return self._current(conn, entry["replayable_state"]) == entry["preconditions"]["current_revision"]

    def _append(self, txn: Txn, state: dict) -> None:
        txn.insert("session_grant", {"scope_id": state["scope_id"], "session_id": state["session_id"],
                                     "revision_no": state["revision_no"], "grant_rights": state["grant"]})

    def apply_live(self, txn: Txn, entry: dict) -> dict:
        from . import release

        state = entry["replayable_state"]
        current = self._current(txn.conn, state)
        if current != entry["preconditions"]["current_revision"]:
            raise UpmsError("revision_conflict", current_revision=str(current))
        principal = entry["request_binding"]["principal"]
        scope, session = state["scope_id"], state["session_id"]
        prior = authz.session_grant(txn.conn, session, scope, principal) or {}
        self._append(txn, state)
        result = {"session_id": session, "revision_no": state["revision_no"]}
        if any(prior.get(right) is True and not enabled for right, enabled in state["grant"].items()):
            result["barrier_cutoff"] = release.fence(txn, [scope], principal).cutoff
        txn.outbox("session_grant_revised", [session, scope])
        return result

    def apply_decided(self, txn: Txn, entry: dict) -> None:
        state = entry["replayable_state"]
        scope, session, revision = (state[k] for k in ("scope_id", "session_id", "revision_no"))
        row = txn.conn.execute(
            "SELECT grant_rights FROM canonical.session_grant WHERE tenant_id = %s AND scope_id = %s"
            " AND session_id = %s AND revision_no = %s",
            (txn.tenant_id, scope, session, revision)).fetchone()
        if row is not None:
            if row[0] != state["grant"]:
                raise rl.LogError("session grant differs from its log entry")
            return
        if self._current(txn.conn, state) > revision:
            return
        # A session created after the backup cut may not have survived that cut.
        if not txn.conn.execute("SELECT 1 FROM canonical.session WHERE tenant_id = %s AND session_id = %s",
                                (txn.tenant_id, session)).fetchone():
            return
        txn._committer.require_local(txn.conn, scope=scope)
        self._append(txn, state)
