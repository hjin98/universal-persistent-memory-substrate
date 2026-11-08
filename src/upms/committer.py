"""The single fenced committer (D4 0.36 §6.1–§6.3).

``Committer.acquire`` takes the tenant's committer lease: a session-level
advisory lock on the tenant, then ``generation = generation + 1`` on the
``committer`` row. A second process may take over only once the holder's
lease has expired; it then terminates the stale holder's lock session, so two
processes never both believe they hold the lease. Every canonical transaction
begins by re-reading the generation under ``SELECT … FOR UPDATE``; a process
whose generation is stale fails with ``fenced`` and commits nothing (T10 e).
That row lock also serializes commits per tenant.

One canonical transaction does, in order (§6.1): fence check and position
allocation; the idempotency check (§6.2); the operation's own checks and
appends (the ``apply`` callable: authorization, expected revisions, barriers,
records); epoch advances; outbox rows; the result record and idempotency
row; commit.

The first result of every mutating call is stored as a sealed result record
(§6.2), with the exceptions in ``NOT_RECORDED``, where storing a result is
impossible or contradicts another rule (see src/upms/README.md, reading I-3).

Log-first operations (§14.2) are not in this increment; ``commit`` takes the
``log_position`` that increment 2's log writer will supply.
"""
from __future__ import annotations

import json
import os
import socket
import threading
import zlib
from dataclasses import dataclass, field
from typing import Callable

import psycopg
from psycopg.types.json import Jsonb

from . import canonical, crypto
from .errors import UpmsError
from .ids import new_id

# Errors whose result is not stored as a void outcome, and why:
#   unauthenticated        no principal identity to key the row by
#   idempotency_conflict   refers to the row that is already stored
#   fenced                 a fenced process cannot commit anything
#   recovery_log_unavailable  "returns pending until resolved, and the stored result after" (§14.2)
#   replica_unavailable, release_unavailable  "retry with the same identity" (core §13)
#   disk_reserve           admission refuses canonical writes at the reserve (§16)
NOT_RECORDED = frozenset({
    "unauthenticated", "idempotency_conflict", "fenced", "recovery_log_unavailable",
    "replica_unavailable", "release_unavailable", "disk_reserve",
})

LEASE_SECONDS = 30


class CommitterBusy(RuntimeError):
    """Another live process holds the tenant's committer lease."""


def _lock_key(tenant_id: str) -> int:
    # Advisory-lock key: a stable 63-bit value per tenant (class 0x5550 = "UP").
    return (0x5550 << 32) | zlib.crc32(tenant_id.encode("utf-8"))


@dataclass
class CommitResult:
    position: int | None
    outcome: str                  # "committed" or "void"
    result: dict
    replayed: bool = False        # True when an earlier stored result is returned
    result_id: str | None = None


@dataclass
class Txn:
    """What an operation's ``apply`` sees inside one canonical transaction."""

    conn: psycopg.Connection
    tenant_id: str
    position: int
    committed_at: object
    _committer: "Committer"
    _epochs: dict[str, tuple[bool, bool]] = field(default_factory=dict)
    _outbox: list[tuple[str, list]] = field(default_factory=list)
    _unit_keys: dict[str, bytes] = field(default_factory=dict)

    def insert(self, table: str, row: dict) -> None:
        """Insert one canonical row, adding tenant_id, commit_position and committed_at (§5.1)."""
        if not table.replace("_", "").isalnum():
            raise ValueError(f"bad table name {table!r}")
        row = {**row, "tenant_id": self.tenant_id, "commit_position": self.position,
               "committed_at": self.committed_at}
        cols = list(row)
        vals = [Jsonb(v) if isinstance(v, (dict, list)) and not _is_text_array(table, c) else v
                for c, v in row.items()]
        self.conn.execute(
            f"INSERT INTO canonical.{table} ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))})",
            vals)

    def unit_key(self, unit_id: str, scope_id: str) -> bytes:
        """The data key of ``unit_id``, created and inventoried in this transaction if new (§15)."""
        key = self._unit_keys.get(unit_id)
        if key is not None:
            return key
        row = self.conn.execute(
            "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
            " WHERE tenant_id = %s AND key_kind = 'unit_data' AND subject_ref = %s AND state = 'live'",
            (self.tenant_id, unit_id)).fetchone()
        if row:
            key = self._committer.unwrap(row[0], row[1], unit_id, row[2], row[3])
        else:
            scope_key_ref = self._committer.scope_key_ref(self.conn, scope_id)
            key = os.urandom(crypto.KEY_BYTES)
            key_id = new_id()
            wrapped = self._committer.kms.wrap(
                scope_key_ref, key, crypto.wrap_context(self.tenant_id, key_id, 1, unit_id))
            self.insert("key_inventory", {
                "key_id": key_id, "key_version": 1, "key_kind": "unit_data",
                "subject_ref": unit_id, "wrapped_key": wrapped, "scope_key_ref": scope_key_ref,
                "copies": [{"wrapper": "kms", "identity": scope_key_ref}], "state": "live"})
        self._unit_keys[unit_id] = key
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


