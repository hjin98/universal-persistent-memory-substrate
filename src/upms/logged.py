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

**Order.** Required copies receive the log prefix in position order. Earlier
operations are ordinarily decided in that order too. An admitted live
deletion barrier can pass an unrelated decision blocked by the key service.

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
import threading
import time
from contextlib import ExitStack, contextmanager, nullcontext
from contextvars import copy_context
from dataclasses import dataclass, replace
from typing import Callable, Protocol

import psycopg
from psycopg.types.json import Jsonb

from .db.serving import connect, is_outage
from . import authz, barrier_times, crypto, recovery_log as rl, release, secondary_custody
from .committer import TERMINAL, CommitResult, Committer, FairLock, Txn, request_ref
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


@dataclass
class Unlogged:
    """What ``prepare`` returns for a request whose effect the recovery log does not keep: ``apply`` commits it
    under the request's own binding, so a repeat gets its stored result."""

    result_scope: str
    apply: Callable[[Txn], dict]


class Handler(Protocol):
    kind: str

    def validate(self, args: dict) -> dict: ...

    def authorize(self, conn: psycopg.Connection, principal: str, state: dict) -> None: ...

    def prepare(self, conn: psycopg.Connection, principal: str, state: dict) -> Prepared | Unlogged: ...

    def preconditions_hold(self, conn: psycopg.Connection, entry: dict) -> bool: ...

    def apply_live(self, txn: Txn, entry: dict) -> dict: ...

    def apply_decided(self, txn: Txn, entry: dict) -> None: ...


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="microseconds")


