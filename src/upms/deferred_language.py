"""Restore-reviewed language detection on existing citation spans."""
from bisect import bisect_right
from contextlib import closing
from contextvars import copy_context
from dataclasses import dataclass
from itertools import accumulate
import threading
import time

from psycopg.types.json import Jsonb

from . import capture, checkpoint, crypto, index_jobs, lang, language_worker, lexical, purge, reads, release
from .errors import UpmsError
from .ids import new_id


# One step takes the next due spans up to these bounds, and always at least one. It stops early enough
# to publish what is finished within the 60 s of the step's attempt, which begin before its process does.
STEP_SPANS, STEP_BYTES, STEP_MARGIN = 512, 64 << 10, 5
# Each failure of a span doubles its wait, from at least 30 s up to an hour. Only a text whose loss is shown
# stops trying, until ``upms rebuild --tier E1`` (F-B14-04).
RETRY_CAP = 3600
# How long a step waits for its file, and how many reads that did not return may be left behind (F-B19-03).
READ_SECONDS, STALLED_READS = 30, 8
_stalled = {}                                       # payload reference -> thread; only the one lane uses it

# Its record is neither superseded nor deleted.
_LIVE = """NOT EXISTS (SELECT 1 FROM canonical.inactive_revision i
                  WHERE (i.tenant_id,i.revision_id) = (r.tenant_id,r.revision_id))
  AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t
                  WHERE t.tenant_id=r.tenant_id AND t.logical_or_revision_id IN (r.revision_id,r.logical_id))"""

_NOTE = """
SELECT r.revision_id, r.home_scope, r.owner, r.source_classes, e.payload_ref,
       q.reviewed_language_binding, q.revision_no, c.revision_no, r.restriction_tags
FROM canonical.record r
JOIN canonical.event e USING (tenant_id, revision_id)
JOIN canonical.scope s ON s.tenant_id = r.tenant_id AND s.scope_id = r.home_scope
JOIN canonical.scope_config c ON (c.tenant_id,c.scope_id,c.revision_no) =
                                 (s.tenant_id,s.scope_id,s.config_revision)
JOIN LATERAL (
    SELECT reviewed_language_binding, revision_no
    FROM canonical.scope_config WHERE scope_id = s.scope_id AND restore_ref IS NOT NULL
    ORDER BY revision_no DESC LIMIT 1
) q ON true
"""

# Every attempt committed its manifest before it began, so one that never ended counts too.
_ATTEMPTS = """LEFT JOIN (
    SELECT m.input_revisions->0->>'revision_id' AS revision_id, max(m.commit_position) AS last
    FROM canonical.input_manifest m WHERE m.tenant_id=%s AND m.processor_identity=%s GROUP BY 1
) attempt ON attempt.revision_id = r.revision_id
"""

_DUE = f"""WHERE r.tenant_id = %s AND s.containment IS NULL AND NOT r.home_scope = ANY(%s) AND c.eligible_processors ? %s
  AND q.reviewed_language_binding = %s
  AND {_LIVE}
  AND EXISTS (SELECT 1 FROM canonical.open_span x WHERE x.revision_id=r.revision_id AND x.tenant_id=r.tenant_id
              AND x.language_deferred IS NOT NULL AND {checkpoint.retrieval_span("x")}
              AND (x.language_retry_at IS NULL OR x.language_retry_at <= statement_timestamp()))
"""

_PENDING = _NOTE + _DUE

_UNRECORDED = """
AND (cardinality(r.restriction_tags) = 0 OR NOT EXISTS (
  SELECT 1 FROM canonical.input_manifest m
  WHERE m.tenant_id=r.tenant_id AND m.processor_identity=%s
    AND m.input_coverage ? 'excluded'
    AND m.input_coverage->'excluded' @> jsonb_build_array(jsonb_build_object(
      'revision_id', r.revision_id, 'reason', 'processor_ineligible'))))
"""


@dataclass(frozen=True)
class Job:
    target: tuple
    spans: list
    manifest: str
    started: object


def _pending(conn, committer, binding, revision):
    return conn.execute(_PENDING + " AND cardinality(r.restriction_tags) = 0 AND r.revision_id=%s",
                        (committer.tenant_id, list(committer.contained), capture.LANGUAGE_PROCESSOR, Jsonb(binding),
                         revision)).fetchone()


