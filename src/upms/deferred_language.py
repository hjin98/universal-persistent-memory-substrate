"""Restore-reviewed language detection on existing citation spans."""
from dataclasses import dataclass
import time

from psycopg.types.json import Jsonb

from . import capture, lang, lexical, purge, reads, release
from .errors import UpmsError
from .ids import new_id


_PENDING = """
SELECT r.revision_id, r.home_scope, r.owner, r.source_classes, e.payload_ref,
       q.reviewed_language_binding, q.revision_no, c.revision_no, ep.barrier_epoch,
       r.restriction_tags
FROM canonical.record r
JOIN canonical.event e USING (tenant_id, revision_id)
JOIN canonical.scope s ON s.tenant_id = r.tenant_id AND s.scope_id = r.home_scope
JOIN canonical.scope_config c ON (c.tenant_id,c.scope_id,c.revision_no) =
                                 (s.tenant_id,s.scope_id,s.config_revision)
JOIN canonical.epoch ep ON (ep.tenant_id,ep.scope_id) = (s.tenant_id,s.scope_id)
JOIN LATERAL (
    SELECT reviewed_language_binding, revision_no
    FROM canonical.scope_config WHERE scope_id = s.scope_id AND restore_ref IS NOT NULL
    ORDER BY revision_no DESC LIMIT 1
) q ON true
WHERE r.tenant_id = %s AND s.containment IS NULL AND c.eligible_processors ? %s
  AND q.reviewed_language_binding = %s
  AND NOT EXISTS (SELECT 1 FROM canonical.inactive_revision i
                  WHERE (i.tenant_id,i.revision_id) = (r.tenant_id,r.revision_id))
  AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t
                  WHERE t.tenant_id=r.tenant_id AND t.logical_or_revision_id IN (r.revision_id,r.logical_id))
  AND EXISTS (SELECT 1 FROM canonical.span x WHERE x.revision_id=r.revision_id AND x.tenant_id=r.tenant_id
              AND x.language_deferred IS NOT NULL
              AND (x.language_retry_at IS NULL OR x.language_retry_at <= statement_timestamp()))
"""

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


def _pending(conn, tenant, binding, revision=None):
    eligible = _PENDING + " AND cardinality(r.restriction_tags) = 0"
    bindings = (tenant, capture.LANGUAGE_PROCESSOR, Jsonb(binding))
    if revision is None:
        return conn.execute(eligible + " ORDER BY r.commit_position, r.revision_id LIMIT 1", bindings).fetchone()
    return conn.execute(eligible + " AND r.revision_id=%s", (*bindings, revision)).fetchone()


def _candidate(conn, tenant, binding, revision=None):
    args = (tenant, capture.LANGUAGE_PROCESSOR, Jsonb(binding), capture.LANGUAGE_PROCESSOR)
    if revision is None:
        return conn.execute(_PENDING + _UNRECORDED + " ORDER BY r.commit_position, r.revision_id LIMIT 1",
                            args).fetchone()
    return conn.execute(_PENDING + _UNRECORDED + " AND r.revision_id=%s", (*args, revision)).fetchone()


def _spans(conn, tenant, revision):
    return list(conn.execute(
        "SELECT x.span_no, x.byte_start, x.byte_end, x.analysis_generation FROM canonical.span x"
        " WHERE x.tenant_id=%s AND x.revision_id=%s AND x.language_deferred IS NOT NULL"
        " AND (x.language_retry_at IS NULL OR x.language_retry_at <= statement_timestamp())"
        " ORDER BY x.span_no", (tenant, revision)))


def _current(conn, tenant, binding, job):
    revision = job.target[0]
    if _pending(conn, tenant, binding, revision) != job.target or _spans(conn, tenant, revision) != job.spans:
        raise UpmsError("revision_conflict", reason="deferred_language")


def _record(txn, job, outcome):
    revision, scope, owner, classes, *_ = job.target
    identity = new_id()
    txn.insert("record", {"revision_id": identity, "logical_id": identity, "kind": "processing",
                          "home_scope": scope, "owner": owner, "schema_version": 1,
                          "source_classes": sorted({"M", *classes}), "restriction_tags": job.target[-1]})
    txn.insert("processing", {"revision_id": identity, "processing_kind": "language_tags", "invoker": "indexer",
                              "input_manifest_ref": job.manifest, "program_version": lang.DETECTOR,
                              "configuration_ref": capture.LANGUAGE_PROCESSOR, "outcome": outcome,
                              "started_at": job.started,
                              **({"completed_at": txn.committed_at} if outcome != "uncertain" else {}),
                              **({"output_ref": revision} if outcome == "completed" else {})})


