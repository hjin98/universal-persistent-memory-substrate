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
from itertools import groupby
from threading import Condition, Event, Thread

import psycopg

from . import config, credentials, e2, embedding, index, lexical, similarity
from .client import IndexClient
from .errors import UpmsError
from .index_jobs import APPEND, MERGE, RETRY_REASONS, table, worker_lock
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


def _failure_reason(error):
    if isinstance(error, OSError):
        return "payload_io"
    reason = error.fields.get("reason") if isinstance(error, UpmsError) else None
    return reason if isinstance(reason, str) and reason in RETRY_REASONS else "index_input"


class Worker:
    def __init__(self, tenant, conninfo, store, client, *, clock=time.monotonic, watchdog_grace=0.5,
                 admit_staging=False, model=None, hook=None):
        self.tenant, self.conninfo, self.store = tenant, conninfo, store
        self.client, self.clock = client, clock
        self.admit_staging = admit_staging
        self.hook = hook
        self.model = model or embedding.LocalModel(None)
        if not 0 <= watchdog_grace <= 5:
            raise ValueError("invalid watchdog grace")
        self.watchdog_grace = watchdog_grace

    def _lock_scope(self, conn, scope, tier="E1") -> bool:
        lock = worker_lock(self.tenant, scope, tier)
        return conn.execute("SELECT pg_try_advisory_lock(%s)", (lock,)).fetchone()[0]

    def _lease(self, unit=None, *, prior=None):
        binding = {"unit": unit} if unit is not None else {"prior": prior} if prior is not None else {}
        result = self.client.call("index_key", **binding)
        return lexical.Lease(bytes.fromhex(result["key"]), result["deadline"])

    def build(self, scope, mode, *, before_publish=None, tier="E1", lane=None, embedding_version=1,
              scheduled=False):
        """Stage an immutable batch and submit it to the committer."""
        if tier == "A" and lane is None:
            lane = "ordinary"
        with psycopg.connect(self.conninfo, autocommit=True) as c:
            if not self._lock_scope(c, scope, tier):
                if lane is not None:
                    self.client.call("index_blocked", scope=scope, tier=tier, lane=lane)
                return None
            seg = None
            try:
                binding = {} if tier == "E1" else {"tier": tier}
                if lane is not None:
                    binding["lane"] = lane
                if tier == "A":
                    binding["embedding_version"] = embedding_version
                if scheduled:
                    binding["scheduled"] = True
                seg = index.Segment(**self.client.call("index_begin", scope=scope, mode=mode, **binding))
                result = self._stage(c, seg)
                if before_publish is not None:
                    before_publish(seg)
                reply = self.client.call("index_publish", **(result or {}))
                if reply.get("state") == "failed":
                    if mode == MERGE:
                        raise UpmsError("processing_deferred", reason="merge_input")
                    return None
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

    def run_scheduled(self, scope, mode, *, tier="E1", lane=None, embedding_version=1):
        try:
            return self.build(scope, mode, tier=tier, lane=lane, embedding_version=embedding_version,
                              scheduled=lane is not None)
        except UpmsError as error:
            if mode == MERGE and error.fields.get("reason") == "merge_input":
                return self.build(scope, MERGE, tier=tier, lane=lane, embedding_version=embedding_version,
                                  scheduled=lane is not None)
            raise

    def _stage(self, conn, segment):
        with _LeaseWatchdog(self.clock, self.watchdog_grace) as watchdog:
            if segment.tier == "A":
                parts, result = self._seal_a(conn, segment, watchdog)
            else:
                parts, failed = self._seal(conn, segment, watchdog)
                result = {"failed": failed} if failed else {}
        blocked = result.get("failed", []) + result.get("deferred", [])
        selected = sum(hi - lo for runs in (segment.span_ranges or {}).values() for lo, hi in runs)
        if parts is not None and (not blocked or len(blocked) < selected or result.get("continuation")):
            self._insert_body(conn, segment, parts)
            if self.hook is not None:
                self.hook("index.mid_build")
        return result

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
        rows = index.coverage(rows, (segment,))[0][segment.identity]
        failed = []
        for unit, group in groupby(rows, key=lambda span: span.revision):
            spans = list(group)
            if unit in excluded:
                continue
            try:
                unit_lease = self._lease(unit)
                watchdog.hold(index_lease, unit_lease)
                text = lexical.payload(self.store, self.tenant, spans[0].payload_ref, unit_lease, self.clock)
                fields = self._fields(unit, lambda: unit_lease.use(self.clock)) if segment.tier == "E2" else None
            except Exception as error:
                failed.extend([*span.ref, _failure_reason(error)] for span in spans)
                continue
            finally:
                watchdog.hold(index_lease)
            for span in spans:
                attempt = type(builder)(segment)
                try:
                    if self.clock() >= index_lease.deadline:
                        index_lease = self._lease()
                    watchdog.hold(index_lease, unit_lease)
                    key = index_lease.use(self.clock)
                    if fields is None:
                        attempt.add(span, lexical.analyze_span(span, text), key)
                    else:
                        for kind, value, ref, locator in e2.sources([span], text, fields):
                            attempt.add(kind, value, ref, locator, key)
                    unit_lease.use(self.clock)
                    index_lease.use(self.clock)
                except Exception as error:
                    failed.append([*span.ref, _failure_reason(error)])
                else:
                    for term, entries in attempt.postings.items():
                        if fields is None:
                            builder.postings[term].update(entries)
                        else:
                            builder.postings[term].extend(entries)
                    builder.span_count += 1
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
        return parts, failed

    def _seal_a(self, conn, segment, watchdog):
        model = self.model.get()
        version = next(v for v in embedding.VERSIONS.values() if v.identity == segment.version)
        plan = self._fields(None, lambda: None)
        cap = plan["body_cap"]
        builder = similarity.Builder(self.tenant, segment, cap=cap)
        rows = lexical.spans(conn, self.tenant, segment.scope, segment.first, segment.last)
        selected = index.coverage(rows, (segment,))[0][segment.identity]
        units = {span.revision: span for span in selected}
        owned = {(span.revision, span.number) for span in selected}
        skipped, failed, deferred = [], [], []
        continuation = None
        passages = 0
        resume = segment.scan or {}
        if plan["carry"]:
            surviving = {span.ref for span in lexical.spans(conn, self.tenant, segment.scope, 1, segment.last)
                         if span.revision not in plan["excluded"]}
            for item in plan["carry"]:
                previous = index.Segment(**item)
                try:
                    prior_key, key = self._lease(prior=previous.identity), self._lease()
                    watchdog.hold(prior_key, key)
                    parts = similarity.segment_body(conn, self.tenant, previous)
                    if parts is None:
                        raise UpmsError("payload_unavailable", reason="embedding_segment")
                    for locator, vector in similarity.vectors(self.tenant, previous, parts, prior_key, self.clock):
                        if locator.survives(surviving):
                            builder.add(locator, vector, key.use(self.clock))
                        del vector
                except Exception as error:
                    return None, {"failed": [[*span.ref, _failure_reason(error)] for span in selected
                                              if index.covers_ref(previous, span.ref)]}
                finally:
                    parts = prior_key = key = None
                    watchdog.hold()
        for i, unit in enumerate(plan["selected"] if not plan["carry"] else ()):
            current = None
            unit_refs = [span.ref for span in selected if span.revision == unit]
            broken = {}
            try:
                key = self._lease()
                for locator, text, headings, channel, check in self._embedding_inputs(
                        units[unit], model, version, watchdog, lambda: key):
                    owner = (unit, 0 if locator.rendering is not None else locator.spans[0][0])
                    if owner not in owned or owner in broken or locator.chunk < resume.get(f"{unit}/{owner[1]}", 0):
                        continue
                    if owner != current:
                        current = owner
                        start, count = len(builder.body), builder.count
                    try:
                        if self._overlong_rendering(model, text, channel, headings, version, locator):
                            skipped.append([unit, locator.chunk])
                            continue
                        size = similarity.sealed_size(locator)
                        if 1 + size > cap:
                            raise UpmsError("processing_deferred", reason="embedding_segment_full")
                        if len(builder.body) + size > cap or passages >= 256:
                            if builder.count > count:
                                continuation = [*owner, locator.chunk]
                            rest = set(plan["selected"][i+1:])
                            deferred = [list(span.ref) for span in selected if span.revision in rest or
                                        (span.revision == unit and span.number >= owner[1]
                                         and span.ref not in broken)]
                            break
                        if key.deadline - self.clock() < 15:
                            key = self._lease()
                        check()
                        vector = model.passage(text, channel, headings, version)
                        passages += 1
                        check()
                        builder.add(locator, vector, key.use(self.clock))
                        del vector
                    except Exception as error:
                        del builder.body[start:]
                        builder.count = count
                        broken[owner] = _failure_reason(error)
            except Exception as error:
                if current is not None:
                    del builder.body[start:]
                    builder.count = count
                broken.update((ref, _failure_reason(error)) for ref in unit_refs
                              if current is None or ref[1] >= current[1])
            finally:
                watchdog.hold()
            failed.extend([*ref, reason] for ref, reason in sorted(broken.items()))
            if deferred:
                break
        lease = self._lease()
        watchdog.hold(lease)
        parts = builder.seal(lease.use(self.clock))
        lease.use(self.clock)
        blocked = {tuple(item[:2]) for item in failed + deferred}
        completed = {span.revision for span in selected if span.ref not in blocked}
        skipped = [item for item in skipped if item[0] in completed]
        return parts, {field: value for field, value in (("skipped", skipped), ("failed", failed),
                                                         ("deferred", deferred), ("continuation", continuation)) if value}

    @staticmethod
    def _overlong_rendering(model, text, channel, headings, version, locator):
        return (locator.rendering is not None and
                len(model.tokenizer.encode(model.passage_input(text, channel, headings, version)).ids)
                > embedding.MODEL_LIMIT)

    def _embedding_inputs(self, span, model, version, watchdog, segment_key):
        unit = span.revision
        unit_lease = self._lease(unit)
        watchdog.hold(unit_lease)
        fields = self._fields(unit, lambda: unit_lease.use(self.clock))
        original = fields["revision"]
        source_lease = unit_lease if original == unit else self._lease(original)
        watchdog.hold(unit_lease, source_lease, segment_key())
        raw = lexical.payload(self.store, self.tenant, fields["payload"], source_lease, self.clock)
        channel = fields.get("channel")

        def check():
            nonlocal unit_lease, source_lease
            unit_lease.use(self.clock)
            source_lease.use(self.clock)
            if min(unit_lease.deadline, source_lease.deadline) - self.clock() < 15:
                unit_lease = self._lease(unit)
                source_lease = unit_lease if original == unit else self._lease(original)
            watchdog.hold(unit_lease, source_lease, segment_key())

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


