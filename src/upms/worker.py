"""The E1, E2 and A worker process (D4 §§3.1, 3.2, 9.3, 9.6).

Run with `python -m upms.worker --config PATH`. It reads only its own service
credential, uses the worker database role and obtains the job's keys from upmsd.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from contextlib import contextmanager
from dataclasses import replace
from itertools import groupby
from threading import Condition, Event, Thread

import psycopg
from cryptography.exceptions import InvalidTag

from . import config, credentials, e2, embedding, index, lexical, similarity
from .client import IndexClient
from .errors import UpmsError
from .index_jobs import AGE_TRIGGER, APPEND, MERGE, REBUILD, SPAN_TRIGGER, table, worker_lock
from .objectstore import ObjectStore
from .process import disable_dumps
from .resources import Processing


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

    @contextmanager
    def also_hold(self, lease):
        with self._condition:
            prior = self._deadline
            self._deadline = lease.deadline if prior is None else min(prior, lease.deadline)
            self._condition.notify()
        try:
            yield
        finally:
            with self._condition:
                self._deadline = prior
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
    def __init__(self, tenant, conninfo, store, client, *, clock=time.monotonic, watchdog_grace=0.5,
                 admit_staging=False, model=None):
        self.tenant, self.conninfo, self.store = tenant, conninfo, store
        self.client, self.clock = client, clock
        self.admit_staging = admit_staging
        self.model = model or embedding.LocalModel(None)
        if not 0 <= watchdog_grace <= 5:
            raise ValueError("invalid watchdog grace")
        self.watchdog_grace = watchdog_grace

    def _lock_scope(self, conn, scope, tier="E1") -> bool:
        lock = worker_lock(self.tenant, scope, tier)
        return conn.execute("SELECT pg_try_advisory_lock(%s)", (lock,)).fetchone()[0]

    def _lease(self, unit=None, *, prior=None, piece=None):
        binding = {"unit": unit} if unit is not None else {"prior": prior} if prior is not None else {}
        if piece is not None:
            binding["piece"] = piece
        result = self.client.call("index_key", **binding)
        return lexical.Lease(bytes.fromhex(result["key"]), result["deadline"])

    def build(self, scope, mode, *, before_publish=None, tier="E1", lane=None, embedding_version=1,
              scheduled=False):
        """Stage an immutable batch and submit it to the committer."""
        if tier == "A" and lane is None:
            lane = "ordinary"
        with psycopg.connect(self.conninfo, autocommit=True) as c:
            if not scheduled and not self._lock_scope(c, scope, tier):
                return None
            seg = None
            pieces = []
            try:
                binding = {} if tier == "E1" else {"tier": tier}
                if lane is not None:
                    binding["lane"] = lane
                if tier == "A":
                    binding["embedding_version"] = embedding_version
                if scheduled:
                    binding["scheduled"] = True
                seg = index.Segment(**self.client.call("index_begin", scope=scope, mode=mode, **binding))
                if scheduled and tier == "A":
                    skipped = self._stage_a_batch(c, seg, pieces)
                else:
                    skipped = self._stage(c, seg)
                if before_publish is not None:
                    before_publish(seg)
                self.client.call("index_publish", **({"skipped": skipped} if skipped else {}))
                return seg
            except (OSError, ConnectionError):
                # The publication reply can be lost after commit. Leave the staged bytes intact.
                raise
            except UpmsError:
                # A typed refusal means publication did not commit.
                if seg is not None:
                    # This connection is closed on exit from build.
                    c.execute("SET statement_timeout = '5s'")
                    for identity in (seg.identity, *pieces):
                        c.execute(f"DELETE FROM {table(seg.tier, 'body')} WHERE tenant_id = %s AND segment_id = %s",
                                  (self.tenant, identity))
                self.client.call("index_abort")
                raise

    def run_scheduled(self, scope, mode, *, tier="E1", lane=None, embedding_version=1):
        """Real lanes publish bounded batches. Keep the unlaned maintenance caller compatible."""
        if lane is not None:
            return self.build(scope, mode, tier=tier, lane=lane, embedding_version=embedding_version, scheduled=True)
        options = {"tier": tier, "lane": lane}
        if tier == "A":
            options["embedding_version"] = embedding_version
        try:
            return self.build(scope, mode, **options)
        except UpmsError as error:
            if tier == "A" and mode == MERGE and error.fields.get("reason") == "embedding_carry":
                # Re-embed from canonical text; a damaged carried body is not reused.
                return self.run_scheduled(scope, REBUILD, tier=tier, lane=lane,
                                          embedding_version=embedding_version)
            if not (tier == "A" and mode in (MERGE, REBUILD)
                    and error.fields.get("reason") == "embedding_segment_full"):
                raise
            try:
                return self.build(scope, APPEND, **options)
            except UpmsError as append_error:
                if append_error.fields.get("reason") in ("embedding_requires_rebuild", "embedding_no_new_spans"):
                    raise error from None
                raise

    def _stage(self, conn, segment):
        with _LeaseWatchdog(self.clock, self.watchdog_grace) as watchdog:
            if segment.tier == "A":
                parts, skipped = self._seal_a(conn, segment, watchdog)
            else:
                parts, skipped = self._seal(conn, segment, watchdog), []
        self._insert_body(conn, segment, parts)
        return skipped

    def _insert_body(self, conn, segment, parts):
        if self.admit_staging:
            self.client.call("index_stage", bytes=sum(map(len, parts)))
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
        # E2 leaves out the units the daemon excluded (tags no reader can satisfy, R8-2).
        excluded = set(self._fields(None, lambda: None)["excluded"]) if segment.tier == "E2" else set()
        for unit, group in groupby(rows, key=lambda span: span.revision):
            spans = list(group)
            if unit in excluded:
                continue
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

    def _stage_a_batch(self, conn, segment, pieces):
        with _LeaseWatchdog(self.clock, self.watchdog_grace) as watchdog:
            return self._seal_a_batch(conn, segment, pieces, watchdog)

    def _seal_a_batch(self, conn, segment, pieces, watchdog):
        model = self.model.get()
        version = next(v for v in embedding.VERSIONS.values() if v.identity == segment.version)
        plan = self._fields(None, lambda: None)
        cap = plan["body_cap"]
        builder = similarity.Builder(self.tenant, segment, cap=cap)
        rows = lexical.spans(conn, self.tenant, segment.scope, segment.first, segment.last)
        units = {span.revision: span for span in rows}
        skipped = []

        def output_lease():
            return self._lease(piece=builder.segment.identity if builder.segment != segment else None)

        def stage():
            lease = output_lease()
            with watchdog.also_hold(lease):
                parts = builder.seal(lease.use(self.clock))
                lease.use(self.clock)
            del lease
            self._insert_body(conn, builder.segment, parts)

        for unit in plan["selected"]:
            for locator, text, headings, channel, check in self._embedding_inputs(
                    units[unit], model, version, watchdog):
                if self._overlong_rendering(model, text, channel, headings, version, locator):
                    skipped.append([unit, locator.chunk])
                    continue
                size = similarity.sealed_size(locator)
                if 1 + size > cap:
                    raise UpmsError("processing_deferred", reason="embedding_segment_full")
                if len(builder.body) + size > cap:
                    stage()
                    identity = self.client.call("index_piece")["identity"]
                    pieces.append(identity)
                    builder = similarity.Builder(self.tenant, replace(segment, identity=identity), cap=cap)
                vector = model.passage(text, channel, headings, version)
                check()
                lease = output_lease()
                with watchdog.also_hold(lease):
                    builder.add(locator, vector, lease.use(self.clock))
                    lease.use(self.clock)
                del vector, lease
        stage()
        return skipped

    def _seal_a(self, conn, segment, watchdog):
        model = self.model.get()
        version = next(v for v in embedding.VERSIONS.values() if v.identity == segment.version)
        builder = similarity.Builder(self.tenant, segment)
        plan = self._fields(None, lambda: None)
        segment_key = self._lease()
        watchdog.hold(segment_key)
        with lexical.statement_deadline(conn, segment_key.deadline, self.clock):
            rows = lexical.spans(conn, self.tenant, segment.scope, 1, segment.last)
        watchdog.hold()
        units = {span.revision: span for span in rows}
        excluded = set(plan["excluded"])
        surviving = {span.ref for span in rows if span.revision not in excluded}
        for item in plan["carry"]:
            previous = index.Segment(**item)
            try:
                prior_key = self._lease(prior=previous.identity)
                segment_key = self._lease()
                watchdog.hold(prior_key, segment_key)
                parts = similarity.segment_body(conn, self.tenant, previous)
                if parts is None:
                    raise UpmsError("payload_unavailable", reason="embedding_segment")
                # Stream one decrypted vector at a time and re-seal it at once, so no
                # plaintext copy outlives the prior key's lease (D4 §9.6, F-I10B3-A01).
                for locator, vector in similarity.vectors(self.tenant, previous, parts, prior_key, self.clock):
                    if locator.survives(surviving):
                        builder.add(locator, vector, segment_key.use(self.clock))
                    del vector
            except UpmsError:
                # A damaged or unreadable prior body cannot be carried (F-C10B-R02). The
                # scheduler rebuilds from the fidelity plane instead of retrying this MERGE.
                raise UpmsError("payload_unavailable", reason="embedding_carry") from None
            finally:
                parts = prior_key = None
            watchdog.hold()
        projected = len(builder.body)
        for unit in plan["selected"]:
            for locator, text, headings, channel, check in self._embedding_inputs(
                    units[unit], model, version, watchdog):
                if not self._overlong_rendering(model, text, channel, headings, version, locator):
                    projected += similarity.sealed_size(locator)
                    if projected > similarity.MAX_BODY_BYTES:
                        raise UpmsError("processing_deferred", reason="embedding_segment_full")
                check()

        skipped = []
        for unit in plan["selected"]:
            segment_key = self._lease()
            for locator, text, headings, channel, check in self._embedding_inputs(
                    units[unit], model, version, watchdog, segment_key):
                if self._overlong_rendering(model, text, channel, headings, version, locator):
                    skipped.append([unit, locator.chunk])
                    continue
                vector = model.passage(text, channel, headings, version)
                check()
                builder.add(locator, vector, segment_key.use(self.clock))
        segment_lease = self._lease()
        watchdog.hold(segment_lease)
        parts = builder.seal(segment_lease.use(self.clock))
        segment_lease.use(self.clock)
        return parts, skipped

    @staticmethod
    def _overlong_rendering(model, text, channel, headings, version, locator):
        return (locator.rendering is not None and
                len(model.tokenizer.encode(model.passage_input(text, channel, headings, version)).ids)
                > embedding.MODEL_LIMIT)

    def _embedding_inputs(self, span, model, version, watchdog, segment_lease=None):
        unit = span.revision
        unit_lease = self._lease(unit)
        watchdog.hold(unit_lease)
        fields = self._fields(unit, lambda: unit_lease.use(self.clock))
        original = fields["revision"]
        source_lease = unit_lease if original == unit else self._lease(original)
        watchdog.hold(unit_lease, source_lease, *([segment_lease] if segment_lease is not None else []))
        raw = lexical.payload(self.store, self.tenant, fields["payload"], source_lease, self.clock)
        channel = fields.get("channel")

        def check():
            unit_lease.use(self.clock)
            source_lease.use(self.clock)

        for locator, text, headings in similarity.vector_inputs(
                model, raw, original, fields["spans"], channel, version,
                rendering=span.revision if span.original_revision is not None else None,
                rendering_span=span.original_span, edits=fields["edits"]):
            check()
            yield locator, text, headings, channel, check
        check()
        watchdog.hold()

    def _fields(self, unit, check):
        encoded = bytearray()
        offset = 0
        while offset is not None:
            check()
            binding = {"unit": unit} if unit is not None else {}
            page = self.client.call("index_fields", offset=offset, **binding)
            encoded.extend(bytes.fromhex(page["chunk"]))
            offset = page["next_offset"]
        return json.loads(encoded)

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
            for kind, value, ref, locator in e2.sources(spans, text, fields):
                builder.add(kind, value, ref, locator, index_lease.use(self.clock))
            builder.span_count += len(spans)
            unit_lease.use(self.clock)
            index_lease.use(self.clock)
        except (InvalidTag, ValueError, TypeError, KeyError):
            raise UpmsError("payload_unavailable", reason="extraction_input") from None


def _serve_lane(cfg, lane, stop=None, model=None):
    store = None
    try:
        places = credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)
        store = ObjectStore(cfg.objects)
        while True:
            success, worked = True, False
            try:
                with IndexClient(cfg.socket, places) as client:
                    worker = Worker(cfg.tenant, cfg.worker_conninfo(), store, client, admit_staging=True, model=model)
                    response = client.call("index_schedule", spans=SPAN_TRIGGER, seconds=AGE_TRIGGER, lane=lane)
                    for job in response["work"]:
                        try:
                            worked |= worker.run_scheduled(**job, lane=lane) is not None
                        except UpmsError as error:
                            print(f"upms-worker: index_job_refused {error.code}", file=sys.stderr)
                            success = False
            except (OSError, psycopg.Error, UpmsError) as error:
                print(f"upms-worker: connection_unavailable {type(error).__name__}", file=sys.stderr)
                success = False
            if stop is None or stop.is_set():
                return success
            if lane == "sweep" and success and worked:
                continue
            if stop.wait(Processing.RETRY_SECONDS):
                return success
    except Exception as error:
        print(f"upms-worker: stopped {type(error).__name__}", file=sys.stderr)
        if stop is not None:
            stop.set()
        return False
    finally:
        if store is not None:
            store.close()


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
        model = embedding.LocalModel(cfg.embedding_model_dir)
        if args.once:
            # The ordinary lane leaves the oldest entry for the sweep.
            results = [_serve_lane(cfg, lane, model=model) for lane in ("ordinary", "sweep")]
            return int(not all(results))
        stop = Event()
        runners = [Thread(target=_serve_lane, args=(cfg, lane, stop, model), daemon=True)
                   for lane in ("ordinary", "sweep")]
        for runner in runners:
            runner.start()
        try:
            stop.wait()
            return 1
        finally:
            stop.set()
    except KeyboardInterrupt:
        return 0
    except Exception as exc:
        print(f"upms-worker: stopped {type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
