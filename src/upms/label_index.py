"""Background label embeddings for open coordination keys."""
from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime

from . import embedding
from .errors import UpmsError
from .ids import new_id

_PURPOSE = "label-vector/" + embedding.SERVED.identity + "/" + embedding.PROCESSOR
_KEYS = """
    SELECT k.revision_id, k.scope, r.owner, r.source_classes, r.restriction_tags,
           e.barrier_epoch, cfg.revision_no, k.sealed
    FROM canonical.key_registry_entry k
    JOIN canonical.record r USING (tenant_id, revision_id)
    JOIN canonical.scope s ON (s.tenant_id, s.scope_id) = (k.tenant_id, k.scope)
    JOIN canonical.epoch e ON (e.tenant_id, e.scope_id) = (s.tenant_id, s.scope_id)
    JOIN canonical.scope_config cfg ON (cfg.tenant_id, cfg.scope_id, cfg.revision_no)
                                    = (s.tenant_id, s.scope_id, s.config_revision)
    WHERE k.tenant_id = %s AND k.sealed IS NOT NULL AND r.archive_state = 'active'
      AND s.containment IS NULL AND cfg.eligible_processors ? %s
      AND r.restriction_tags <@ %s::text[]
      AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = k.tenant_id
                       AND t.logical_or_revision_id = k.revision_id)
      AND NOT EXISTS (SELECT 1 FROM canonical.inactive_revision i WHERE i.tenant_id = k.tenant_id
                       AND i.revision_id = k.revision_id)
      AND EXISTS (SELECT 1 FROM canonical.coordination c JOIN canonical.record cr
                   USING (tenant_id, revision_id)
                   WHERE c.tenant_id = k.tenant_id AND c.key_ref = k.key_id AND c.status = 'open'
                   AND cr.archive_state = 'active' AND NOT EXISTS (
                       SELECT 1 FROM canonical.inactive_revision i WHERE i.tenant_id = c.tenant_id
                       AND i.revision_id = c.revision_id) AND NOT EXISTS (
                       SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = c.tenant_id
                       AND t.logical_or_revision_id = c.revision_id))
"""


@dataclass(frozen=True)
class Job:
    revision: str
    scope: str
    owner: str
    classes: list
    tags: list
    barrier: int
    policy: int
    manifest: str
    started: datetime


def _params(tenant):
    return tenant, embedding.PROCESSOR, sorted(embedding.SATISFIED_TAGS)


def _pending(conn, tenant):
    return conn.execute(_KEYS + """
        AND NOT EXISTS (SELECT 1 FROM serving.a_label a WHERE a.tenant_id = k.tenant_id
                        AND a.revision_id = k.revision_id AND a.binding = %s
                        AND (a.sealed IS NOT NULL OR a.retry_after IS NULL
                             OR a.retry_after > clock_timestamp()))
        ORDER BY r.commit_position, k.revision_id LIMIT 1
        """, (*_params(tenant), _PURPOSE))


def _current(conn, tenant, job):
    row = conn.execute(_KEYS + " AND k.revision_id = %s", (*_params(tenant), job.revision)).fetchone()
    if row is None or row[5:7] != (job.barrier, job.policy):
        raise UpmsError("revision_conflict", reason="label_embedding_input")
    return row[-1]


# A permanent refusal for one label revision (F-C10B-R01): recorded once and never
# retried, so one key cannot hold the head of the queue. A missing model is not here:
# it is checked before any manifest is committed.
TERMINAL_REASONS = frozenset({"embedding_input_too_long", "key", "integrity"})
# A runtime failure that may clear (F-I10B3-A02): recorded with a retry time under
# capped exponential backoff, while later labels proceed.
TRANSIENT_REASONS = frozenset({"embedding_inference"})
RETRY_BASE_SECONDS, RETRY_MAX_SECONDS = 30, 3600
# 30 s * 2**7 = 3840 s already exceeds the cap, so the exponent is bounded before
# exponentiation and arithmetic cannot overflow (F-I10B4-A01).
RETRY_MAX_EXPONENT = 7
ATTEMPTS_MAX = 1_000_000


def _record(txn, job, outcome, reason=None):
    revision = new_id()
    txn.insert("record", {"revision_id": revision, "logical_id": revision, "kind": "processing",
                          "home_scope": job.scope, "owner": job.owner, "schema_version": 1,
                          "source_classes": sorted({"M", *job.classes}), "restriction_tags": job.tags})
    txn.insert("processing", {
        "revision_id": revision, "processing_kind": "label_embedding", "invoker": "indexer",
        "input_manifest_ref": job.manifest, "program_version": embedding.SERVED.identity,
        "configuration_ref": embedding.PROCESSOR, "started_at": job.started, "outcome": outcome,
        **({"output_ref": job.revision, "completed_at": txn.committed_at} if outcome == "completed" else {}),
        **({"completed_at": txn.committed_at, "output_coverage": {"reason": reason}} if outcome == "failed" else {})})


