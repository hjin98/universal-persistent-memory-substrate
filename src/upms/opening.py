"""Durable span plans and the publication position for long redactions (D4 §12.5)."""
from __future__ import annotations

from bisect import bisect_right
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
import json
import os
import threading
import time
import zlib

import psycopg

from . import crypto, lexical
from .errors import UpmsError

LIMIT = 4000
FORMAT = b"\x01"
FIELDS = ("span_no", "byte_start", "byte_end", "source_class", "language", "script",
          "language_confidence", "notation", "origin_ref", "language_deferred",
          "language_corrected", "language_detection", "analysis_generation")
COLUMNS = ", ".join("language_confidence::text" if field == "language_confidence" else field for field in FIELDS)
REMOVED = """
 EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id=r.tenant_id
         AND t.logical_or_revision_id IN (r.revision_id, r.logical_id))
"""
LIVE = f"NOT ({REMOVED})"


class Turns:
    """Alternate queued capture and opening commits, below the barrier lane."""

    def __init__(self):
        self.changed = threading.Condition()
        self.pending = {"capture": 0, "opening": 0}
        self.active = self.last = None

    @contextmanager
    def __call__(self, kind):
        other = "capture" if kind == "opening" else "opening"
        with self.changed:
            self.pending[kind] += 1
            try:
                self.changed.wait_for(lambda: self.active is None
                                      and (self.last != kind or not self.pending[other]))
                self.active = kind
            finally:
                self.pending[kind] -= 1
        try:
            yield
        finally:
            with self.changed:
                self.last, self.active = kind, None
                self.changed.notify_all()


def state(conn, tenant, revision, position=None, *, expected=False):
    """Opening state visible in this snapshot. Call only after the record is authorized."""
    row = conn.execute(
        f"SELECT o.commit_position, o.committed_at, o.opened_position, o.reason, {REMOVED}"
        " FROM canonical.record r LEFT JOIN canonical.opening o USING (tenant_id, revision_id)"
        " WHERE r.tenant_id=%s AND r.revision_id=%s", (tenant, revision)).fetchone()
    if row is None:
        return None
    first, saved, opened, reason, removed = row
    if removed:
        return {"state": "removed"} if expected or first is not None else None
    if first is None or position is not None and first > position:
        return None
    if opened is not None and (position is None or opened <= position):
        return {"state": "open"}
    if opened is not None:
        reason = "queued"
    age = max(0, int((datetime.now(timezone.utc) - saved).total_seconds()))
    return {"state": "waiting", "age_seconds": age, "reason": reason}


def waiting(status):
    return status is not None and status["state"] == "waiting"


def unavailable(revision):
    error = UpmsError("payload_unavailable", reason="opening")
    error._opening_ref = revision
    return error


def pack(rows):
    return FORMAT + zlib.compress(json.dumps(rows, separators=(",", ":")).encode(), level=1)


def unpack(plan):
    try:
        if not plan.startswith(FORMAT):
            raise ValueError
        packed = zlib.decompressobj()
        rows = json.loads(packed.decompress(plan[len(FORMAT):]))
        if not packed.eof or packed.unused_data or not isinstance(rows, list):
            raise ValueError
        if any(not isinstance(row, list) or len(row) != len(FIELDS) for row in rows):
            raise ValueError
        return [tuple(row) for row in rows]
    except (TypeError, AttributeError, ValueError, zlib.error):
        raise UpmsError("payload_unavailable", reason="check_failed") from None


def span_rows(conn, tenant, revision, start=0, stop=2**31):
    """Read the physical rows for verification while a replacement is still hidden."""
    return conn.execute(
        f"SELECT {COLUMNS} FROM canonical.span"
        " WHERE tenant_id=%s AND revision_id=%s AND span_no >= %s AND span_no < %s ORDER BY span_no",
        (tenant, revision, start, stop)).fetchall()


def _waiting_rows(conn, tenant, revision):
    row = conn.execute(
        "SELECT span_plan FROM canonical.opening WHERE tenant_id=%s AND revision_id=%s AND opened_position IS NULL",
        (tenant, revision)).fetchone()
    return unpack(row[0]) if row else None


def source_rows(conn, tenant, revision):
    waiting = _waiting_rows(conn, tenant, revision)
    if waiting is not None:
        return waiting, True
    rows = conn.execute(f"SELECT {COLUMNS} FROM canonical.open_span WHERE tenant_id=%s AND revision_id=%s"
                        " ORDER BY span_no", (tenant, revision)).fetchall()
    return rows, False