def _tag(raw):
    # Citation boundaries are already committed. A mixed result keeps the
    # language-neutral analysis for that span, as for a rendering's one span.
    pieces = lang.tag(raw.decode("utf-8"))
    tags = {(part.language, part.script) for part in pieces}
    confidence = [part.confidence for part in pieces if part.confidence is not None]
    if len(tags) != 1:
        return "und", "Zyyy", None
    language, script = tags.pop()
    return language, script, round(min(confidence), 3) if confidence else None


def run_once(jobs, processing, hook):
    """Run one reviewed input through manifest, detection, and the generation fence."""
    committer, tenant = jobs.committer, jobs.tenant
    with reads.read_snapshot(committer.conninfo) as conn:
        if not conn.execute(
                "SELECT 1 FROM canonical.span x WHERE x.tenant_id=%s AND x.language_deferred IS NOT NULL"
                " AND (x.language_retry_at IS NULL OR x.language_retry_at <= statement_timestamp())"
                " AND EXISTS (SELECT 1 FROM canonical.scope_config c WHERE c.tenant_id=x.tenant_id"
                " AND c.reviewed_language_binding IS NOT NULL) LIMIT 1",
                (tenant,)).fetchone():
            return False
        binding = lang.binding()
        target = _candidate(conn, tenant, binding)
    if target is None:
        return False
    processing.enter("ordinary")
    started = time.monotonic()
    try:
        revision, scope, _, classes, payload, _, review, policy, _, tags = target

        def begin(txn):
            committer.require_local(txn.conn, scope=scope)
            committer.check_open(scope)
            purge.admission(txn.conn, tenant)
            if committer.disk is not None:
                committer.disk.require()
            if _candidate(txn.conn, tenant, binding, revision) != target:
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
        try:
            with reads.read_snapshot(committer.conninfo) as conn:
                _current(conn, tenant, binding, job)
                lease = jobs.unit_key(conn, revision)
                try:
                    raw = lexical.payload(jobs.store, tenant, payload, lease, jobs.clock)
                except UpmsError as error:
                    if error.fields.get("reason") != "payload_integrity":
                        raise
                    # A committed redaction can still have its staged object.
                    try:
                        capture.ensure_published(committer, jobs.store, revision)
                    except OSError:
                        raise UpmsError("payload_unavailable", reason="payload_io") from None
                    raw = lexical.payload(jobs.store, tenant, payload, lease, jobs.clock)
            outputs = [_tag(raw[start:end]) for _, start, end, _ in job.spans]
            lease.use(jobs.clock)
        except UpmsError as error:
            if error.code != "payload_unavailable":
                raise

            # A missing or invalid object is terminal after checking committed staging.
            payload_lost = error.fields.get("reason") in {"not_published", "integrity", "payload_integrity"}

            def failed(txn):
                _current(txn.conn, tenant, binding, job)
                txn.conn.execute(
                    "UPDATE canonical.span SET language_retry_at=CASE WHEN NOT %s"
                    " THEN statement_timestamp()+interval '30 seconds' ELSE 'infinity'::timestamptz END"
                    " WHERE tenant_id=%s AND revision_id=%s AND span_no=ANY(%s)",
                    (payload_lost, tenant, revision, [no for no, _, _, _ in job.spans]))
                _record(txn, job, "failed")

            committer.internal(failed)
            return True
        hook("language.before_publish")

        def publish(txn):
            _current(txn.conn, tenant, binding, job)
            purge.admission(txn.conn, tenant)
            for (no, _, _, generation), (language, script, confidence) in zip(job.spans, outputs, strict=True):
                txn.conn.execute(
                    "UPDATE canonical.span SET language=%s, script=%s, language_confidence=%s,"
                    " analysis_generation=analysis_generation+1, language_deferred=NULL, language_retry_at=NULL"
                    " WHERE tenant_id=%s AND revision_id=%s AND span_no=%s AND analysis_generation=%s"
                    " AND NOT language_corrected",
                    (language, script, confidence, tenant, revision, no, generation))
            _record(txn, job, "completed")
            txn.advance_epoch(scope)
            return release.fence(txn, [scope]).cutoff

        cutoff = committer.internal(publish)
        release.wait_for_senders(committer, cutoff)
        return True
    finally:
        processing.leave("ordinary", time.monotonic() - started)