def _candidate(conn, committer, binding, revision=None, *, excluded_only=False):
    """The note whose last turn is the longest ago; its commit counts as its first. Every due note gets its turn,
    however many others keep failing or arrive (F-B19-03, F-B23-03). Both positions come from ``_begin``."""
    args = (committer.tenant_id, list(committer.contained), capture.LANGUAGE_PROCESSOR, Jsonb(binding), capture.LANGUAGE_PROCESSOR)
    if revision is None:
        return conn.execute(_NOTE + _ATTEMPTS + _DUE + _UNRECORDED
                            + (" AND cardinality(r.restriction_tags) > 0" if excluded_only else "")
                            + " ORDER BY coalesce(attempt.last, r.commit_position), r.revision_id LIMIT 1",
                            (committer.tenant_id, capture.LANGUAGE_PROCESSOR, *args)).fetchone()
    return conn.execute(_PENDING + _UNRECORDED + " AND r.revision_id=%s", (*args, revision)).fetchone()


def _spans(conn, tenant, revision):
    """The spans of the next step."""
    due = conn.execute(
        "SELECT x.span_no, x.byte_start, x.byte_end, x.analysis_generation FROM canonical.open_span x"
        f" WHERE x.tenant_id=%s AND x.revision_id=%s AND x.language_deferred IS NOT NULL AND {checkpoint.retrieval_span('x')}"
        " AND (x.language_retry_at IS NULL OR x.language_retry_at <= statement_timestamp())"
        " ORDER BY x.span_no LIMIT %s", (tenant, revision, STEP_SPANS)).fetchall()
    total = list(accumulate(end - start for _, start, end, _ in due))
    return due[:max(1, bisect_right(total, STEP_BYTES))]


def _unchanged(conn, tenant, revision, spans):
    numbers = [no for no, _, _, _ in spans]
    return conn.execute(
        "SELECT x.span_no, x.byte_start, x.byte_end, x.analysis_generation FROM canonical.open_span x"
        " WHERE x.tenant_id=%s AND x.revision_id=%s AND x.span_no=ANY(%s) AND x.language_deferred IS NOT NULL"
        " ORDER BY x.span_no", (tenant, revision, numbers)).fetchall() == spans


def _current(conn, committer, binding, job):
    # Not the scope's barrier epoch: barriers on other notes would discard every step (F-B10-04). One that
    # concerns this note changes its restrictions, its tombstone or activity, its policy, or a span's generation.
    revision = job.target[0]
    if (_pending(conn, committer, binding, revision) != job.target
            or not _unchanged(conn, committer.tenant_id, revision, job.spans)):
        raise UpmsError("revision_conflict", reason="deferred_language")


def _record(txn, job, outcome):
    revision, scope, owner, classes, *_ = job.target
    identity = new_id()
    txn.insert("record", {"revision_id": identity, "logical_id": identity, "kind": "processing",
                          "home_scope": scope, "owner": owner, "schema_version": 1,
                          "source_classes": sorted({"M", *classes}), "restriction_tags": job.target[-1]})
    txn.insert("processing", {"revision_id": identity, "processing_kind": "language_tags", "invoker": "indexer",
                              "input_manifest_ref": job.manifest, "program_version": job.target[5]["version"],
                              "configuration_ref": capture.LANGUAGE_PROCESSOR, "outcome": outcome,
                              "started_at": job.started,
                              **({"completed_at": txn.committed_at} if outcome != "uncertain" else {}),
                              **({"output_ref": revision} if outcome in ("completed", "partial") else {})})


def _tag(pieces):
    # Citation boundaries are already committed. A mixed result keeps the
    # language-neutral analysis for that span, as for a rendering's one span.
    tags = {(part.language, part.script) for part in pieces}
    confidence = [part.confidence for part in pieces if part.confidence is not None]
    if len(tags) != 1:
        return "und", "Zyyy", None
    language, script = tags.pop()
    return language, script, round(min(confidence), 3) if confidence else None


def _fetch(store, ref):
    """The sealed text; ``not_published`` while its staged copy still waits for the rename."""
    try:
        return lexical.fetch(store, ref)
    except UpmsError as error:
        if error.fields.get("reason") != "payload_integrity":
            raise
    with lexical._typed():
        unit, digest, run = capture.parse_payload_ref(ref)
        if store.find_staged(run, unit, digest) is not None:
            raise UpmsError("payload_unavailable", reason="not_published")
    return lexical.fetch(store, ref)                        # the rename may have come between the two looks


def _reads_that_hang():
    return sum(thread.is_alive() for thread in list(_stalled.values()))