def run_once(committer, local_model, processing, hook):
    """Commit one manifest before opening its label, then publish under the same policy and barrier."""
    from .coordination import _open, normalized, reads_snapshot

    tenant = committer.tenant_id
    with reads_snapshot(committer) as conn:
        if _pending(conn, tenant).fetchone() is None:
            return False
    # An unavailable model is refused before any manifest or attempt is committed.
    model = local_model.get()
    processing.enter("ordinary")
    started = time.monotonic()
    try:
        def begin(txn):
            if committer.disk is not None:
                committer.disk.require()
            for revision, scope, owner, classes, tags, barrier, policy, _ in _pending(txn.conn, tenant):
                committer.require_local(txn.conn, scope=scope)
                committer.check_open(scope)
                manifest = new_id()
                txn.insert("input_manifest", {
                    "manifest_id": manifest, "processor_identity": embedding.PROCESSOR,
                    "versions": {"embedding": embedding.SERVED.identity, "model": embedding.MODEL_SHA256,
                                 "tokenizer": embedding.TOKENIZER_SHA256},
                    "input_revisions": [{"revision_id": revision, "source_classes": classes,
                                         "restriction_tags": tags, "fields": ["labels"]}],
                    "policy_refs": [str(policy)], "snapshot_position": txn.position - 1,
                    "input_coverage": {"registry_labels": True},
                })
                job = Job(revision, scope, owner, classes, tags, barrier, policy, manifest, txn.committed_at)
                _record(txn, job, "uncertain")
                return job
            return None

        job = committer.internal(begin)
        if job is None:
            return False
        try:
            with reads_snapshot(committer) as conn:
                sealed = _current(conn, tenant, job)
                labels = _open(conn, committer, job.revision, "registry", sealed)["labels"]
            vectors = {language: model.query(normalized(label)).tobytes().hex()
                       for language, label in labels.items()}
        except UpmsError as error:
            reason = error.fields.get("reason")
            if error.code != "payload_unavailable" or reason not in TERMINAL_REASONS | TRANSIENT_REASONS:
                raise
            transient = reason in TRANSIENT_REASONS

            def refuse(txn):
                _current(txn.conn, tenant, job)
                txn.conn.execute(
                    "INSERT INTO serving.a_label AS a (tenant_id, revision_id, binding, reason, retry_after, attempts)"
                    " VALUES (%s,%s,%s,%s, CASE WHEN %s THEN clock_timestamp() + make_interval(secs => %s) END, 1)"
                    " ON CONFLICT (tenant_id, revision_id, binding) DO UPDATE SET reason = EXCLUDED.reason,"
                    " attempts = least(a.attempts + 1, %s), retry_after = CASE WHEN %s THEN clock_timestamp()"
                    " + make_interval(secs => least(%s, %s * power(2, least(a.attempts, %s)))) END",
                    (tenant, job.revision, _PURPOSE, reason, transient, RETRY_BASE_SECONDS, ATTEMPTS_MAX,
                     transient, RETRY_MAX_SECONDS, RETRY_BASE_SECONDS, RETRY_MAX_EXPONENT))
                _record(txn, job, "failed", reason)

            committer.internal(refuse)
            return True
        hook("processing.after_input_before_outcome")

        def publish(txn):
            _current(txn.conn, tenant, job)
            if committer.disk is not None:
                committer.disk.require()
            # A later success replaces a transient failure's row.
            txn.conn.execute("INSERT INTO serving.a_label (tenant_id, revision_id, binding, sealed)"
                             " VALUES (%s,%s,%s,%s) ON CONFLICT (tenant_id, revision_id, binding) DO UPDATE"
                             " SET sealed = EXCLUDED.sealed, reason = NULL, retry_after = NULL",
                             (tenant, job.revision, _PURPOSE, txn.seal(job.revision, job.scope, _PURPOSE, vectors)))
            _record(txn, job, "completed")

        committer.internal(publish)
        return True
    finally:
        processing.leave("ordinary", time.monotonic() - started)


def permitted(conn, committer, key):
    """Processor eligibility is independent of the caller's read eligibility."""
    row = conn.execute("SELECT restriction_tags FROM canonical.record WHERE tenant_id = %s AND revision_id = %s",
                       (committer.tenant_id, key.revision)).fetchone()
    return (row is not None and set(row[0]) <= embedding.SATISFIED_TAGS
            and embedding.policy(conn, committer.tenant_id, key.scope) is not None)


def load(conn, committer, key):
    """Read derived vectors only after the caller has authorized the corresponding key."""
    import numpy as np
    from .coordination import _open

    if not permitted(conn, committer, key):
        return ()
    row = conn.execute("SELECT sealed FROM serving.a_label WHERE tenant_id = %s AND revision_id = %s"
                       " AND binding = %s", (committer.tenant_id, key.revision, _PURPOSE)).fetchone()
    if row is None or row[0] is None:
        # No vector yet, or a terminal refusal recorded with its reason.
        return ()
    try:
        data = _open(conn, committer, key.revision, _PURPOSE, row[0])
        return tuple(vector for values in data.values()
                     if (vector := np.frombuffer(bytes.fromhex(values), dtype="<f4")).shape == (embedding.DIMENSIONS,)
                     and np.isfinite(vector).all())
    except (UpmsError, ValueError, TypeError, AttributeError):
        return ()


def matches(left, right):
    return any(float(a @ b) >= embedding.LABEL_THRESHOLD for a in left for b in right)