class LoggedOperations:
    def __init__(self, committer: Committer, log: rl.RecoveryLog,
                 handlers: dict[str, Handler], *, hook=lambda _: None, observed_at_start=False) -> None:
        self.committer = committer
        self.log = log
        self.handlers = handlers
        self.replica = committer.replica
        self._observed_at_start = observed_at_start
        self.hook = hook
        self.log.hook = hook
        self.contained = committer.contained     # shared: capture and release check it too (F-I6-04)
        # Positions of operation entries a restore left unresolved and nothing has decided since
        # (§14.2 (d), §14.4 step 3): no rule decides them.
        self.unresolved: set[int] = set()
        self._lock = FairLock()
        self.backup_config_lock = threading.Lock()  # acquired before the operation lock
        self._working = ()
        self._reconnecting = False
        self.publication_ready = threading.Event()
        # Serializes whole restore resolutions, child delivery included (restore.resolve; F-R6U-01).
        # Separate from ``_lock``, which the ordinary path takes inside a resolution.
        self.resolution_lock = threading.Lock()
        committer.pending_request = self._pending_reference   # one request identity across operations
        committer.settle_log = lambda: self.log.settle()
        committer.reissued_preview = self.reissued_preview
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
        histories = (b.get("replayable_state", {}).get("secondary_history") for b in entries.values())
        self._secondary_epoch = max((binding["epoch"] for history in histories if isinstance(history, list)
                                     for binding in history if secondary_custody.valid(binding)), default=0)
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
    def _operation_lock(self, *, settle=True):
        with barrier_times.turn(self._lock):
            if self.replica is not None and self.replica.log_conflicted:
                raise rl.PositionConflict("replica log requires recovery")
            try:
                if settle:
                    self.log.settle()  # Before consulting the request entry (RL-1 (i)).
                yield
            except rl.PositionConflict:
                if self.replica is not None:
                    self.replica.log_conflicted = self.replica.startup_replay = True
                raise

    def _unpublished(self):
        return {revision for kind in ("correction", "redaction") if kind in self.handlers
                for revision in list(self.handlers[kind].unpublished)}

    def publish_waiting(self, due=None):
        """Publish the texts of completed changes that are still staged (F-B29-03), without the operations' lock:
        no other operation waits for a file (F-GP42-03)."""
        for kind in ("correction", "redaction"):
            if kind in self.handlers:
                self.handlers[kind].retry_publication(due)

    def run(self, *, principal: str, request_id: str, operation: str, args: dict,
            transmitter: str | None = None, requested: dict | None = None, watch_fence=False,
            finish=None, retry_only=False) -> CommitResult:
        """``requested`` is what the client sent, if ``args`` also has values that were filled in for it.
        The request's identity covers only the former, so that a repeat is the same request (§6.2; F-B10-03)."""
        logical = args if requested is None else requested
        binding = self.committer.binding(principal, request_id, operation, logical)   # validates request_id

        def authorize_missing(conn, row, cutoff):
            handler = self.handlers[operation]
            state = handler.validate({**args, "transmitter": transmitter} if operation == SessionGrant.kind else args)
            self.authorize_canonical_fence(conn, row, cutoff, principal, request_id, operation, state, transmitter)

        def prove(error):
            with self._reply_errors(binding, request_id, transmitter, authorize_missing=authorize_missing):
                raise error

        crypto.answers(request_id, prove)
        with (self._reply_errors(binding, request_id, transmitter, authorize_missing=authorize_missing),
              self.committer.key_cache.attempt()):
            self._retry_pending(binding, request_id, transmitter, authorize_missing=authorize_missing)
            def run():
                return self._run(binding, request_id, operation, args, transmitter, retry_only=retry_only)

            result = self._watch_fence(binding, request_id, transmitter, run, authorize_missing) if watch_fence else run()
            if finish is not None:
                finish(result)
            crypto.admit()                      # late, it still says what came of the request
            return result

    def _run(self, binding, request_id, operation, args, transmitter, *, retry_only=False):
        principal = binding["principal"]
        handler = self.handlers[operation]
        settings = self.backup_config_lock if operation == "backup_config" else nullcontext()
        with (settings, self._operation_lock(), self._working_on(binding),
              connect(self.committer.conninfo, autocommit=True) as conn):
            if self.replica is not None and self.replica.configuration_pending:
                self._reconcile_replica_configuration(conn)
            if self.replica is not None and self.replica.startup_pending:
                if operation != "backup_config" or args.get("replica_enabled") is not False:
                    raise UpmsError("recovery_log_unavailable")
            if operation == SessionGrant.kind:
                handler.require_transmitter(conn, principal, transmitter)
                args = {**args, "transmitter": transmitter}
            # The request's durable identity comes first (F-I3-01): a pending entry under this
            # reference with other arguments is a conflict, and a stored result is replayed or
            # conflicts, before validation could store a refusal under the reference.
            pending = self._pending_for(binding)
            row = self.committer.stored(conn, binding)
            if retry_only and row is None and pending is None:
                raise UpmsError("revision_conflict", reason="no_admitted_answer")
            try:
                state = handler.validate(args)
            except UpmsError as e:
                return self._refuse_unlogged(binding, operation, e, scope=None)
            if operation == "backup_config" and state["replica_enabled"] and self.replica is None:
                return self._refuse_unlogged(binding, operation,
                                             UpmsError("plan_invalid", reason="replica_unconfigured"), scope=None)
            scope = state.get("scope_id")
            # The new request of a ``--reissue`` goes on beside the entries that keep its scope closed (§14.6). A
            # deletion's is the confirmation of its own preview.
            closed = self.contained
            if closed and operation in CONFIRMED and pending is None and row is None:
                caller = authz.Caller(principal, args.get("actor_session"))
                closed = closed.keys() - {self.reissued_preview(conn, args.get("preview_id"), caller, request_id)}
            elif closed:
                closed = closed.keys() - {self._reissued(principal, request_id, operation)}
            if scope in closed and operation not in RESTORE_OPERATIONS:
                raise UpmsError("restore_unresolved", scope=scope)
            if pending is not None and pending["position"] in self.unresolved:
                # A retry of an entry restore left unresolved is never executed (F-R6A-01).
                raise UpmsError("restore_unresolved", scope=entry_scope(pending))
            # §14.5 permits the owner to disable a lost replica before resolving
            # contained entries. The receipt's scope is not the switch's scope.
            # It permits the switch alone: every other setting stays as it is (F-RP9-02).
            disabling = (operation == "backup_config" and not state["replica_enabled"]
                         and self.replica is not None and self.replica.active
                         and self._changes_only_the_switch(conn, state))
            if row is not None:
                self.log.finish_preparation(binding)
                if row[4] is not None and operation not in SCOPE_ADMISSION_EXEMPT:
                    logged = self.log.entry(row[4])
                    # A configuration names no scope. Its stored result returns (§6.2; F-RP9-01),
                    # unless its own entry is one that restore left unresolved.
                    if (logged is not None and entry_scope(logged.body) in closed
                            and (operation != "backup_config" or row[4] in self.unresolved)):
                        raise UpmsError("restore_unresolved", scope=entry_scope(logged.body))
                return self._stored(binding, operation, handler, state, row, request_id)
            if pending is None:
                if "deletion_id" in state and (operation == "deletion_barrier" or
                        operation == "deletion_cancel" and state.get("reason_class") == "preview_changed"):
                    # The operation lock has reconciled any uncertain local append.
                    # Settle a cancellation of this deletion before admitting controller work.
                    self._settle_cancellation(state)
                    handler.require_scheduled(conn, state)
                body = self.log.retry_operation(binding, self.committer.key_cache.takes)
                if body is None:
                    with getattr(handler, "reading", nullcontext)():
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
                        if admit in closed and operation not in SCOPE_ADMISSION_EXEMPT and not disabling:
                            raise UpmsError("restore_unresolved", scope=admit)
                        if isinstance(p, Unlogged):
                            return self._commit_unlogged(binding, operation, p.apply, scope=admit)
                        if p.stage is not None:
                            try:
                                handler.stage(p)
                            except UpmsError as e:
                                if e.code not in TERMINAL:
                                    raise
                                return self._refuse_unlogged(binding, operation, e, scope=admit)
                            p = replace(p, stage=None)          # a redaction's opened text waits for no log (F-B19-02)
                    body = {"kind": handler.kind, "time": _now(), "request_binding": binding,
                            "allocated_ids": p.allocated_ids, "result_id": new_id(),
                            "replayable_state": p.replayable_state, "needed_refs": p.needed_refs,
                            "preconditions": p.preconditions, "result_scope": p.result_scope}
                    history = secondary_custody.unlogged(conn, self.committer.tenant_id, self._secondary_epoch)
                    if history:
                        body["replayable_state"]["secondary_history"] = history
                wire_body = self.log.prepare_operation(body, self.hook)
                # Admission (F-I5-01): under the committer's commit lock, which every non-logged
                # commit holds while it checks the reservation, confirm that no result was stored
                # meanwhile and append the entry locally. The off-site send follows, outside it.
                with barrier_times.turn(self.committer._commit_lock):
                    row = self.committer.stored(conn, binding)
                    if row is None:
                        try:
                            if operation == "deletion_cancel" and state.get("reason_class") != "preview_changed":
                                entry = self.log.append(wire_body, flush=False, admission=lambda:
                                    handler.cancellation_admission(conn, principal, state)).body
                            elif operation == "attestation" and state["kind"] == "attest_no_outside_copies":
                                entry = self.log.append(wire_body, flush=False, check=lambda:
                                    handler.check_outside(conn, state, "before_append")).body
                            else:
                                entry = self.log.append(wire_body, flush=False).body
                        except UpmsError as error:
                            if error.code != "deletion_too_late" and not (
                                    operation == "attestation" and error.code == "revision_conflict"):
                                raise
                            self.log.finish_preparation(binding)
                            return self._refuse_unlogged(binding, operation, error, scope=wire_body["result_scope"])
                        if "state_parts" in entry:
                            entry = {**entry, "replayable_state": body["replayable_state"]}
                self.log.finish_preparation(binding)
                if row is None:
                    for seen in entry["replayable_state"].get("secondary_history", ()):
                        self._secondary_epoch = max(self._secondary_epoch, seen["epoch"])
                if row is not None:
                    return self._stored(binding, operation, handler, state, row, request_id)
            else:
                self.log.finish_preparation(binding)
                entry = pending
            if self.replica is not None and self.replica.active:
                self.replica.hook("replica.after_local_append")
            switched = self._switch_replica(entry, conn)
            if switched is not None:
                if self.replica.active:
                    self.log.flush_pending()
                return switched
            self.log.flush_pending()
            if self.replica is not None and self.replica.active:
                self.replica.hook("replica.before_canonical")
            self._resolve_before(entry["position"], barrier=entry if operation == "deletion_barrier" else None)
            return self._resolve(entry, request_id=request_id)

    def _settle_cancellation(self, state):
        barrier = {"kind": "deletion_barrier", "replayable_state": state}
        if self.log.pending:
            self.log.flush_pending()
        for position in self.log.unresolved_positions():
            entry = self.log.entry(position).body
            if entry["kind"] != "deletion_cancel" or not _changes_later_operation(entry, barrier):
                continue
            if position in self.unresolved or entry_scope(entry) in self.contained:
                raise UpmsError("restore_unresolved", scope=entry_scope(entry))
            self._resolve_before(position + 1, barrier=barrier)

    def _watch_fence(self, binding, request_id, transmitter, run, authorize_missing=None):
        """Own the reply independently of decision I/O. The worker owns log completion."""
        done, answer = threading.Event(), []

        def resolve():
            try:
                answer.append(run())
            except BaseException as error:
                answer.append(error)
            finally:
                done.set()

        threading.Thread(target=copy_context().run, args=(resolve,), daemon=True).start()
        with connect(self.committer.conninfo, autocommit=True) as conn:
            while True:
                finished = done.wait(0.025)
                entry, row = self._reply_entry(conn, binding, committed_only=True)
                if entry is not None or row is not None:
                    self._reply_fence(conn, entry, row, request_id, transmitter, authorize_missing)
                    break
                if finished:
                    break
        done.wait()
        if isinstance(answer[0], BaseException):
            raise answer[0]
        return answer[0]

    def _reply_fence(self, conn, entry, row, request_id, transmitter, authorize_missing=None):
        """Prove holder and send clearance after commit, before acknowledging its result."""
        cutoff = {}

        def authorize(conn):
            if entry is not None:
                self._authorize_reply(conn, entry, request_id, transmitter)
            elif authorize_missing is not None:
                authorize_missing(conn, row, cutoff)
            else:
                raise UpmsError("recovery_log_unavailable")

        try:
            if row is not None and row[1] == "committed":
                cutoff = release.cutoff_at(conn, self.committer.tenant_id, row[3])
                cutoff.update(self.committer.reader_cutoffs.get(row[2], {}))
                if cutoff:
                    release.wait_for_senders(self.committer, cutoff)
                barrier_times.mark("cleared")
        except UpmsError as error:
            if error.code == "barrier_deadline_failed":
                def validate(txn):
                    try:
                        authorize(txn.conn)
                    except UpmsError:
                        raise release.RetryReply from None

                error._validate_reply = validate
            raise
        finally:
            if entry is not None or row is not None and row[1] == "committed" and cutoff:
                authorize(conn)

    @contextmanager
    def _working_on(self, binding):
        """Publish the bindings owned by the serialized resolver, without making readers wait for it."""
        previous = self._working
        self._working = (*previous, binding)
        try:
            yield
        finally:
            self._working = previous

    def _retry_pending(self, binding, request_id, transmitter=None, *, watch_fence=False, authorize_missing=None):
        active = next((b for b in self._working if b["request_ref"] == binding["request_ref"]),
                      binding if self._reconnecting or watch_fence else None)
        if active is None:
            return
        with connect(self.committer.conninfo, autocommit=True) as conn:
            entry, row = self._reply_entry(conn, active)
            if entry is None:
                if row is not None:
                    self._reply_fence(conn, None, row, request_id, transmitter,
                                      authorize_missing if binding == active else None)
                return
            if binding != active:
                self._authorize_reply(conn, entry, request_id, transmitter)
                raise UpmsError("idempotency_conflict")
            self._reply_fence(conn, entry, row, request_id, transmitter)
            if (active in self._working or self._reconnecting) and self._decision(entry) is None:
                raise self._still_true(UpmsError("pending", request_id=request_id), active, entry, row, transmitter, request_id)

    def _still_true(self, error, binding, entry, row, transmitter, request_id):
        """The refusal, checked again when it is recorded: one chosen before the commit is chosen again after it, and
        one that names the request's phase needs the caller's right to that request still."""
        def validate(txn):
            landed = self.committer.stored(txn.conn, binding) if row is None else None
            if (landed is not None and landed[1] == "committed"
                    and bytes(landed[0]).hex() == binding["request_digest"]):
                raise release.RetryReply
            if entry is not None:
                try:
                    self._authorize_reply(txn.conn, entry, request_id, transmitter)
                except UpmsError:
                    raise release.RetryReply from None

        error._validate_reply = validate
        return error

    def _decision(self, entry):
        decisions = self.log.resolved()
        pending = self.log.pending
        decision = decisions.get(entry["position"])
        if decision is None or decision.position in pending:
            return None
        if entry["kind"] == "restore_resolution" and decision.body["kind"] == "commit":
            old = decisions.get(entry["replayable_state"]["old_position"])
            if (old is None or old.position in pending or old.body["kind"] != "disposition"
                    or old.body["resolution"] != entry["position"]):
                return None
        return decision

    @contextmanager
    def _reply_errors(self, binding, request_id, transmitter=None, *, authorize_missing=None):
        """A dependency error describes only the phase proved for this request."""
        try:
            yield
        except (UpmsError, psycopg.Error) as failure:
            error = UpmsError("payload_unavailable", reason="database") if is_outage(failure) else failure
            if not isinstance(error, UpmsError) or (
                    error.code not in UNAVAILABLE and error.code != "recovery_log_unavailable"):
                raise
            fields = {k: v for k, v in error.fields.items()
                      if k not in ("pending", "request_id", "outcome", "result_available")}
            with connect(self.committer.conninfo, autocommit=True) as conn:
                try:
                    entry, row = self._reply_entry(conn, binding)
                except UpmsError as refused:
                    if refused.code == "fenced" and error is not failure:
                        raise failure from None         # the serving session is lost: M5 has its own answer
                    raise
                decided = row is not None and row[4] is None    # refused before it had an entry
                self._reply_fence(conn, entry, row, request_id, transmitter, authorize_missing)
                if entry is not None:
                    decision = self._decision(entry)
                    if decision is None:
                        fields.update(pending=True, request_id=request_id)
                    elif row is not None:
                        result_ref = (decision.body.get("result_ref") or
                                      decision.body.get("receipt", {}).get("result_ref"))
                        outcome = {"commit": "committed", "void": "void", "disposition": "dispositioned"}
                        decided = (result_ref == row[2] and outcome.get(decision.body["kind"]) == row[1]
                                   and decision.body.get("canonical_position", row[3]) == row[3])
                if decided:
                    fields.update(result_available=False, request_id=request_id, outcome=row[1])
            if isinstance(error, rl.LogError):
                raise error                     # damage is no outage: behind the fence it keeps its own refusal
            raise self._still_true(UpmsError(error.code, **fields), binding, entry, row, transmitter,
                                   request_id) from None

    def _reply_entry(self, conn, binding, *, committed_only=False):
        row = self.committer.stored(conn, binding)
        if row is not None and bytes(row[0]).hex() != binding["request_digest"]:
            return None, None
        if committed_only and (row is None or row[1] != "committed"):
            return None, row
        try:
            position = row[4] if row is not None else self.log.pending_position(
                binding["principal"], binding["request_ref"])
            entry = self.log.entry(position) if position is not None else None
        except (rl.CopyUnavailable, rl.LogError):
            entry = None
        if entry is None or entry.body["request_binding"] != binding:
            return None, row
        return entry.body, row

    def _held(self, entry, request_id):
        """Whether a restore left this entry, or one that closes its scope, unresolved."""
        return self._held_scope(entry_scope(entry), entry["position"], entry["kind"],
                                entry["request_binding"]["principal"], request_id)

    def _held_scope(self, scope, position, kind, principal, request_id):
        return (position in self.unresolved or scope in self.contained and kind not in SCOPE_ADMISSION_EXEMPT
                and scope != self._reissued(principal, request_id, kind))

    def surrendered(self, principal, request_id, args):
        """After an authorization refusal: whether this exact ``set_permissions`` is what took the owner's own
        ``manage`` right (§14.2, Amendment 26). Each fact that the bare acknowledgment needs is proved, and the open
        sends have ended. Then the check to repeat in its accounting transaction, else ``None``: the refusal stands."""
        kind = PermissionRevision.kind
        binding = self.committer.binding(principal, request_id, kind, args)

        def proved(conn, *, wait=False):
            entry, row = self._reply_entry(conn, binding, committed_only=True)
            if (entry is None or entry["position"] in self.unresolved or entry_scope(entry) in self.contained
                    or self._reissued(principal, request_id, kind) is not None
                    or not self.handlers[kind].surrendered(conn, self.committer.tenant_id, entry)):
                return None
            until = time.monotonic() + release.BARRIER_DEADLINE_SECONDS
            while (decision := self._decision(entry)) is None:          # this request may be about to append it
                if not wait or binding not in self._working or time.monotonic() > until:
                    decision = self._decision(entry)
                    break
                time.sleep(0.025)
            return row if (decision is not None and decision.body["kind"] == "commit"
                           and decision.body.get("result_ref") == row[2]
                           and entry["result_id"] == row[2]) else None

        with connect(self.committer.conninfo, autocommit=True) as conn:
            try:
                row = proved(conn, wait=True)
                if row is None:
                    return None
                if cutoff := release.cutoff_at(conn, self.committer.tenant_id, row[3]):
                    release.wait_for_senders(self.committer, cutoff)
            except (UpmsError, rl.CopyUnavailable, rl.LogError):
                return None

        def validate(txn):
            try:
                current = proved(txn.conn)
            except (UpmsError, rl.CopyUnavailable):
                current = None
            if current != row:
                raise release.RetryReply
        return validate

    def _authorize_reply(self, conn, entry, request_id, transmitter):
        binding, kind = entry["request_binding"], entry["kind"]
        state, scope = entry["replayable_state"], entry_scope(entry)
        if self._held(entry, request_id):
            raise UpmsError("restore_unresolved", scope=scope)
        self._authorize_state(conn, binding["principal"], kind, state, scope, transmitter)

    def _authorize_state(self, conn, principal, kind, state, scope, transmitter):
        self.committer.require_local(conn, principal=principal, scope=scope)
        handler = self.handlers[kind]
        if kind == SessionGrant.kind:
            handler.require_transmitter(conn, principal, transmitter)
        authorize = getattr(handler, "authorize_reply", handler.authorize)
        authorize(conn, principal, state)

    def authorize_canonical_fence(self, conn, row, cutoff, principal, request_id, kind, state, transmitter):
        """Authorization for a matched canonical fence whose operation entry cannot be read."""
        scope = state.get("scope_id")
        if kind in CONFIRMED:
            deletion = conn.execute("SELECT scope_id, actor_session, principal, target_revisions"
                                    " FROM canonical.deletion WHERE tenant_id = %s AND log_position = %s"
                                    " AND barrier_position = %s", (self.committer.tenant_id, row[4], row[3])).fetchone()
            if deletion is None or deletion[:3] != (scope, state.get("actor_session"), principal):
                raise UpmsError("not_found_or_unauthorized")
            state = {**state, "targets": deletion[3]}
        for affected in (scope,) if scope else cutoff:
            if self._held_scope(affected, row[4], kind, principal, request_id):
                raise UpmsError("restore_unresolved", scope=affected)
        self._authorize_state(conn, principal, kind, state, scope, transmitter)

    def receipt_check(self, principal, request_id, operation, logical, result, transmitter=None):
        """Recheck the exact logged result at the transaction recording its delivery."""
        binding = self.committer.binding(principal, request_id, operation, logical)

        def validate(txn):
            entry, row = self._reply_entry(txn.conn, binding)
            if row is None or row[1:3] != (result.outcome, result.result_id):
                raise release.RetryReply
            if row[4] is None:          # a pre-entry refusal has no logged phase
                return
            if entry is None or self._decision(entry) is None:
                raise release.RetryReply
            try:
                self._authorize_reply(txn.conn, entry, request_id, transmitter)
            except UpmsError:
                raise release.RetryReply from None
        return validate

    def _changes_only_the_switch(self, conn, state) -> bool:
        from .backup import current_config

        cfg = current_config(conn, self.committer.tenant_id) or {
            "targets": [], "recovery_public_key": None, "signing_public_key": None}
        return all(state[k] == cfg[k] for k in ("targets", "recovery_public_key", "signing_public_key"))

    def known(self, principal: str, request_id: str) -> bool:
        """Whether an earlier call with this request identity has a stored result or a pending entry."""
        ref = request_ref(self.committer.request_key, self.committer.tenant_id, principal, request_id)
        with self._operation_lock(), connect(self.committer.conninfo, autocommit=True) as conn:
            return self._pending_reference(principal, ref) or self.committer.stored(
                conn, {"principal": principal, "request_ref": ref.hex()}) is not None

    def _reconcile_replica_configuration(self, conn):
        """Use the latest committed mode, including after an uncertain switch."""
        from .backup import current_config

        with self.committer._commit_lock:
            cfg = current_config(conn, self.committer.tenant_id)
            replica = self.replica
            if cfg and cfg["replica_enabled"]:
                secondary_custody.admit_observed(conn, self.committer.tenant_id, replica)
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
        if enabled:
            replica.probe_mirror(short=True)
        else:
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

    @contextmanager
    def _observe_reconnect(self):
        self._reconnecting = self.replica is not None and not self.replica.startup_replay
        try:
            yield
        finally:
            self._reconnecting = False

    def retry_replica(self):
        """Resolve logged work after reconnect, preserving startup's serve gate."""
        if self.replica is None:
            return
        if self._observed_at_start:
            # Startup sampled before reconciling the log. Leave a slow mark
            # to the first retry after startup has released its exclusions.
            self._observed_at_start = False
        else:
            with connect(self.committer.conninfo, autocommit=True) as conn:
                secondary_custody.observe_configured(self.committer, conn)
        with self._operation_lock(settle=False), self._observe_reconnect():     # damage must be repaired before that
            with connect(self.committer.conninfo, autocommit=True) as conn:
                self._reconcile_replica_configuration(conn)
            if self.replica.active:
                copy = self.replica.log_copy if self.replica.startup_pending else self.log.offsite
                if self.log.repair_needed and copy is not None:
                    self.log.reconcile_offsite(copy)
                    self.reload_restore_state()
                    self.replica.startup_pending = False
                self._finish_pending_disable()
            if self.replica.active:
                if self.replica.startup_pending:
                    if self.replica.log_copy is None:
                        raise rl.CopyUnavailable
                    self.log.reconcile_offsite(self.replica.log_copy)
                    self.reload_restore_state()
                    self.replica.startup_pending = False
            self.log.settle()
            if self.replica.active:
                with self.committer._commit_lock:
                    self.replica.enable(self.committer.kms)
            reconciled = False
            try:
                self.log.flush_pending()
            except rl.CopyUnavailable as error:
                if not self.replica.active or error.copy == "local":
                    raise
                self.log.reconcile_offsite(self.replica.log_copy)
                reconciled = True
            if reconciled:
                self.reload_restore_state()
            if self.replica.startup_replay:
                self._resolve_before(self.log.head + 1)
            else:
                self._resolve_live()
            self.complete_implied()

    def _resolve_live(self):
        """After reconnect, use the same prerequisite walk as a live barrier call."""
        try:
            return self._resolve_before(self.log.head + 1)
        except UpmsError as error:
            if not _key_block(error):
                raise
        for position in self.log.unresolved_positions():
            entry = self.log.entry(position).body
            if (entry["kind"] != "deletion_barrier" or position in self.unresolved
                    or entry_scope(entry) in self.contained):
                continue
            try:
                self._resolve_before(position, barrier=entry)
                self._resolve(entry, request_id=None, receipt=False)
            except UpmsError as error:
                if not _key_block(error):
                    raise
        # Keep any remaining outage visible to the retry loop.
        return self._resolve_before(self.log.head + 1)

    def _finish_pending_disable(self):
        decided = self.log.resolved()
        entries = self.log.entries()
        with connect(self.committer.conninfo, autocommit=True) as conn:
            for entry in entries:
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
        return self._commit_unlogged(binding, operation, refuse, scope)

    def _commit_unlogged(self, binding, operation, apply, scope) -> CommitResult:
        with connect(self.committer.conninfo, autocommit=True) as conn:
            result_scope = self.committer.result_scope_for(conn, binding["principal"],
                                                           scope if scope and is_id(scope) else None)
        return self.committer.commit_bound(binding=binding, operation=operation,
                                           result_scope=result_scope,
                                           authorize=lambda t: None, apply=apply)

    def _stored(self, binding, operation, handler, state, row, request_id) -> CommitResult:
        """A request with a canonical row returns its stored result (§6.2) once its decision,
        if it has a log entry, is durable in both copies; a lost decision is appended."""
        if bytes(row[0]).hex() != binding["request_digest"]:
            with connect(self.committer.conninfo, autocommit=True) as conn:
                handler.authorize(conn, binding["principal"], state)
            raise UpmsError("idempotency_conflict")
        if self.replica is not None and operation == "backup_config" and row[1] == "committed":
            with connect(self.committer.conninfo, autocommit=True) as conn:
                self._reconcile_replica_configuration(conn)
        log_position = row[4]
        recorded = self.log.entry(log_position) if log_position is not None else None
        entry = recorded.body if recorded is not None else None
        if log_position is not None and (entry is None or entry["request_binding"] != binding):
            raise UpmsError("recovery_log_unavailable")
        if entry is not None and log_position not in self.log.resolved():
            self.log.flush_pending(through=log_position)      # its decision does not wait for its result (F-B29-05)
            self._resolve(entry, request_id=None, receipt=False)
        decision = self.log.resolved().get(log_position)
        if decision is not None:
            self.log.flush_pending(through=decision.position)
        if entry is not None:
            self._after_commit(entry, CommitResult(row[3], row[1], {}, True, row[2]), request_id)
        if operation == "deletion_barrier" and row[1] == "committed":
            from .deletion import deferred_result

            with connect(self.committer.conninfo, autocommit=True) as conn:
                handler.authorize(conn, binding["principal"], state)
                caller = authz.Caller(binding["principal"], state.get("actor_session"))
                deferred = deferred_result(self, conn, row[2], caller=caller)
            if deferred is not None:
                return CommitResult(None, row[1], deferred[0], True, row[2])
        return self.committer.commit_bound(
            binding=binding, operation=operation, result_scope="",
            authorize=lambda t: handler.authorize(t.conn, binding["principal"], state),
            apply=_never)

    def _pending_reference(self, principal: str, ref: bytes) -> bool:
        """Whether an unresolved operation entry holds this request reference (F-I4-01). While that is open, the
        call is refused: nothing starts under the reference (§6.2)."""
        return self.log.pending_position(principal, ref.hex()) is not None

    def _pending_for(self, binding: dict) -> dict | None:
        """The unresolved entry of this request, matched by principal and reference (F-I2-03)."""
        position = self.log.pending_position(binding["principal"], binding["request_ref"])
        if position is None:
            return None
        entry = self.log.entry(position)
        if entry.body["request_binding"]["request_digest"] != binding["request_digest"]:
            raise UpmsError("idempotency_conflict")
        return entry.body

    def _resolve(self, entry: dict, *, request_id: str | None, local_switch=False, receipt=True) -> CommitResult:
        # Its own attempt: all that it uses comes from the log and the store, and nothing from the request (D4 §15).
        # So the reply that is made of its result holds nothing older either.
        cache = self.committer.key_cache
        with cache.attempt() as reply, self._working_on(entry["request_binding"]), \
                cache.attempt(crypto.Attempt(cache.clock)) as own:
            result = self._resolve_entry(entry, request_id, local_switch, receipt)
        if receipt:
            reply.started = own.started
        return result

    def _resolve_entry(self, entry, request_id, local_switch, receipt):
        """Steps 3 and 4 for one entry, from the entry alone. Without ``receipt`` a result that is stored already
        may stay closed."""
        if entry["position"] in self.unresolved:
            # No rule decides an entry restore left unresolved, at start-up or on a retry (F-R6A-01).
            raise UpmsError("restore_unresolved", scope=entry_scope(entry))
        entry = secondary_custody.without_history(entry)
        handler = self.handlers[entry["kind"]]
        binding = entry["request_binding"]
        with connect(self.committer.conninfo, autocommit=True) as conn:
            row = conn.execute("SELECT outcome, result_ref, commit_position FROM canonical.idempotency"
                               " WHERE tenant_id = %s AND log_position = %s",
                               (self.committer.tenant_id, entry["position"])).fetchone()
            if row is not None:
                if self.replica is not None and entry["kind"] == "backup_config" and row[0] == "committed":
                    self._reconcile_replica_configuration(conn)
                # A committed row holds all that its decision states: no key delays that (F-B29-05).
                stored = {} if row[0] == "committed" else self.committer.open_outcome(conn, row[1], row[0])
        if row is not None:                     # step 3 already ran: decide from its row
            if self.replica is not None and not local_switch:
                with self.committer._commit_lock:
                    self.replica.confirm(self.committer._connection(), self.committer.tenant_id, through=row[2])
            recorded = CommitResult(row[2], row[0], stored, True, row[1])
            self._to_publish(entry, recorded)
            if not local_switch and entry["position"] not in self.log.resolved():
                self._decide(entry, recorded, request_id)
            self._after_commit(entry, recorded, request_id)
            if request_id is None:
                # Internal resolution decides from the recorded outcome; it does not execute the
                # completed operation again, so it needs no current authorization (F-I10-01).
                if receipt and row[0] == "committed":
                    with connect(self.committer.conninfo, autocommit=True) as conn:
                        recorded = replace(recorded, result=self.committer.open_outcome(conn, row[1], row[0]))
                return recorded
            return self.committer.commit_bound(                  # a caller's retry: authorized
                binding=binding, operation=entry["kind"], result_scope="",
                authorize=lambda txn: handler.authorize(txn.conn, binding["principal"],
                                                        entry["replayable_state"]),
                apply=_never)
        with ExitStack() as guarded:
            def apply(txn):
                if entry["kind"] == "attestation" and entry["replayable_state"]["kind"] == "attest_no_outside_copies":
                    guarded.enter_context(handler.check_outside(txn.conn, entry["replayable_state"], "canonical_commit"))
                result = handler.apply_live(txn, entry)
                if local_switch and entry["replayable_state"]["replica_enabled"]:
                    observed = secondary_custody.changed_binding(
                        txn.conn, txn.tenant_id, self.replica, cut=txn.position - 1)
                    if observed is not None:
                        secondary_custody.record(txn, observed)
                return result

            result = self.committer.commit_bound(
                binding=binding, operation=entry["kind"], result_scope=entry["result_scope"],
                authorize=lambda txn: self._authorize_entry(txn, handler, entry), apply=apply,
                log_position=entry["position"], result_id=entry["result_id"], local_only=local_switch)
        self._to_publish(entry, result)
        if not local_switch:
            if self.replica is not None and self.replica.active:
                self.replica.hook("replica.before_decision")
            self._decide(entry, result, request_id)
        self._after_commit(entry, result, request_id)
        return result

    def _to_publish(self, entry: dict, result: CommitResult) -> None:
        """The new text of a committed change is owed from its commit on, whoever finds its decision (F-B40-07)."""
        if result.outcome == "committed" and entry["kind"] in ("correction", "redaction"):
            self.handlers[entry["kind"]].publish_completed(entry)
            self.publication_ready.set()

    def _after_commit(self, entry: dict, result: CommitResult, request_id: str | None) -> None:
        """What a committed entry implies once its decision is durable (SC-D445-01)."""
        handler = self.handlers.get(entry["kind"])
        if result.outcome == "committed" and hasattr(handler, "after_commit"):
            handler.after_commit(self, entry, result)

    def _reissued(self, principal: str, request_id: str, operation: str) -> str | None:
        """The scope of the old entry, if a resolution of the owner allocated this request for this principal and
        kind, and the old entry's disposition names it: that follows the resolution's commit (§14.4 step 3; F-B24-12)."""
        for decision in self.log.resolved().values():
            if decision.body["kind"] != "disposition" or decision.body["choice"] != "reissue":
                continue
            resolution = self.log.entry(decision.body["resolution"])
            if resolution is None:
                raise rl.LogError("disposition lacks its resolution", reason="invalid_chain")
            s, confirmed = resolution.body["replayable_state"], operation in CONFIRMED
            asker = (resolution.body["request_binding"] if confirmed else s["old_binding"])["principal"]
            if (s["reissue_request"], asker) == (request_id, principal) and (
                    s["old_kind"] in CONFIRMED if confirmed else s["old_kind"] == operation):
                return s["old_scope"]
        return None

    def reissued_preview(self, conn: psycopg.Connection, preview_ref: str | None, caller: authz.Caller,
                         request_id: str | None = None) -> str | None:
        """The same for the preview that such a request of ``caller`` shows and confirms. Only the resolution writes
        the request into a preview's selection. A later cancellation's preview is not the request's own."""
        row = conn.execute("SELECT deletion_binding FROM canonical.result_record WHERE tenant_id = %s AND result_id = %s"
                           " AND operation <> 'deletion_cancel'", (self.committer.tenant_id, preview_ref)).fetchone()
        bound = row and row[0] or {"selection": {}}
        request = bound["selection"].get("reissue_request")
        if (request is None or request_id not in (None, request)
                or (bound["principal"], bound["actor_session"]) != (caller.principal, caller.session_id)):
            return None
        return self._reissued(caller.principal, request, "deletion_barrier")

    def _authorize_entry(self, txn: Txn, handler: Handler, entry: dict) -> None:
        """Step 3's authorization, from the entry alone: the tenant binding, then the handler's. The
        committer has checked the registry in this transaction (``Committer._commit``)."""
        principal = entry["request_binding"]["principal"]
        self.committer.require_local(txn.conn, principal=principal,
                                     scope=entry["replayable_state"].get("scope_id"))
        handler.authorize(txn.conn, principal, entry["replayable_state"])

    @barrier_times.waiting()
    def _resolve_before(self, position: int, *, barrier=None) -> list[tuple[int, str]]:
        """Settle prerequisites first. The live exception starts with a durable prefix."""
        out = []
        blocked = []
        for pending in self.log.unresolved_positions():
            if pending >= position:
                break
            b = self.log.entry(pending).body
            if b["position"] in self.unresolved:        # decided by no rule (§14.2 (d))
                out.append((b["position"], "restore_unresolved"))
                continue
            scope = b["replayable_state"].get("scope_id")
            if scope in self.contained:
                out.append((b["position"], "contained"))
                continue
            if self.replica is not None and b["kind"] == "backup_config":
                cache = self.committer.key_cache
                with connect(self.committer.conninfo, autocommit=True) as conn, cache.attempt(crypto.Attempt(cache.clock)):
                    switched = self._switch_replica(b, conn)
                if switched is not None:
                    self.log.flush_pending()
                    out.append((b["position"], switched.outcome))
                    continue
            prerequisite = barrier is None or (not _withdrawal(b) and self._changes(b, barrier))
            outage = self._prerequisite_outage(blocked, b)
            if outage is not None:
                with connect(self.committer.conninfo, autocommit=True) as conn:
                    recorded = self.committer.stored(conn, b["request_binding"])
                if (recorded is None or recorded[1] != "committed" or recorded[4] != b["position"]
                        or bytes(recorded[0]).hex() != b["request_binding"]["request_digest"]):
                    if prerequisite:
                        raise outage
                    blocked.append((b, outage))
                    continue
            try:
                r = self._resolve(b, request_id=None, receipt=False)
            except UpmsError as error:
                if (prerequisite or not (_key_block(error)
                        or b["kind"] == "archive_copy" and error.code == "payload_unavailable"
                        and error.fields.get("reason") == "key")):
                    raise
                blocked.append((b, error))
                continue
            out.append((b["position"], r.outcome))
        if barrier is not None and (outage := self._prerequisite_outage(blocked, barrier)) is not None:
            raise outage
        return out

    def _prerequisite_outage(self, blocked, later):
        withdrawals = []
        for earlier, error in blocked:
            if later["kind"] == "deletion_barrier" and _withdrawal(earlier):
                withdrawals.append((earlier, error))
            elif self._changes(earlier, later):
                return error
        if withdrawals:
            from . import deletion, reads

            with reads.read_snapshot(self.committer.conninfo) as conn:
                if deletion.withdrawals_can_change_confirmation(conn, self.committer,
                                                                [entry for entry, _ in withdrawals],
                                                                later["replayable_state"]):
                    return withdrawals[0][1]
        return None

    def _changes(self, earlier, later):
        if later["kind"] == "deletion_barrier" and earlier["kind"] == "backup_config":
            from .backup import current_config

            with connect(self.committer.conninfo, autocommit=True) as conn:
                current = current_config(conn, self.committer.tenant_id)
            active = current["replica_enabled"] if current is not None else False
            return earlier["replayable_state"]["replica_enabled"] != active
        if later["kind"] == "deletion_barrier" and earlier["kind"] == "permission_revision":
            state = earlier["replayable_state"]
            with connect(self.committer.conninfo, autocommit=True) as conn:
                row = conn.execute("SELECT entries FROM canonical.permission_revision"
                                   " WHERE tenant_id = %s AND scope_id = %s ORDER BY revision_no DESC LIMIT 1",
                                   (self.committer.tenant_id, state["scope_id"])).fetchone()
            return row is None or sorted(row[0], key=lambda e: e["who"]) != state["entries"]
        return _changes_later_operation(earlier, later)

    def _decide(self, entry: dict, result: CommitResult, request_id: str | None, *, local_switch=False) -> None:
        self.hook("commit.before_decision")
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
        self.log.append(body, flush=not local_switch)      # nothing is acknowledged until it is in both copies

    # ---------------------------------------------------------------- start-up step (d)

    def resolve_unresolved(self) -> list[tuple[int, str]]:
        """Decide every operation entry that has no decision, in position order (§14.2 (d)),
        from the log and the canonical store alone."""
        with self._operation_lock():
            self.log.flush_pending()
            out = self._resolve_before(self.log.head + 1)
            self.complete_implied()
        self.publish_waiting()
        return out

    def complete_implied(self) -> None:
        """Every committed entry's implications, appended where a crash left them out: a
        ``restore_resolution`` whose disposition is missing gets it (SC-D445-01, F-R6A-02)."""
        decided = self.log.resolved()
        entries = self.log.entries()
        for e in entries:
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
# Outages that pass: they decide nothing about a request in the log (§§14.2, 15).
UNAVAILABLE = frozenset({"payload_unavailable", "replica_unavailable"})
# Kinds that the owner confirms after a preview (§12.6). The class of a reissued deletion is judged afresh.
CONFIRMED = frozenset({"deletion_barrier", "deletion_schedule"})