def _mapped(source, number, start, end, origin):
    return (number, start, end, *source[3:8], origin, *source[9:])


def project(conn, tenant, revision, text, offsets):
    """Map the source spans. Inline replacements already checked the text in retain()."""
    source, was_waiting = source_rows(conn, tenant, revision)
    ends = [old + end - start for start, end, old in offsets]
    rows, cursor, size = [], 0, len(text) if text is not None else (offsets[-1][1] if offsets else 0)
    origin_prefix = revision + ":"

    def keep(old_row, lo, hi, shift):
        nonlocal cursor
        number = len(rows)
        origin = origin_prefix + str(old_row[0])
        row = _mapped(old_row, number, lo + shift, hi + shift, origin)
        end = row[2]
        if (row[0] != number or row[1] != cursor or not cursor < end <= size
                or row[1] - shift != lo or end - shift != hi or row[8] != origin
                or row[3:8] != old_row[3:8] or row[9:] != old_row[9:]
                or text is not None and end < size and text[end] & 192 == 128):
            raise UpmsError("payload_unavailable", reason="check_failed")
        cursor = end
        rows.append(row)

    if len(offsets) == 1:               # the common case does not search for an interval per span
        new, _, old = offsets[0]
        last = ends[0]
        for row in source:
            a, b = row[1], row[2]
            if b > old and a < last:
                keep(row, max(a, old), min(b, last), new - old)
    else:
        for row in source:
            a, b = row[1], row[2]
            for i in range(bisect_right(ends, a), len(offsets)):
                new, _, old = offsets[i]
                if old >= b:
                    break
                keep(row, max(a, old), min(b, ends[i]), new - old)
    if cursor != size:
        raise UpmsError("payload_unavailable", reason="check_failed")
    return rows, was_waiting


def refresh(conn, tenant, revision, rows):
    """Patch immutable origin/range mappings with the current mutable span metadata."""
    source = _waiting_rows(conn, tenant, revision)
    if source is None:
        source = conn.execute(
            f"SELECT {COLUMNS} FROM canonical.open_span WHERE tenant_id=%s AND revision_id=%s AND analysis_generation>0",
            (tenant, revision))
    changed = {row[0]: row for row in source if row[-1] > 0}
    if not changed:
        return rows
    patched = rows
    for i, row in enumerate(rows):
        current = changed.get(int(row[8].rsplit(":", 1)[1]))
        if current is not None and current[-1] != row[-1]:
            if patched is rows:
                patched = rows.copy()
            patched[i] = _mapped(current, *row[:3], row[8])
    return patched


def check(rows, text):
    cursor, size = 0, len(text)
    for index, (number, start, end, *_) in enumerate(rows):
        if not (number == index and start == cursor < end <= size
                and (end == size or text[end] & 192 != 128)):
            raise UpmsError("payload_unavailable", reason="check_failed")
        cursor = end
    if cursor != size:
        raise UpmsError("payload_unavailable", reason="check_failed")


def insert(txn, revision, rows):
    txn.insert_all("span", [dict(zip(FIELDS, row), revision_id=revision) for row in rows])


def replay_tag(txn, revision, tag):
    row = txn.conn.execute(
        "SELECT span_plan FROM canonical.opening WHERE tenant_id=%s AND revision_id=%s AND opened_position IS NULL",
        (txn.tenant_id, revision)).fetchone()
    if row is None:
        return
    rows = unpack(row[0])
    number, generation = tag["span"], tag["generation"]
    if not 0 <= number < len(rows):
        raise UpmsError("payload_unavailable", reason="check_failed")
    if rows[number][-1] < generation:
        updated = dict(zip(FIELDS, rows[number]))
        if updated["language_detection"] is None:
            updated["language_detection"] = {"tag": updated["language"], "script": updated["script"],
                                             "confidence": updated["language_confidence"]}
        updated.update(language=tag["tag"], script=tag.get("script") or updated["script"],
                       language_confidence=None, language_deferred=None, language_corrected=True,
                       analysis_generation=generation)
        rows[number] = tuple(updated.values())
        txn.conn.execute("UPDATE canonical.opening SET span_plan=%s WHERE tenant_id=%s AND revision_id=%s",
                         (pack(rows), txn.tenant_id, revision))