def _sealed(store, ref):
    """The sealed text, read in a thread of its own: a stalled disk must not keep the lane from the other notes. A
    read that does not return keeps its thread, and until it ends its text is not asked for again. The lane publishes
    no file: a repeat of the save or the next start does, and until then the text is not lost (F-B26-03)."""
    for other in [other for other, thread in _stalled.items() if not thread.is_alive()]:
        del _stalled[other]
    if ref in _stalled or len(_stalled) >= STALLED_READS:
        raise UpmsError("payload_unavailable", reason="payload_io")
    answer = []

    def read():
        try:
            answer.append((_fetch(store, ref), None))
        except Exception as error:  # noqa: BLE001: raised in the lane
            answer.append((None, error))

    thread = threading.Thread(target=copy_context().run, args=(read,), daemon=True)
    thread.start()
    thread.join(READ_SECONDS)
    if not answer:
        _stalled[ref] = thread
        raise UpmsError("payload_unavailable", reason="payload_io")
    sealed, error = answer[0]
    if error is not None:
        raise error
    return sealed


def _outputs(jobs, binding, job):
    """``(the tags of the step's spans, None, True)``, or ``(None, reason, whether the text was opened)``.

    The sealed text is read, the identifier's process is ready and the connection is closed before ``key`` unwraps
    the key. Neither key nor text then waits for a file or the database (D4 §9.6; F-B14-02, F-B17-01, F-B19-02)."""
    opened = False

    def key():
        with closing(reads.read_snapshot(jobs.committer.conninfo)) as conn:
            _current(conn, jobs.committer, binding, job)
            row = index_jobs._key_row(conn, jobs.tenant, "unit_data", job.target[0])
        return jobs._lease(row, job.target[0])

    def texts():
        nonlocal opened
        raw = lexical.open_payload(sealed, jobs.tenant, job.target[4], key, jobs.clock)
        opened = True
        crypto.check_read(job.target[0])
        return [raw[start:end].decode("utf-8") for _, start, end, _ in job.spans]

    try:
        sealed = _sealed(jobs.store, job.target[4])
        # call_each reaps the receiving process before returning or raising.
        with jobs.committer.reading((job.target[1],)) as reader:
            attempt = reader.attempt
            attempt.check()
            deadline = crypto.KeyCache.expires_at(attempt.started) - STEP_MARGIN
            answers = language_worker.call_each(texts, deadline=deadline)
            attempt.check()                     # the end of the process was a wait too
            return [_tag(pieces) for pieces in answers], None, True
    except UpmsError as error:
        if error.code not in ("payload_unavailable", "processing_deferred"):
            raise
        return None, error.fields.get("reason", error.code), opened


def _failures(conn, tenant, binding, job):
    """How often a step that began with this span has failed under this binding."""
    return conn.execute(
        "SELECT count(*) FROM canonical.processing p JOIN canonical.input_manifest m"
        " ON (m.tenant_id, m.manifest_id) = (p.tenant_id, p.input_manifest_ref)"
        " WHERE p.tenant_id=%s AND p.processing_kind='language_tags' AND p.outcome='failed'"
        " AND m.processor_identity=%s AND m.versions=%s AND m.input_revisions @> %s"
        " AND m.input_coverage->'spans'->0->>0 = %s",
        (tenant, capture.LANGUAGE_PROCESSOR, Jsonb(binding), Jsonb([{"revision_id": job.target[0]}]),
         str(job.spans[0][0]))).fetchone()[0]


def waiting(conn, tenant):
    """For the owner: how many spans wait for their language, and how many of them, in how many notes, have stopped;
    and, while reads hang, how many. At the limit no text is read until one of them ends or ``upmsd`` starts again."""
    spans, stopped, notes = conn.execute(
        "SELECT count(*), count(*) FILTER (WHERE x.language_retry_at = 'infinity'),"
        " count(DISTINCT x.revision_id) FILTER (WHERE x.language_retry_at = 'infinity')"
        " FROM canonical.open_span x JOIN canonical.record r USING (tenant_id, revision_id)"
        f" WHERE x.tenant_id=%s AND x.language_deferred IS NOT NULL AND {_LIVE} AND {checkpoint.retrieval_span('x')}",
        (tenant,)).fetchone()
    hanging = _reads_that_hang()
    return {"spans": spans, "stopped_spans": stopped, "stopped_notes": notes,
            **({"stalled_reads": hanging, "stalled_reads_limit": STALLED_READS} if hanging else {})}