_TEXT_ARRAY_COLUMNS = {("record", "source_classes"), ("record", "restriction_tags")}


def _is_text_array(table: str, column: str) -> bool:
    return (table, column) in _TEXT_ARRAY_COLUMNS


class Committer:
    """The tenant's single committer, held by one ``upmsd`` process."""

    def __init__(self, conninfo: str, tenant_id: str, kms: crypto.Kms,
                 key_cache: crypto.KeyCache | None = None,
                 lease_seconds: int = LEASE_SECONDS) -> None:
        self.conninfo = conninfo
        self.tenant_id = tenant_id
        self.kms = kms
        self.key_cache = key_cache or crypto.KeyCache()
        self.lease_seconds = lease_seconds
        self.holder = f"{socket.gethostname()}:{os.getpid()}:{new_id()}"
        self.generation: int | None = None
        self._lock_conn: psycopg.Connection | None = None
        self._conn: psycopg.Connection | None = None
        self._commit_lock = threading.Lock()

    # ------------------------------------------------------------ lease

    def acquire(self) -> int:
        lock_conn = psycopg.connect(self.conninfo, autocommit=True)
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
        with lock_conn.transaction():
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

    # ------------------------------------------------------------ keys

    def scope_key_ref(self, conn: psycopg.Connection, scope_id: str) -> str:
        row = conn.execute("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s",
                           (scope_id,)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return row[0]

    def unwrap(self, key_id: str, version: int, subject_ref: str, wrapped: bytes,
               scope_key_ref: str) -> bytes:
        def do() -> bytes:
            try:
                return self.kms.unwrap(scope_key_ref, wrapped,
                                       crypto.wrap_context(self.tenant_id, key_id, version, subject_ref))
            except crypto.KmsUnavailable:
                raise UpmsError("payload_unavailable", reason="kms") from None
        return self.key_cache.get(key_id, version, subject_ref, do)

    def open_result(self, conn: psycopg.Connection, result_id: str) -> dict:
        row = conn.execute(
            "SELECT r.sealed, k.key_id, k.key_version, k.wrapped_key, k.scope_key_ref"
            " FROM canonical.result_record r LEFT JOIN canonical.key_inventory k"
            "   ON k.subject_ref = r.result_id AND k.key_kind = 'unit_data' AND k.state = 'live'"
            " WHERE r.result_id = %s", (result_id,)).fetchone()
        if row is None or row[0] is None or row[1] is None:
            return {"result_missing": result_id}
        key = self.unwrap(row[1], row[2], result_id, row[3], row[4])
        return json.loads(crypto.open_sealed(key, self.tenant_id, result_id, "result", row[0]))

    # ------------------------------------------------------------ commit

    def _begin(self, conn: psycopg.Connection) -> tuple[int, object]:
        """Fence check, lease renewal and position allocation; must run first in the transaction."""
        row = conn.execute(
            "SELECT generation FROM upms_meta.committer WHERE tenant_id = %s FOR UPDATE",
            (self.tenant_id,)).fetchone()
        if row is None or row[0] != self.generation:
            raise UpmsError("fenced")
        conn.execute(
            "UPDATE upms_meta.committer SET lease_expiry = clock_timestamp() + make_interval(secs => %s)"
            " WHERE tenant_id = %s", (self.lease_seconds, self.tenant_id))
        return conn.execute(
            "UPDATE upms_meta.tenant SET last_position = last_position + 1 WHERE tenant_id = %s"
            " RETURNING last_position, clock_timestamp()", (self.tenant_id,)).fetchone()

    def _store_result(self, txn: Txn, *, principal: str, request_id: str, operation: str,
                      digest: bytes, outcome: str, result: dict, result_scope: str,
                      log_position: int | None) -> str:
        result_id = new_id()
        error_code = result.get("error") if outcome == "void" else None
        txn.insert("result_record", {
            "result_id": result_id, "operation": operation, "outcome": outcome,
            "error_code": error_code,
            "sealed": txn.seal(result_id, result_scope, "result", result)})
        txn.insert("idempotency", {
            "principal": principal, "request_id": request_id, "operation": operation,
            "argument_digest": digest, "outcome": outcome, "result_ref": result_id,
            "log_position": log_position})
        return result_id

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

    def commit(self, *, principal: str, request_id: str, operation: str, logical_args: dict,
               result_scope: str, apply: Callable[[Txn], dict],
               log_position: int | None = None) -> CommitResult:
        """Run one mutating operation as one canonical transaction (§6.1, §6.2).

        ``apply`` performs the operation's checks and appends and returns its
        structured result; it raises ``UpmsError`` to refuse. ``result_scope``
        is the scope whose key wraps the result record's own unit key.
        """
        digest = canonical.argument_digest(operation, logical_args)
        with self._commit_lock:
            return self._commit(principal, request_id, operation, digest, result_scope,
                                apply, log_position)

    def _commit(self, principal: str, request_id: str, operation: str, digest: bytes,
                result_scope: str, apply: Callable[[Txn], dict],
                log_position: int | None) -> CommitResult:
        conn = self._connection()
        try:
            with conn.transaction():
                position, at = self._begin(conn)
                prior = conn.execute(
                    "SELECT argument_digest, outcome, result_ref FROM canonical.idempotency"
                    " WHERE tenant_id = %s AND principal = %s AND request_id = %s",
                    (self.tenant_id, principal, request_id)).fetchone()
                if prior is not None:
                    if bytes(prior[0]) != digest:
                        raise UpmsError("idempotency_conflict", request_id=request_id)
                    # Nothing new is written; the position allocation rolls back.
                    stored = self.open_result(conn, prior[2])
                    raise _Replay(CommitResult(None, prior[1], stored, True, prior[2]))
                txn = Txn(conn, self.tenant_id, position, at, self)
                try:
                    result = apply(txn)
                except UpmsError as e:
                    if e.code in NOT_RECORDED:
                        raise
                    raise _Refused() from e    # rolls back everything apply wrote
                self._finish(txn)
                result_id = self._store_result(
                    txn, principal=principal, request_id=request_id, operation=operation,
                    digest=digest, outcome="committed", result=result,
                    result_scope=result_scope, log_position=log_position)
                return CommitResult(position, "committed", result, False, result_id)
        except _Replay as r:
            return r.result
        except _Refused as r:
            refusal = r.__cause__
        # A terminal refusal: record the void outcome in its own transaction (§6.2; §14.2 step 4).
        result = refusal.to_dict()
        with conn.transaction():
            position, at = self._begin(conn)
            txn = Txn(conn, self.tenant_id, position, at, self)
            result_id = self._store_result(
                txn, principal=principal, request_id=request_id, operation=operation,
                digest=digest, outcome="void", result=result, result_scope=result_scope,
                log_position=log_position)
        return CommitResult(position, "void", result, False, result_id)


class _Replay(Exception):
    def __init__(self, result: CommitResult) -> None:
        self.result = result


class _Refused(Exception):
    pass