def _row(conn, tenant, revision):
    return conn.execute(
        "SELECT o.span_plan, r.home_scope, e.payload_ref, o.reason"
        " FROM canonical.opening o JOIN canonical.record r USING (tenant_id, revision_id)"
        " JOIN canonical.event e USING (tenant_id, revision_id)"
        f" WHERE o.tenant_id=%s AND o.revision_id=%s AND o.opened_position IS NULL AND {LIVE}",
        (tenant, revision)).fetchone()


def _pending(conn, tenant, after):
    return conn.execute(
        "SELECT o.commit_position, o.revision_id, r.home_scope, o.reason, o.xmin, e.barrier_epoch"
        " FROM canonical.opening o"
        " JOIN canonical.record r USING (tenant_id, revision_id)"
        " JOIN canonical.epoch e ON (e.tenant_id,e.scope_id)=(r.tenant_id,r.home_scope)"
        f" WHERE o.tenant_id=%s AND o.opened_position IS NULL AND {LIVE}"
        " ORDER BY (o.commit_position <= %s), o.commit_position", (tenant, after)).fetchall()


def poll(inst, processing, retries, after):
    """Select a due note before claiming the capture lane. Changes bypass its retry delay."""
    from . import reads

    committer = inst.committer
    with reads.read_snapshot(committer.conninfo) as conn:
        pending = _pending(conn, committer.tenant_id, after)
    for revision in retries.keys() - {row[1] for row in pending}:
        del retries[revision]
    if committer.barrier_pending():
        return after, False
    # A stream of new replacements must not prevent the rotation from reaching a due retry.
    for position, revision, scope, reason, version, epoch in sorted(
            pending, key=lambda row: retries[row[1]][2] if row[1] in retries else float("inf")):
        cause = (reason, version, epoch, scope in committer.contained)
        if reason == "disk_reserve" and committer.disk is not None:
            cause += (committer.disk.status()["state"],)
        if reason == "payload":
            try:
                info = os.stat(os.path.join(inst.store.objects, revision[:2], revision), follow_symlinks=False)
                cause += (info.st_ino, info.st_ctime_ns)
            except OSError as error:
                cause += (error.errno,)
        prior, delay, due = retries.get(revision, (None, 0.25, 0))
        if cause != prior:
            delay, due = 0.25, 0
        if time.monotonic() >= due:
            delay = min(60, delay * 2)
            try:
                with processing.capture(), committer.key_cache.attempt():
                    progressed = step(inst, revision)
            finally:
                retries[revision] = cause, delay, time.monotonic() + delay
            if progressed:
                del retries[revision]
            return position, True
    return after, False


def status(conn, tenant):
    rows = dict(conn.execute(
        "SELECT o.reason, count(*) FROM canonical.opening o JOIN canonical.record r USING (tenant_id, revision_id)"
        f" WHERE o.tenant_id=%s AND o.opened_position IS NULL AND {LIVE} GROUP BY o.reason", (tenant,)))
    return {"waiting": sum(rows.values()), "reasons": rows}


def _progress(conn, tenant, revision):
    return conn.execute("SELECT count(*), coalesce(max(span_no), -1) FROM canonical.span"
                        " WHERE tenant_id=%s AND revision_id=%s", (tenant, revision)).fetchone()


def _check_payload(inst, revision, pending, expected):
    from . import reads
    from .committer import YieldCapture

    committer = inst.committer
    tenant, (_, scope, payload_ref, _) = committer.tenant_id, pending
    with committer.reading((scope,)), reads.read_snapshot(committer.conninfo) as conn:
        if scope in committer.contained or _row(conn, tenant, revision) != pending:
            raise YieldCapture
        sealed = lexical.fetch(inst.store, payload_ref)
        row = conn.execute(
            "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
            " WHERE tenant_id=%s AND subject_ref=%s AND key_kind='unit_data' AND state='live'",
            (tenant, revision)).fetchone()
        if row is None:
            raise UpmsError("payload_unavailable", reason="kms")

        def lease():
            key_id, version, wrapped, wrapper = row
            try:
                key, at = committer.unwrap_with_time(key_id, version, revision, wrapped, wrapper, cache=False)
            except crypto.LeaseEnded:
                raise
            except (UpmsError, OSError):
                raise UpmsError("payload_unavailable", reason="kms") from None
            return lexical.Lease(key, committer.key_cache.expires_at(at))

        lexical.open_copy(lease, committer.key_cache.clock, tenant, revision, "payload", sealed,
                          lambda raw: check(expected, raw))


