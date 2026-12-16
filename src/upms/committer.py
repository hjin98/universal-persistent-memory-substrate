"""The single fenced committer (D4 0.38 §6.1–§6.3).

``Committer.acquire`` first checks that the database is at this code's schema
version (§5.4), then takes the tenant's committer lease: a session-level
advisory lock on the tenant, then ``generation = generation + 1`` on the
``committer`` row. A second process may take over only once the holder's
lease has expired; it then terminates the stale holder's lock session. Every
canonical transaction begins by re-reading the generation under
``SELECT … FOR UPDATE``; a process whose generation is stale fails with
``fenced`` and commits nothing (T10 e). That row lock also serializes commits
per tenant.

One canonical transaction does, in order (§6.1):

1. fence check and position allocation;
2. **authorize** (the operation's mandatory ``authorize`` phase, §7), so a
   retry is re-authorized before any stored result is returned;
3. the idempotency check (§6.2): the same request and arguments return the
   first result; other arguments return ``idempotency_conflict``;
4. the operation's own checks and appends (``apply``: expected revisions,
   barriers, records);
5. epoch advances and outbox rows;
6. the result record and idempotency row; commit.

The first result of every mutating call is stored as a sealed result record
(§6.2) when it is a success or a **terminal refusal** (``TERMINAL``). Other
outcomes (pending completion, delivery failure, authentication, fencing,
admission) are not the call's result and are never stored (reading I-3).

A request is identified only by keyed digests (reading I-13; core §5.6): the
**request reference**, an HMAC of (tenant, principal, ``request_id``), and the
**request digest**, an HMAC of (request reference, argument digest), both under
the request key, which ``derive_request_key`` derives from the recovery-log
key. A log entry's request binding carries the same two values, so start-up
can decide or apply an entry from the log alone (``commit_bound``).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import socket
import threading
import zlib
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Callable

import psycopg
from psycopg.types.json import Jsonb

from . import canonical, crypto
from .db import migrate
from .errors import UpmsError
from .ids import is_id, new_id

# Refusals that are the operation's terminal result and are stored as a void
# outcome (§6.2; §14.2 step 4). Anything else an operation raises is passed
# to the caller without being stored, so a retry can still complete.
TERMINAL = frozenset({
    "revision_conflict", "forbidden", "not_found_or_unauthorized", "preview_changed",
    "schema_unsupported", "capture_rejected", "never_store_match", "quota_exceeded",
    "declarations_required", "declaration_referent_unreadable", "validated_not_accepted",
    "plan_invalid", "deletion_too_late", "decision_kind_unsupported", "basis_invalid",
    "exposure_required", "processor_ineligible", "unsupported_in_slice",
})

LEASE_SECONDS = 30


class CommitterBusy(RuntimeError):
    """Another live process holds the tenant's committer lease."""


def _lock_key(tenant_id: str) -> int:
    # Advisory-lock key: a stable 63-bit value per tenant (class 0x5550 = "UP").
    return (0x5550 << 32) | zlib.crc32(tenant_id.encode("utf-8"))


def derive_request_key(log_key: bytes) -> bytes:
    """The request key, derived from the recovery-log key (HKDF-SHA-256, RFC 5869, one block)."""
    prk = hmac.new(b"upms/v1", log_key, hashlib.sha256).digest()
    return hmac.new(prk, b"upms/request-key/v1\x01", hashlib.sha256).digest()


def request_ref(request_key: bytes, tenant_id: str, principal: str, request_id: str) -> bytes:
    """Keyed identity of a request: the idempotency row's key and the log binding's reference."""
    msg = canonical.dumps([tenant_id, principal, request_id])
    return hmac.new(request_key, b"upms/request-ref/v1|" + msg, hashlib.sha256).digest()


def request_digest(request_key: bytes, ref: bytes, argument_digest: bytes) -> bytes:
    """Keyed digest of a request's logical arguments (reading I-13)."""
    return hmac.new(request_key, b"upms/request-digest/v1|" + ref + argument_digest,
                    hashlib.sha256).digest()


@dataclass
class CommitResult:
    position: int | None
    outcome: str                  # "committed" or "void"
    result: dict
    replayed: bool = False        # True when an earlier stored result is returned
    result_id: str | None = None