def _withdrawal(entry):
    return (entry["kind"] == "restriction_tag" or entry["kind"] == "correction"
            and entry["replayable_state"].get("mode") == "retraction")


def _changes_later_operation(earlier, later):
    kind, later_kind = earlier["kind"], later["kind"]
    prior, following = earlier["replayable_state"], later["replayable_state"]
    if kind == "session_grant":
        return prior["session_id"] in (following.get("actor_session"), following.get("session_id"))
    if kind == "deletion_cancel":
        return prior["deletion_id"] == following.get("deletion_id")
    if kind == "deletion_schedule":
        return (prior.get("preview_id") == following.get("preview_id") and "preview_id" in prior
                or prior["deletion_id"] == following.get("deletion_id"))
    if later_kind == "deletion_barrier":
        if kind == "deletion_barrier" and not earlier["allocated_ids"] and "preview_id" in prior:
            return prior["deletion_id"] == following.get("deletion_id")
        if kind == "attestation" and prior.get("kind") == "attest_no_outside_copies":
            return prior["deletion_id"] == following.get("deletion_id")
    if kind == "archive_copy":
        # Copy inventory can still delay purge and key retirement. It is independent
        # of imposing the restriction, but may affect another archive or restore step.
        return later_kind not in ("deletion_barrier", "session_grant", "deletion_cancel", "deletion_schedule")
    return True


