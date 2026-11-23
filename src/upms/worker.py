"""The E1 and E2 worker process (D4 §§3.1, 3.2, 9.3, 9.6).

Run with `python -m upms.worker --config PATH`. It reads only its own service
credential, uses the worker database role and obtains the job's keys from upmsd.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import traceback
from itertools import groupby
from threading import Condition, Thread

import psycopg
from cryptography.exceptions import InvalidTag

from . import config, credentials, e2, index, lexical
from .client import IndexClient
from .errors import UpmsError
from .index_jobs import AGE_TRIGGER, SPAN_TRIGGER, table
from .objectstore import ObjectStore
from .process import disable_dumps


class _LeaseWatchdog:
    """One independent deadline watcher per stage, including blocked store and SQL calls."""

    def __init__(self, clock, grace):
        self.clock, self.grace = clock, grace
        self._condition = Condition()
        self._deadline = None
        self._closed = False
        self._thread = Thread(target=self._watch, daemon=True)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, exc_type, error, tb):
        if error is not None:
            _release_failure_frames(error)
        with self._condition:
            self._closed = True
            self._condition.notify()
        self._thread.join()

    def hold(self, *leases):
        with self._condition:
            self._deadline = min((lease.deadline for lease in leases), default=None)
            self._condition.notify()

    def _watch(self):
        with self._condition:
            while not self._closed:
                if self._deadline is None:
                    self._condition.wait()
                    continue
                remaining = self._deadline + self.grace - self.clock()
                if remaining <= 0:
                    os._exit(124)
                    return
                self._condition.wait(remaining)


def _release_failure_frames(error: BaseException) -> None:
    """Release unwound key-bearing frames, including suppressed exception contexts."""
    pending = [error]
    seen = set()
    while pending:
        failure = pending.pop()
        if id(failure) in seen:
            continue
        seen.add(id(failure))
        traceback.clear_frames(failure.__traceback__)
        failure.__traceback__ = None
        pending.extend(cause for cause in (failure.__cause__, failure.__context__) if cause is not None)
        if isinstance(failure, BaseExceptionGroup):
            pending.extend(failure.exceptions)


class Worker:
    def __init__(self, tenant, conninfo, store, client, *, clock=time.monotonic, watchdog_grace=0.5):
        self.tenant, self.conninfo, self.store = tenant, conninfo, store
        self.client, self.clock = client, clock
        if not 0 <= watchdog_grace <= 5:
            raise ValueError("invalid watchdog grace")
        self.watchdog_grace = watchdog_grace

    def _lock_scope(self, conn, scope, tier="E1") -> bool:
        lock = int.from_bytes(hashlib.sha256(f"upms/{tier.lower()}/worker/{self.tenant}/{scope}".encode()).digest()[:8],
                              "big", signed=True)
        return conn.execute("SELECT pg_try_advisory_lock(%s)", (lock,)).fetchone()[0]

    def _lease(self, unit=None):
        result = self.client.call("index_key", **({"unit": unit} if unit is not None else {}))
        return lexical.Lease(bytes.fromhex(result["key"]), result["deadline"])

    def build(self, scope, mode, *, before_publish=None, tier="E1"):
        """Take the scope's worker lock, stage one immutable body, then submit publication."""
        with psycopg.connect(self.conninfo, autocommit=True) as c:
            if not self._lock_scope(c, scope, tier):
                return None
            seg = None
            try:
                binding = {} if tier == "E1" else {"tier": tier}
                seg = index.Segment(**self.client.call("index_begin", scope=scope, mode=mode, **binding))
                self._stage(c, seg)
                if before_publish is not None:
                    before_publish(seg)
                self.client.call("index_publish")
                return seg
            except (OSError, ConnectionError):
                # The publication reply can be lost after commit. Leave the staged bytes intact.
                raise
            except UpmsError:
                # A typed refusal means publication did not commit.
                if seg is not None:
                    # This connection is closed on exit from build.
                    c.execute("SET statement_timeout = '5s'")
                    c.execute(f"DELETE FROM {table(seg.tier, 'body')} WHERE tenant_id = %s AND segment_id = %s",
                              (self.tenant, seg.identity))
                self.client.call("index_abort")
                raise

    def _stage(self, conn, segment):
        with _LeaseWatchdog(self.clock, self.watchdog_grace) as watchdog:
            parts = self._seal(conn, segment, watchdog)
        conn.execute(f"INSERT INTO {table(segment.tier, 'body')}"
                     " (segment_id, tenant_id, scope_id, postings, summary, statistics)"
                     " VALUES (%s,%s,%s,%s,%s,%s)", (segment.identity, self.tenant, segment.scope, *parts))

    def _seal(self, conn, segment, watchdog):
        # Unwind this frame before the watchdog clears any failure tracebacks.
        builder = index.Builder(segment) if segment.tier == "E1" else e2.Builder(segment)
        index_lease = self._lease()
        watchdog.hold(index_lease)
        with lexical.statement_deadline(conn, index_lease.deadline, self.clock):
            rows = lexical.spans(conn, self.tenant, segment.scope, segment.first, segment.last)
        for unit, group in groupby(rows, key=lambda span: span.revision):
            spans = list(group)
            unit_lease = self._lease(unit)
            watchdog.hold(index_lease, unit_lease)
            text = lexical.payload(self.store, self.tenant, spans[0].payload_ref, unit_lease, self.clock)
            if segment.tier == "E2":
                if self.clock() >= index_lease.deadline:
                    del index_lease
                    watchdog.hold(unit_lease)
                    index_lease = self._lease()
                    watchdog.hold(index_lease, unit_lease)
                self._extract(builder, spans, text, unit_lease, index_lease)
            else:
                for span in spans:
                    tokens = lexical.analyze_span(span, text)
                    unit_lease.use(self.clock)
                    if self.clock() >= index_lease.deadline:
                        del index_lease
                        watchdog.hold(unit_lease)
                        index_lease = self._lease()
                        watchdog.hold(index_lease, unit_lease)
                    builder.add(span, tokens, index_lease.use(self.clock))
                    index_lease.use(self.clock)
                    unit_lease.use(self.clock)
                    del tokens
            del text, unit_lease
            watchdog.hold(index_lease)
        if self.clock() >= index_lease.deadline:
            del index_lease
            watchdog.hold()
            index_lease = self._lease()
            watchdog.hold(index_lease)
        parts = builder.seal(self.tenant, index_lease.use(self.clock))
        index_lease.use(self.clock)
        del index_lease
        return parts

    def _extract(self, builder, spans, text, unit_lease, index_lease):
        try:
            encoded = bytearray()
            offset = 0
            while offset is not None:
                unit_lease.use(self.clock)
                index_lease.use(self.clock)
                page = self.client.call("index_fields", unit=spans[0].revision, offset=offset)
                encoded.extend(bytes.fromhex(page["chunk"]))
                offset = page["next_offset"]
            fields = json.loads(encoded)
            for kind, value, ref, locator in e2.sources(self.tenant, spans, text, unit_lease.use(self.clock), fields):
                builder.add(kind, value, ref, locator, index_lease.use(self.clock))
            builder.span_count += len(spans)
            unit_lease.use(self.clock)
            index_lease.use(self.clock)
        except (InvalidTag, ValueError, TypeError, KeyError):
            raise UpmsError("payload_unavailable", reason="extraction_input") from None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="upms-worker")
    parser.add_argument("--config", required=True)
    parser.add_argument("--once", action="store_true", help="run one scheduling pass")
    args = parser.parse_args(argv)
    try:
        disable_dumps()
    except (OSError, RuntimeError, ValueError, AttributeError):
        print("upms-worker: crash_dump_protection_unavailable", file=sys.stderr)
        return 2
    try:
        cfg = config.load(args.config)
        store = ObjectStore(cfg.objects)
        places = credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)
        try:
            while True:
                try:
                    with IndexClient(cfg.socket, places) as client:
                        worker = Worker(cfg.tenant, cfg.worker_conninfo(), store, client)
                        for job in client.call("index_schedule", spans=SPAN_TRIGGER, seconds=AGE_TRIGGER)["work"]:
                            try:
                                worker.build(**job)
                            except UpmsError as exc:
                                print(f"upms-worker: index_job_refused {exc.code}", file=sys.stderr)
                                if args.once:
                                    return 1
                except (OSError, psycopg.Error, UpmsError) as exc:
                    print(f"upms-worker: connection_unavailable {type(exc).__name__}", file=sys.stderr)
                    if args.once:
                        return 1
                if args.once:
                    return 0
                time.sleep(0.5)
        finally:
            store.close()
    except KeyboardInterrupt:
        return 0
    except Exception as exc:
        print(f"upms-worker: stopped {type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