def _serve_lane(cfg, lane, stop=None, model=None, hook=None):
    store = None
    try:
        places = credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)
        store = ObjectStore(cfg.objects)
        while True:
            success, worked = True, False
            try:
                with IndexClient(cfg.socket, places) as client:
                    worker = Worker(cfg.tenant, cfg.worker_conninfo(), store, client,
                                    admit_staging=True, model=model, hook=hook)
                    response = client.call("index_schedule", lane=lane)
                    for job in response["work"]:
                        try:
                            worked |= worker.run_scheduled(**job, lane=lane) is not None
                        except UpmsError as error:
                            if error.fields.get("reason") != "index_not_due":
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
        hook = None
        if armed := os.environ.get("UPMS_TEST_FAILPOINTS"):
            from .delivery import Failpoints

            hook = Failpoints.parse(armed, log=lambda name: print(f"upms-worker: failpoint {name}",
                                                                file=sys.stderr, flush=True)).hit
        if args.once:
            # The ordinary lane leaves the oldest entry for the sweep.
            results = [_serve_lane(cfg, lane, model=model, hook=hook) for lane in ("ordinary", "sweep")]
            return int(not all(results))
        stop = Event()
        runners = [Thread(target=_serve_lane, args=(cfg, lane, stop, model, hook), daemon=True)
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