def run_once(jobs, processing, hook):
    """Run one reviewed input through manifest, detection, and the generation fence."""
    committer, tenant = jobs.committer, jobs.tenant
    # Then no text is read, no note is charged with a failure, and all go on as soon as a read ends (F-B29-04). A
    # note that the identifier may not process needs no read: its exclusion is recorded meanwhile (F-B33-06).
    full = _reads_that_hang() >= STALLED_READS
    with reads.read_snapshot(committer.conninfo) as conn:
        if not conn.execute(
                "SELECT 1 FROM canonical.open_span x WHERE x.tenant_id=%s AND x.language_deferred IS NOT NULL"
                " AND (x.language_retry_at IS NULL OR x.language_retry_at <= statement_timestamp())"
                " AND EXISTS (SELECT 1 FROM canonical.scope_config c WHERE c.tenant_id=x.tenant_id"
                " AND c.reviewed_language_binding IS NOT NULL) LIMIT 1",
                (tenant,)).fetchone():
            return False
        binding = lang.binding()
        target = _candidate(conn, committer, binding, excluded_only=full)
    if target is None:
        return False
    processing.enter("ordinary", reserve=True)
    started = time.monotonic()
    try:
        revision, scope, _, classes, _, _, review, policy, tags = target

        def begin(txn):
            committer.require_local(txn.conn, scope=scope)
            purge.admission(txn.conn, tenant)
            if committer.disk is not None:
                committer.disk.require()
            if _candidate(txn.conn, committer, binding, revision) != target:
                return None
            # A tagged candidate has its own terminal, input-free manifest. The same
            # transaction checks for earlier manifests, including those in restored cuts.
            spans = [] if tags else _spans(txn.conn, tenant, revision)
            inputs = [] if tags else [{"revision_id": revision, "source_classes": classes, "restriction_tags": []}]
            coverage = ({"excluded": [{"revision_id": revision, "reason": "processor_ineligible"}]} if tags
                        else {"spans": [[n, generation] for n, _, _, generation in spans], "excluded": []})
            manifest = new_id()
            txn.insert("input_manifest", {"manifest_id": manifest, "processor_identity": capture.LANGUAGE_PROCESSOR,
                                          "versions": binding, "snapshot_position": txn.position - 1,
                                          "policy_refs": [{"scope_config": scope, "revision_no": policy,
                                                           "review_revision": review}],
                                          "input_revisions": inputs, "input_coverage": coverage})
            job = Job(target, spans, manifest, txn.committed_at)
            _record(txn, job, "cancelled" if tags else "uncertain")
            return job

        job = committer.internal(begin)
        if job is None:
            return False
        if tags:
            return True
        hook("language.after_manifest")
        outputs, reason, opened = _outputs(jobs, binding, job)

        def give_up(reason, opened):
            with reads.read_snapshot(committer.conninfo) as conn:
                failures = _failures(conn, tenant, binding, job)
            # An invalid object, a missing one without a staged copy, or a key that the KMS no longer has or that
            # does not open (F-B33-05) is terminal. Another failure is tried again without end. The whole note waits
            # (F-B17-03), and longer each time, so that few steps go to notes that keep failing. The identifier takes
            # the spans in order: once the text was open, only the first one is known to have failed, and the later
            # ones wait the shortest time.
            stop = reason in ("payload_integrity", "key")
            wait = min(RETRY_CAP, max(30, 4 * (time.monotonic() - started)))
            longer = min(RETRY_CAP, wait * 2 ** min(failures, 7))

            def failed(txn):
                _current(txn.conn, committer, binding, job)
                txn.conn.execute(
                    "UPDATE canonical.span SET language_retry_at=greatest(language_retry_at, CASE WHEN NOT %s"
                    " THEN statement_timestamp()+make_interval(secs => CASE WHEN %s AND span_no <> %s THEN %s ELSE %s END)"
                    " ELSE 'infinity'::timestamptz END)"
                    " WHERE tenant_id=%s AND revision_id=%s AND language_deferred IS NOT NULL",
                    (stop, opened, job.spans[0][0], wait, longer, tenant, revision))
                _record(txn, job, "failed")

            committer.internal(failed, apart=True)
            return True

        if outputs is None:
            return give_up(reason, opened)
        hook("language.before_publish")

        def publish(txn):
            _current(txn.conn, committer, binding, job)
            purge.admission(txn.conn, tenant)
            with txn.conn.cursor() as cursor:
                cursor.executemany(
                    "UPDATE canonical.span SET language=%s, script=%s, language_confidence=%s,"
                    " analysis_generation=analysis_generation+1, language_deferred=NULL, language_retry_at=NULL"
                    " WHERE tenant_id=%s AND revision_id=%s AND span_no=%s AND analysis_generation=%s"
                    " AND NOT language_corrected",
                    [(*output, tenant, revision, no, generation)
                     for (no, _, _, generation), output in zip(job.spans, outputs)])
            _record(txn, job, "completed" if len(outputs) == len(job.spans) else "partial")
            txn.advance_epoch(scope)
            return release.fence(txn, [scope]).cutoff

        try:
            cutoff = committer.internal(publish)
        except crypto.LeaseEnded as late:
            return give_up(late.fields["reason"], True)
        release.wait_for_senders(committer, cutoff)
        return True
    finally:
        processing.leave("ordinary", time.monotonic() - started)
