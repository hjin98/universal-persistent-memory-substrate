"""Outbox consumers (D4 0.38 §6.3; evidence T10 d and f).

Delivery is at least once. Each consumer (``indexer``, ``projection``,
``purge``) keeps a durable watermark per tenant and advances it only past
positions it has finished. Positions are handled in order: a position whose
handler fails blocks its successors for that consumer until it is retried
successfully or recorded as failed with a coverage effect. Consumers
deduplicate by ``(outbox_position, consumer)``: a position already finished
or recorded failed is never handled again, so a duplicate delivery has no
second effect.

Within one tenant, outbox positions increase in commit order, because the
committer serializes the tenant's commits and each transaction takes its
positions while holding the tenant's committer row lock (§6.1).

The handler runs in the same transaction that records the position as done
and advances the watermark, so a crash between the effect and the record
cannot happen for effects written to the same database. A handler with
effects elsewhere must make them idempotent by position.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import psycopg

from .db.serving import connect
from psycopg.types.json import Jsonb

CONSUMERS = ("indexer", "projection", "purge")


@dataclass(frozen=True)
class Delivery:
    position: int
    commit_position: int
    event_kind: str
    refs: list


Handler = Callable[[psycopg.Connection, Delivery], dict | None]


class Blocked(Exception):
    """A failed position blocks its successors (§6.3)."""

    def __init__(self, position: int, cause: BaseException) -> None:
        super().__init__(f"outbox delivery failed: {type(cause).__name__}")
        self.position, self.cause = position, cause


class Unfinished(Exception):
    """A consumer is waiting for its durable work owner."""


class Consumer:
    def __init__(self, conninfo: str, tenant_id: str, consumer: str, handler: Handler) -> None:
        if consumer not in CONSUMERS:
            raise ValueError(f"unknown consumer {consumer!r}")
        self.conninfo, self.tenant_id, self.consumer, self.handler = conninfo, tenant_id, consumer, handler

    def watermark(self, conn: psycopg.Connection) -> int:
        row = conn.execute("SELECT position FROM upms_meta.consumer_watermark"
                           " WHERE tenant_id = %s AND consumer = %s",
                           (self.tenant_id, self.consumer)).fetchone()
        return row[0] if row else 0

    def _next(self, conn: psycopg.Connection, after: int) -> Delivery | None:
        row = conn.execute(
            "SELECT outbox_position, commit_position, event_kind, refs FROM canonical.outbox"
            " WHERE tenant_id = %s AND outbox_position > %s ORDER BY outbox_position LIMIT 1",
            (self.tenant_id, after)).fetchone()
        return Delivery(*row) if row else None

    def _advance(self, conn: psycopg.Connection, d: Delivery, result: str,
                 coverage_effect: dict | None) -> None:
        conn.execute(
            "INSERT INTO upms_meta.outbox_done (outbox_position, consumer, result, coverage_effect)"
            " VALUES (%s, %s, %s, %s)", (d.position, self.consumer, result,
                                         Jsonb(coverage_effect) if coverage_effect else None))
        conn.execute(
            "INSERT INTO upms_meta.consumer_watermark (tenant_id, consumer, position) VALUES (%s, %s, %s)"
            " ON CONFLICT (tenant_id, consumer) DO UPDATE SET position = EXCLUDED.position"
            " WHERE consumer_watermark.position < EXCLUDED.position",
            (self.tenant_id, self.consumer, d.position))

    def deliver(self, conn: psycopg.Connection, d: Delivery) -> bool:
        """Handle one delivery if it is the next one; returns False for a duplicate or out-of-order one."""
        with conn.transaction():
            # Serialize this consumer's progress for the tenant.
            conn.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                         (f"outbox|{self.tenant_id}|{self.consumer}",))
            done = conn.execute("SELECT 1 FROM upms_meta.outbox_done"
                                " WHERE outbox_position = %s AND consumer = %s",
                                (d.position, self.consumer)).fetchone()
            nxt = self._next(conn, self.watermark(conn))
            if done is not None or nxt is None or nxt.position != d.position:
                return False                    # a duplicate, or not this consumer's next position
            coverage_effect = self.handler(conn, d)
            self._advance(conn, d, "failed" if coverage_effect else "finished", coverage_effect)
            return True

    def run(self, limit: int = 1000) -> int:
        """Handle pending positions in order; raises ``Blocked`` at the first failure."""
        handled = 0
        with connect(self.conninfo, autocommit=True) as conn:
            while handled < limit:
                d = self._next(conn, self.watermark(conn))
                if d is None:
                    break
                try:
                    if self.deliver(conn, d):
                        handled += 1
                except Exception as e:          # the handler failed; its transaction rolled back
                    raise Blocked(d.position, e) from e
        return handled

    def record_failed(self, position: int, coverage_effect: dict) -> None:
        """Record a blocked position as failed with its coverage effect, unblocking its successors."""
        if not coverage_effect:
            raise ValueError("a failed position needs its coverage effect")
        with connect(self.conninfo, autocommit=True) as conn, conn.transaction():
            conn.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                         (f"outbox|{self.tenant_id}|{self.consumer}",))
            d = self._next(conn, self.watermark(conn))
            if d is None or d.position != position:
                raise ValueError(f"position {position} is not this consumer's blocked position")
            self._advance(conn, d, "failed", coverage_effect)

    def drain_ready(self, limit: int) -> None:
        """Advance across completed work, keeping the first unfinished entry pending."""
        try:
            self.run(limit)
        except Blocked as blocked:
            if not isinstance(blocked.cause, Unfinished):
                raise


def index_consumer(jobs):
    """Acknowledge actual publication or durable retry state, including after restart."""
    from . import embedding, index, lexical
    from .index_jobs import VERSIONS

    tenant = jobs.tenant

    def finished(conn, entry):
        if entry.event_kind in ("event_committed", "replacement_opened"):
            revision = entry.refs[0]
        elif entry.event_kind in ("correction_applied", "redaction_applied") and len(entry.refs) > 1:
            revision = entry.refs[1]
        else:
            # Other events have no new span to index. Eligibility changes
            # are checked by reads at the barrier; live rewrites are purge work.
            return None
        row = conn.execute("SELECT home_scope FROM canonical.record WHERE tenant_id = %s AND revision_id = %s",
                           (tenant, revision)).fetchone()
        if row is None:
            raise Unfinished
        scope, = row
        spans = lexical.spans(conn, tenant, scope, entry.commit_position, entry.commit_position, revision=revision)
        if not spans:
            return None

        failures = {}
        for tier in ("E1", "E2", "A"):
            program = jobs.served.identity if tier == "A" else VERSIONS[tier]
            inputs = spans
            if tier == "A":
                if embedding.policy(conn, tenant, scope) is None:
                    continue
                if jobs.served == embedding.VERSIONS[1]:
                    inputs = [span for span in spans if span.original_revision is None]
            _published, serving, _key = jobs._catalog(conn, scope, tier, program)
            _, gap = index.coverage(inputs, serving, program)
            if not gap:
                continue
            failed = set(conn.execute(
                "SELECT span_no FROM serving.index_retry WHERE tenant_id = %s AND scope_id = %s"
                " AND tier = %s AND program = %s AND revision_id = %s AND attempts > 0",
                (tenant, scope, tier, program, revision)))
            if any((span.number,) not in failed for span in gap):
                raise Unfinished
            failures[tier] = len(gap)
        return {"unindexed_spans": failures} if failures else None

    return Consumer(jobs.committer.conninfo, tenant, "indexer", finished)