@dataclass
class Txn:
    """What an operation's ``authorize`` and ``apply`` see inside one canonical transaction."""

    conn: psycopg.Connection
    tenant_id: str
    position: int
    committed_at: object
    _committer: "Committer"
    _epochs: dict[str, tuple[bool, bool]] = field(default_factory=dict)
    _outbox: list[tuple[str, list]] = field(default_factory=list)
    # unit -> (key, time of the unwrap or generation that produced this copy)
    _unit_keys: dict[str, tuple[bytes, float]] = field(default_factory=dict)
    before_commit: Callable[[], None] | None = None

    def insert(self, table: str, row: dict) -> None:
        """Insert one canonical row, adding tenant_id, commit_position and committed_at (§5.1)."""
        if not table.replace("_", "").isalnum():
            raise ValueError(f"bad table name {table!r}")
        row = {**row, "tenant_id": self.tenant_id, "commit_position": self.position,
               "committed_at": self.committed_at}
        vals = [Jsonb(v) if isinstance(v, (dict, list)) and (table, c) not in _TEXT_ARRAYS else v
                for c, v in row.items()]
        self.conn.execute(
            f"INSERT INTO canonical.{table} ({', '.join(row)}) VALUES ({', '.join(['%s'] * len(row))})",
            vals)

    def unit_key(self, unit_id: str, scope_id: str) -> bytes:
        """The data key of ``unit_id``, created and inventoried in this transaction if new (§15).

        A copy held by the transaction is used only until 60 s after the unwrap
        (or generation) that produced it; after that it is fetched again through
        the bounded cache and the KMS (F-I1-02).
        """
        cache = self._committer.key_cache
        held = self._unit_keys.get(unit_id)
        if held is not None and cache.clock() < cache.expires_at(held[1]):
            return held[0]
        row = self.conn.execute(
            "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
            " WHERE tenant_id = %s AND key_kind = 'unit_data' AND subject_ref = %s AND state = 'live'",
            (self.tenant_id, unit_id)).fetchone()
        if row:
            key, at = self._committer.unwrap_with_time(row[0], row[1], unit_id, bytes(row[2]), row[3])
        else:
            scope_key_ref = self._committer.scope_key_ref(self.conn, scope_id)
            key, at = os.urandom(crypto.KEY_BYTES), cache.clock()
            key_id = new_id()
            wrapped = self._committer.kms.wrap(
                scope_key_ref, key, crypto.wrap_context(self.tenant_id, key_id, 1, unit_id))
            self.insert("key_inventory", {
                "key_id": key_id, "key_version": 1, "key_kind": "unit_data",
                "subject_ref": unit_id, "wrapped_key": wrapped, "scope_key_ref": scope_key_ref,
                "copies": [{"wrapper": "kms", "identity": scope_key_ref}], "state": "live"})
        self._unit_keys[unit_id] = (key, at)
        return key

    def seal(self, unit_id: str, scope_id: str, purpose: str, value: object) -> bytes:
        """Seal protected fields of ``unit_id`` (canonical JSON) under its data key."""
        return crypto.seal(self.unit_key(unit_id, scope_id), self.tenant_id, unit_id, purpose,
                           canonical.dumps(value))

    def advance_epoch(self, scope_id: str, *, evidence: bool = True, barrier: bool = False) -> None:
        """Advance the scope's epochs in this transaction (core §9.3, §9.4)."""
        e, b = self._epochs.get(scope_id, (False, False))
        self._epochs[scope_id] = (e or evidence, b or barrier)

    def outbox(self, event_kind: str, refs: list) -> None:
        """Queue an outbox row for derived work, written in this transaction (§6.3)."""
        self._outbox.append((event_kind, refs))


_TEXT_ARRAYS = {("record", "source_classes"), ("record", "restriction_tags")}