def _key_block(error):
    return (isinstance(error, crypto.ScopeKeyAbsent)
            or error.code == "payload_unavailable" and error.fields.get("reason") == "kms")


def entry_scope(body: dict) -> str:
    """The scope an operation entry's containment applies to: its target scope, else the scope
    protecting its result (configuration and inventory entries name none)."""
    s = body["replayable_state"]
    return s.get("scope_id") or s.get("review_scope") or body["result_scope"]


@contextmanager
def in_force(**fields):
    """An outage while a committed change is finished takes nothing back: the error says what stands (F-B29-05)."""
    try:
        yield
    except UpmsError as e:
        if e.code not in UNAVAILABLE:
            raise
        raise UpmsError(e.code, **{**e.fields, **fields}) from None


def _never(txn: Txn) -> dict:
    raise AssertionError("a stored request is never applied again")


# -------------------------------------------------------------------- one kind: permission_revision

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
        if not authz.valid_permission_entries(entries):
            raise UpmsError("plan_invalid", reason="permission_entries")
        return {"scope_id": scope, "expected_revision": expected,
                "entries": sorted(entries, key=lambda e: e["who"])}

    def authorize(self, conn: psycopg.Connection, principal: str, state: dict) -> None:
        """The scope's owner, holding the current ``manage`` right on it (§7.3; F-I3-06)."""
        row = conn.execute("SELECT owner FROM canonical.scope WHERE scope_id = %s",
                           (state["scope_id"],)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        if row[0] != principal:
            raise UpmsError("forbidden")
        authz.require_scope(conn, authz.Caller(principal), state["scope_id"], "m")

    def surrendered(self, conn: psycopg.Connection, tenant: str, entry: dict) -> bool:
        """Whether this revision still stands and leaves its author, who still owns the scope, without ``manage``."""
        principal, s = entry["request_binding"]["principal"], entry["replayable_state"]
        now = conn.execute("SELECT s.owner, p.revision_no, p.entries FROM canonical.scope s"
                           " JOIN canonical.permission_revision p USING (scope_id)"
                           " WHERE s.tenant_id = %s AND s.scope_id = %s ORDER BY p.revision_no DESC LIMIT 1",
                           (tenant, s["scope_id"])).fetchone()
        rights = authz.scope_rights(conn, principal, s["scope_id"])
        return now == (principal, s["revision_no"], s["entries"]) and rights is not None and "m" not in rights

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
        self._append(txn, state)
        txn.outbox("session_grant_revised", [session, scope])
        # Every revision, for one that withdraws nothing new restates rights whose withdrawal may still wait (F-B14-01).
        return {"session_id": session, "revision_no": state["revision_no"],
                "barrier_cutoff": release.fence(txn, [scope], principal).cutoff}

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
