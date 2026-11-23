"""The E1 worker process (D4 §§3.1, 3.2, 9.3, 9.6).

Run with `python -m upms.worker --config PATH`. It reads only its own service
credential, uses the worker database role and obtains the job's keys from upmsd.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import time
from itertools import groupby

import psycopg

from . import config, credentials, index, lexical
from .client import IndexClient
from .errors import UpmsError
from .index_jobs import AGE_TRIGGER, SPAN_TRIGGER
from .objectstore import ObjectStore
from .process import disable_dumps


class Worker:
    def __init__(self, tenant, conninfo, store, client, *, clock=time.monotonic):
        self.tenant, self.conninfo, self.store = tenant, conninfo, store
        self.client, self.clock = client, clock

    def _lease(self, unit=None):
        result = self.client.call("index_key", **({"unit": unit} if unit is not None else {}))
        return lexical.Lease(bytes.fromhex(result["key"]), result["deadline"])

    def build(self, scope, mode, *, before_publish=None):
        """Take the scope's worker lock, stage one immutable body, then submit publication."""
        lock = int.from_bytes(hashlib.sha256(f"upms/e1/worker/{self.tenant}/{scope}".encode()).digest()[:8],
                              "big", signed=True)
        with psycopg.connect(self.conninfo, autocommit=True) as c:
            if not c.execute("SELECT pg_try_advisory_lock(%s)", (lock,)).fetchone()[0]:
                return None
            seg = None
            try:
                seg = index.Segment(**self.client.call("index_begin", scope=scope, mode=mode))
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
                    c.execute("DELETE FROM serving.e1_body WHERE tenant_id = %s AND segment_id = %s",
                              (self.tenant, seg.identity))
                self.client.call("index_abort")
                raise

    def _stage(self, conn, segment):
        builder = index.Builder(segment)
        rows = lexical.spans(conn, self.tenant, segment.scope, segment.first, segment.last)
        index_lease = self._lease()
        for unit, group in groupby(rows, key=lambda span: span.revision):
            spans = list(group)
            unit_lease = self._lease(unit)
            text = lexical.payload(self.store, self.tenant, spans[0].payload_ref, unit_lease, self.clock)
            for span in spans:
                tokens = lexical.analyze_span(span, text)
                unit_lease.use(self.clock)
                if self.clock() >= index_lease.deadline:
                    index_lease = self._lease()
                builder.add(span, tokens, index_lease.use(self.clock))
                index_lease.use(self.clock)
                unit_lease.use(self.clock)
                del tokens
            del text, unit_lease
        if self.clock() >= index_lease.deadline:
            index_lease = self._lease()
        parts = builder.seal(self.tenant, index_lease.use(self.clock))
        index_lease.use(self.clock)
        del index_lease
        conn.execute("INSERT INTO serving.e1_body (segment_id, tenant_id, scope_id, postings, summary, statistics)"
                     " VALUES (%s,%s,%s,%s,%s,%s)", (segment.identity, self.tenant, segment.scope, *parts))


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