class Committer:
    """The tenant's single committer, held by one ``upmsd`` process."""

    def __init__(self, conninfo: str, tenant_id: str, kms: crypto.Kms, request_key: bytes,
                 key_cache: crypto.KeyCache | None = None,
                 lease_seconds: int = LEASE_SECONDS, restoring: bool = False, *, data_dir: str | None = None) -> None:
        if len(request_key) < 32:
            raise ValueError("the request key is at least 256 bits")
        self.conninfo = conninfo
        self.tenant_id = tenant_id
        self.kms = kms
        self.request_key = request_key
        self.key_cache = key_cache or crypto.KeyCache()
        self.segment_cache = None
        self._segment_fences = {}
        self.lease_seconds = lease_seconds
        # Only restore itself may commit to an instance whose restore has not completed (I-40).
        self.restoring = restoring
        self.data_dir = data_dir
        self.disk = None   # bound by upmsd; offline/recovery committers do not admit ingestion
        self.holder = f"{socket.gethostname()}:{os.getpid()}:{new_id()}"
        self.generation: int | None = None
        self._lock_conn: psycopg.Connection | None = None
        # Set by a serving instance (daemon.Instance.require_serving): every canonical transaction
        # first proves the migration lock is still held (F-S16CM3-01).
        self.serving_check: Callable[[], None] | None = None
        self._conn: psycopg.Connection | None = None
        self._commit_lock = threading.RLock()
        self.replica = None
        # Set by the log-first operations: does a pending recovery-log entry hold this
        # (principal, request reference)? A non-logged call may not claim it (F-I4-01).
        self.pending_request: Callable[[str, bytes], bool] | None = None
        # Scopes contained by restore (D4 0.38 §14.4; D-150): scope -> the position of
        # the entry that contains it. Every capture, processing and release path checks it.
        self.contained: dict[str, int] = {}

    # ------------------------------------------------------------ lease

    def require_schema(self, conn: psycopg.Connection) -> None:
        migrate.require_current(conn)

    def acquire(self) -> int:
        lock_conn = psycopg.connect(self.conninfo, autocommit=True)
        try:
            self.require_schema(lock_conn)              # §5.4: never serve an unknown schema
            # A restore that has not completed keeps the instance closed (§14.4 step 2; I-40).
            st = lock_conn.execute(
                "SELECT restore_id, state, unproven_interval FROM upms_meta.restore_state"
                " WHERE tenant_id = %s AND state <> 'open' ORDER BY started_at DESC LIMIT 1",
                (self.tenant_id,)).fetchone()
            if st is not None and not self.restoring:
                if st[1] == "closed_unproven":
                    raise UpmsError("restore_unproven", restore_id=st[0],
                                    interval=[st[2].lower.isoformat(), st[2].upper.isoformat()])
                raise UpmsError("restore_incomplete", restore_id=st[0])
        except BaseException:
            lock_conn.close()
            raise
        key = _lock_key(self.tenant_id)
        got = lock_conn.execute("SELECT pg_try_advisory_lock(%s)", (key,)).fetchone()[0]
        if not got:
            expired = lock_conn.execute(
                "SELECT lease_expiry < clock_timestamp() FROM upms_meta.committer WHERE tenant_id = %s",
                (self.tenant_id,)).fetchone()
            if not expired or not expired[0]:
                lock_conn.close()
                raise CommitterBusy(self.tenant_id)
            # The holder's lease has expired: end its lock session, then take the lock.
            lock_conn.execute(
                "SELECT pg_terminate_backend(pid, 5000) FROM pg_locks"
                " WHERE locktype = 'advisory' AND granted"
                "   AND ((classid::bigint << 32) | objid::bigint) = %s AND pid <> pg_backend_pid()",
                (key,))
            got = lock_conn.execute("SELECT pg_try_advisory_lock(%s)", (key,)).fetchone()[0]
            if not got:
                lock_conn.close()
                raise CommitterBusy(self.tenant_id)
        with self._transaction(lock_conn, local_only=True):
            lock_conn.execute(
                "INSERT INTO upms_meta.tenant (tenant_id) VALUES (%s) ON CONFLICT DO NOTHING",
                (self.tenant_id,))
            gen = lock_conn.execute(
                "INSERT INTO upms_meta.committer (tenant_id, generation, holder, lease_expiry)"
                " VALUES (%s, 1, %s, clock_timestamp() + make_interval(secs => %s))"
                " ON CONFLICT (tenant_id) DO UPDATE SET generation = committer.generation + 1,"
                "   holder = EXCLUDED.holder, lease_expiry = EXCLUDED.lease_expiry"
                " RETURNING generation",
                (self.tenant_id, self.holder, self.lease_seconds)).fetchone()[0]
        self._lock_conn = lock_conn
        self.generation = gen
        self._conn = psycopg.connect(self.conninfo, autocommit=True)
        return gen

    def close(self) -> None:
        for c in (self._conn, self._lock_conn):
            if c is not None:
                c.close()
        self._conn = self._lock_conn = None

    def _connection(self) -> psycopg.Connection:
        if self._conn is None or self._conn.closed:
            self._conn = psycopg.connect(self.conninfo, autocommit=True)
        return self._conn

    @contextmanager
    def _transaction(self, conn, *, local_only=False):
        transaction = (conn.transaction() if self.replica is None else
                       self.replica.transaction(conn, self.tenant_id, local_only=local_only))
        try:
            with transaction:
                yield
        except BaseException:
            fences = self._segment_fences.get(conn)
            if fences:
                # A failed acknowledgement can follow a committed barrier. Bind the
                # cache floor to the observed canonical epoch before allowing reuse.
                try:
                    with psycopg.connect(self.conninfo, autocommit=True, connect_timeout=2) as check:
                        current = dict(check.execute(
                            "SELECT scope_id,barrier_epoch FROM canonical.epoch"
                            " WHERE tenant_id=%s AND scope_id=ANY(%s)", (self.tenant_id, list(fences))))
                    for scope, epoch in current.items():
                        self.segment_cache.reconcile(scope, fences[scope], epoch)
                except psycopg.Error:
                    pass  # Keep the restrictive floor while no committed state can be observed.
            raise
        finally:
            self._segment_fences.pop(conn, None)

    def fence_segment_cache(self, conn, scope, epoch, segments):
        if self.segment_cache is not None:
            self._segment_fences.setdefault(conn, {})[scope] = epoch
            self.segment_cache.barrier(scope, epoch, segments)

    # ------------------------------------------------------------ keys

    def scope_key_ref(self, conn: psycopg.Connection, scope_id: str) -> str:
        row = conn.execute("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s",
                           (scope_id,)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return row[0]

    def unwrap_with_time(self, key_id: str, version: int, subject_ref: str, wrapped: bytes,
                         scope_key_ref: str, *, cache: bool = True, fresh=False) -> tuple[bytes, float]:
        def do() -> bytes:
            try:
                return self.kms.unwrap(scope_key_ref, wrapped,
                                       crypto.wrap_context(self.tenant_id, key_id, version, subject_ref))
            except crypto.KmsUnavailable:
                raise UpmsError("payload_unavailable", reason="kms") from None
        if not cache:
            key = do()
            return key, self.key_cache.clock()
        try:
            return self.key_cache.get_with_time(key_id, version, subject_ref, do, fresh=fresh)
        except crypto.KmsUnavailable:
            raise UpmsError("payload_unavailable", reason="kms") from None

    def unwrap(self, key_id: str, version: int, subject_ref: str, wrapped: bytes,
               scope_key_ref: str) -> bytes:
        return self.unwrap_with_time(key_id, version, subject_ref, wrapped, scope_key_ref)[0]

    def open_result(self, conn: psycopg.Connection, result_id: str, *, cache_keys: bool = True) -> dict:
        """The stored result of ``result_id``.

        If its content was deleted under the ordinary lifecycle, the surviving
        receipt (outcome and error code) is returned with ``result_content_deleted``
        (core §12.4); a missing record is reported as ``result_missing``.
        A custody verification can require unwrapping the stored key directly.
        """
        row = conn.execute(
            "SELECT r.sealed, r.outcome, r.error_code, k.key_id, k.key_version, k.wrapped_key,"
            "       k.scope_key_ref, r.missing_since_restore, r.receipt, r.deletion_receipt"
            " FROM canonical.result_record r LEFT JOIN canonical.key_inventory k"
            "   ON k.subject_ref = r.result_id AND k.key_kind = 'unit_data' AND k.state = 'live'"
            " WHERE r.result_id = %s", (result_id,)).fetchone()
        if row is None:
            return {"result_missing": result_id}
        if row[7] is not None:
            # The result record did not survive a restore: its receipt (outcome, error code, the
            # identities it names) and the restore it is missing since, never a recomputed result.
            return {**row[8], "result_missing_since_restore": row[7]}
        sealed, outcome, error_code = row[0], row[1], row[2]
        if sealed is None and row[9] is not None:
            return row[9]
        if sealed is None or row[3] is None:
            receipt = {"outcome": outcome, "result_content_deleted": result_id}
            if error_code is not None:
                receipt["error"] = error_code
            return receipt
        if cache_keys:
            key = self.unwrap(row[3], row[4], result_id, bytes(row[5]), row[6])
        else:
            key, _ = self.unwrap_with_time(row[3], row[4], result_id, bytes(row[5]), row[6], cache=False)
        return json.loads(crypto.open_sealed(key, self.tenant_id, result_id, "result", bytes(sealed)))

    # ------------------------------------------------------------ commit

    def _begin(self, conn: psycopg.Connection) -> tuple[int, object]:
        """Fence check, lease renewal and position allocation; must run first in the transaction."""
        if self.serving_check is not None:
            self.serving_check()
        row = conn.execute(
            "SELECT generation FROM upms_meta.committer WHERE tenant_id = %s FOR UPDATE",
            (self.tenant_id,)).fetchone()
        if row is None or row[0] != self.generation:
            raise UpmsError("fenced")
        conn.execute(
            "UPDATE upms_meta.committer SET lease_expiry = clock_timestamp() + make_interval(secs => %s)"
            " WHERE tenant_id = %s", (self.lease_seconds, self.tenant_id))
        return conn.execute(
            "UPDATE upms_meta.tenant SET last_position = last_position + 1, last_committed_at = clock_timestamp()"
            " WHERE tenant_id = %s RETURNING last_position, last_committed_at", (self.tenant_id,)).fetchone()

    def _store_result(self, txn: Txn, *, principal: str, ref: bytes, operation: str,
                      digest: bytes, outcome: str, result: dict, result_scope: str,
                      result_id: str, log_position: int | None) -> None:
        error_code = result.get("error") if outcome == "void" else None
        deletion_receipt = None
        try:
            sealed = txn.seal(result_id, result_scope, "result", result)
        except crypto.KmsUnavailable:
            # The KMS cannot veto a barrier. Retain its payload-free receipt
            # while the protected result is pending; the caller's retry
            # seals that result before the daemon acknowledges it.
            if (operation != "deletion_barrier" or outcome != "committed"
                    or set(result) != {"deletion_id", "status"}):
                raise
            sealed = None
            deletion_receipt = result
        preview = result.get("preview") or result.get("fresh_preview")
        offer = result.get("offer")
        related = {row[1] for row in preview["visible"]} if isinstance(preview, dict) else set()
        binding = None
        if isinstance(preview, dict) and "actor_session" in preview:
            binding = {k: preview[k] for k in ("scope", "selection", "digest", "bulk", "actor_session")}
            binding.update(principal=principal, requires_release=True)
        if isinstance(offer, dict):
            related.update(offer["similar_open_records"])
            if "key_id" in offer["key"]:
                related.add(offer["key"]["key_id"])
        txn.insert("result_record", {
            "result_id": result_id, "operation": operation, "outcome": outcome,
            "related_revisions": sorted(related),
            "error_code": error_code, "deletion_binding": binding,
            "deletion_receipt": deletion_receipt, "sealed": sealed})
        txn.insert("idempotency", {
            "principal": principal, "request_ref": ref, "operation": operation,
            "request_digest": digest, "outcome": outcome, "result_ref": result_id,
            "log_position": log_position})

    def _finish(self, txn: Txn) -> None:
        for scope_id, (evidence, barrier) in txn._epochs.items():
            n = txn.conn.execute(
                "UPDATE canonical.epoch SET evidence_epoch = evidence_epoch + %s,"
                " barrier_epoch = barrier_epoch + %s, commit_position = %s, committed_at = %s"
                " WHERE scope_id = %s AND tenant_id = %s",
                (int(evidence), int(barrier), txn.position, txn.committed_at,
                 scope_id, self.tenant_id)).rowcount
            if n != 1:
                raise UpmsError("not_found_or_unauthorized")
        for kind, refs in txn._outbox:
            txn.insert("outbox", {"event_kind": kind, "refs": refs})

    def internal(self, fn: Callable[[Txn], object]) -> object:
        """One fenced canonical transaction for an internal ``upmsd`` state change: no request
        identity, no result record (release rights, processing attempts)."""
        conn = self._connection()
        with self._commit_lock, self._transaction(conn):
            position, at = self._begin(conn)
            txn = Txn(conn, self.tenant_id, position, at, self)
            out = fn(txn)
            self._finish(txn)
            return out

    def result_scope_for(self, conn: psycopg.Connection, principal: str, target_scope: str | None) -> str:
        """A scope whose key can protect a request's result record: the target scope if it exists
        in this tenant, else the tenant's human user's personal scope (F-I3-09). Which one is
        used says nothing to the caller about whether the target exists."""
        if target_scope is not None:
            row = conn.execute("SELECT 1 FROM canonical.scope WHERE scope_id = %s AND tenant_id = %s",
                               (target_scope, self.tenant_id)).fetchone()
            if row is not None:
                return target_scope
        row = conn.execute(
            "SELECT s.scope_id FROM canonical.scope s JOIN canonical.principal p ON p.principal_id = s.owner"
            " WHERE s.tenant_id = %s AND s.scope_type = 'personal' AND p.principal_kind = 'human'"
            " ORDER BY (s.owner = %s) DESC LIMIT 1", (self.tenant_id, principal)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return row[0]

    def require_local(self, conn: psycopg.Connection, *, principal: str | None = None,
                      scope: str | None = None, session: str | None = None) -> None:
        """Every identity an operation names belongs to this committer's tenant (core §9.1;
        F-I8-01, F-I8-02); otherwise ``not_found_or_unauthorized``, before anything is written."""
        checks = (("principal", "principal_id", principal), ("scope", "scope_id", scope),
                  ("session", "session_id", session))
        for table, column, value in checks:
            if value is None:
                continue
            row = conn.execute(f"SELECT 1 FROM canonical.{table} WHERE {column} = %s AND tenant_id = %s",
                               (value, self.tenant_id)).fetchone()
            if row is None:
                raise UpmsError("not_found_or_unauthorized")

    def check_open(self, scope_id: str) -> None:
        """Refuse work on a scope contained at start-up (F-I6-04)."""
        if scope_id in self.contained:
            raise UpmsError("restore_unresolved", scope=scope_id)

    def content_key(self) -> bytes:
        """Key for keyed digests of content (ingestion equality), derived from the request key."""
        return hmac.new(self.request_key, b"upms/content-key/v1", hashlib.sha256).digest()

    def binding(self, principal: str, request_id: str, operation: str, logical_args: dict) -> dict:
        """The request's identity without content, as a log entry carries it (§14.1)."""
        if not isinstance(request_id, str) or not 1 <= len(request_id) <= 128:
            raise ValueError("request_id must be 1 to 128 characters")
        ref = request_ref(self.request_key, self.tenant_id, principal, request_id)
        digest = request_digest(self.request_key, ref, canonical.argument_digest(operation, logical_args))
        return {"principal": principal, "request_ref": ref.hex(), "request_digest": digest.hex()}

    def commit(self, *, principal: str, request_id: str, operation: str, logical_args: dict,
               result_scope: str, authorize: Callable[[Txn], None], apply: Callable[[Txn], dict],
               log_position: int | None = None, result_id: str | None = None) -> CommitResult:
        """Run one mutating operation as one canonical transaction (§6.1, §6.2).

        ``authorize`` checks the caller's rights and raises ``UpmsError`` to
        refuse; it runs on every call, a retry included, before any stored
        result is returned. ``apply`` performs the operation's checks and
        appends and returns its structured result. ``result_scope`` is the scope
        whose key wraps the result record's unit key. A log-first operation
        passes its entry's position and the result identity it pre-allocated
        (§14.1–§14.2); both terminal paths use that identity.
        """
        b = self.binding(principal, request_id, operation, logical_args)
        return self.commit_bound(binding=b, operation=operation, result_scope=result_scope,
                                 authorize=authorize, apply=apply, log_position=log_position,
                                 result_id=result_id)

    def commit_bound(self, *, binding: dict, operation: str, result_scope: str,
                     authorize: Callable[[Txn], None], apply: Callable[[Txn], dict],
                     log_position: int | None = None, result_id: str | None = None,
                     local_only: bool = False) -> CommitResult:
        """``commit`` for a request known only by its binding, as a log entry holds it."""
        if result_id is not None and not is_id(result_id):
            raise ValueError("result_id must be an identifier")
        ref, digest = bytes.fromhex(binding["request_ref"]), bytes.fromhex(binding["request_digest"])
        if len(ref) != 32 or len(digest) != 32:
            raise ValueError("malformed request binding")
        with self._commit_lock:
            return self._commit(binding["principal"], ref, operation, digest, result_scope,
                                authorize, apply, log_position, result_id or new_id(), local_only)

    def stored(self, conn: psycopg.Connection, binding: dict):
        """The idempotency row of a binding's request: (request_digest, outcome, result_ref,
        commit_position, log_position), or None."""
        return conn.execute(
            "SELECT request_digest, outcome, result_ref, commit_position, log_position"
            " FROM canonical.idempotency WHERE tenant_id = %s AND principal = %s AND request_ref = %s",
            (self.tenant_id, binding["principal"], bytes.fromhex(binding["request_ref"]))).fetchone()

    def _commit(self, principal, ref, operation, digest, result_scope, authorize, apply,
                log_position, result_id, local_only) -> CommitResult:
        conn = self._connection()
        refusal: UpmsError | None = None
        try:
            with self._transaction(conn, local_only=local_only):
                position, at = self._begin(conn)
                txn = Txn(conn, self.tenant_id, position, at, self)
                prior = conn.execute(
                    "SELECT request_digest, outcome, result_ref FROM canonical.idempotency"
                    " WHERE tenant_id = %s AND principal = %s AND request_ref = %s",
                    (self.tenant_id, principal, ref)).fetchone()
                if prior is None and log_position is None and self.pending_request is not None \
                        and self.pending_request(principal, ref):
                    # Reserved by a pending log entry: no result of this call, refusal included,
                    # may be stored under the reference (F-I4-01, F-I5-01). Checked under the
                    # commit lock, which the log-first admission also holds.
                    raise UpmsError("idempotency_conflict")
                try:
                    authorize(txn)
                except UpmsError as e:
                    if prior is not None or e.code not in TERMINAL:
                        raise            # a stored result is never overwritten by a later refusal
                    raise _Refused() from e
                if prior is not None:
                    if not hmac.compare_digest(bytes(prior[0]), digest):
                        raise UpmsError("idempotency_conflict")
                    # Nothing new is written; the position allocation rolls back.
                    stored = self.open_result(conn, prior[2])
                    raise _Replay(CommitResult(None, prior[1], stored, True, prior[2]))
                try:
                    result = apply(txn)
                except UpmsError as e:
                    if e.code not in TERMINAL:
                        raise
                    raise _Refused() from e    # rolls back everything apply wrote
                self._finish(txn)
                self._store_result(txn, principal=principal, ref=ref,
                                   operation=operation, digest=digest, outcome="committed",
                                   result=result, result_scope=result_scope,
                                   result_id=result_id, log_position=log_position)
                if txn.before_commit is not None:
                    txn.before_commit()
                return CommitResult(position, "committed", result, False, result_id)
        except _Replay as r:
            return r.result
        except _Refused as r:
            refusal = r.__cause__
        # A terminal refusal: record the void outcome in its own transaction (§6.2; §14.2 step 4).
        result = refusal.to_dict()
        with self._transaction(conn, local_only=local_only):
            position, at = self._begin(conn)
            txn = Txn(conn, self.tenant_id, position, at, self)
            self._store_result(txn, principal=principal, ref=ref, operation=operation,
                               digest=digest, outcome="void", result=result,
                               result_scope=result_scope, result_id=result_id,
                               log_position=log_position)
        return CommitResult(position, "void", result, False, result_id)


class _Replay(Exception):
    def __init__(self, result: CommitResult) -> None:
        self.result = result


class _Refused(Exception):
    pass