def step(inst, revision):
    """Run at most one batch or publication; queued barriers take the next turn."""
    from . import reads
    from .committer import YieldCapture

    committer, tenant = inst.committer, inst.committer.tenant_id
    with reads.read_snapshot(committer.conninfo) as conn:
        pending = _row(conn, tenant, revision)
        if pending is None:
            committer.opening_plan = None
            return False
        plan, scope, _, old_reason = pending
        reason = "queued"
        expected, actual, first = (), None, None
        if scope in committer.contained:
            reason = "restore_unresolved"
        else:
            try:
                if committer.disk is not None:
                    committer.disk.require()
                cache = getattr(committer, "opening_plan", None)
                expected = cache[2] if cache is not None and cache[:2] == (revision, plan) else unpack(plan)
                committer.opening_plan = revision, plan, expected
                count, highest = _progress(conn, tenant, revision)
                if old_reason != "check_failed" and count == highest + 1 and count < len(expected):
                    first = count
                else:
                    actual = span_rows(conn, tenant, revision)
                if actual == expected:
                    _check_payload(inst, revision, pending, expected)
            except YieldCapture:
                return False
            except crypto.LeaseEnded:
                reason = "unknown"              # its time ended: neither the key service nor the text is judged
            except UpmsError as error:
                reason = (error.code if error.code == "disk_reserve" else
                          error.fields.get("reason") if error.fields.get("reason") in ("kms", "check_failed") else
                          "payload")

    if reason != "queued" and reason == old_reason:
        return False

    def apply(txn):
        if committer.barrier_pending():
            raise YieldCapture
        if _row(txn.conn, tenant, revision) != pending or (
                scope in committer.contained) != (reason == "restore_unresolved"):
            raise YieldCapture
        current_reason = reason
        if current_reason == "queued" and committer.disk is not None:
            try:
                committer.disk.require()
            except UpmsError:
                current_reason = "disk_reserve"
        if current_reason != "queued":
            txn.conn.execute("UPDATE canonical.opening SET reason=%s WHERE revision_id=%s", (current_reason, revision))
            return False
        if actual == expected:
            if span_rows(txn.conn, tenant, revision) != actual:
                raise YieldCapture
            inst.failpoints.hit("opening.before_open")
            txn.conn.execute(
                "UPDATE canonical.opening SET opened_position=%s, span_plan=NULL WHERE revision_id=%s",
                (txn.position, revision))
            txn.advance_epoch(scope)
            txn.outbox("replacement_opened", [revision])
            committer.opening_plan = None
            return True

        if old_reason not in ("queued", "check_failed"):
            txn.conn.execute("UPDATE canonical.opening SET reason='queued' WHERE revision_id=%s", (revision,))
        if first is not None:
            if _progress(txn.conn, tenant, revision) != (first, first - 1):
                raise YieldCapture
            inst.failpoints.hit("opening.before_batch")
            try:
                with txn.conn.transaction():
                    insert(txn, revision, expected[first:first + LIMIT])
            except psycopg.errors.ExclusionViolation:
                txn.conn.execute("UPDATE canonical.opening SET reason='check_failed' WHERE revision_id=%s", (revision,))
            return True

        # First remove a bounded set of mismatched written rows, including
        # corrupt ranges that could overlap the next insert.
        damaged = [row[0] for row in actual if row[0] >= len(expected) or row != expected[row[0]]][:LIMIT]
        if damaged:
            if span_rows(txn.conn, tenant, revision) != actual:
                raise YieldCapture
            txn.conn.execute("UPDATE canonical.opening SET reason='check_failed' WHERE revision_id=%s", (revision,))
            txn.conn.execute("DELETE FROM canonical.span WHERE tenant_id=%s AND revision_id=%s AND span_no=ANY(%s)",
                             (tenant, revision, damaged))
        else:
            written = {row[0] for row in actual}
            batch = [row for row in expected if row[0] not in written][:LIMIT]
            if span_rows(txn.conn, tenant, revision, batch[0][0], batch[-1][0] + 1) != [
                    row for row in actual if batch[0][0] <= row[0] <= batch[-1][0]]:
                raise YieldCapture
            inst.failpoints.hit("opening.before_batch")
            insert(txn, revision, batch)
        return True

    try:
        with getattr(committer, "opening_turn", nullcontext)("opening"):
            return committer.internal(apply, apart=reason != "queued")      # a failure holds nothing opened
    except (YieldCapture, crypto.LeaseEnded):
        committer.opening_plan = None
        return False
