"""The upmsd side of E1 jobs. The committer owns the catalog and attempt records."""
from __future__ import annotations

import hashlib
import hmac
from bisect import bisect_right
from contextlib import nullcontext
from datetime import datetime
from dataclasses import asdict, dataclass, replace
from threading import Lock

import psycopg
from .db.serving import connect
from cryptography.exceptions import InvalidTag
from psycopg.types.json import Jsonb

from . import analyzer, authz, borders, canonical, checkpoint, crypto, e2, embedding, eq, graph, index, lexical, rendering, similarity
from .capture import MAX_FILE_BYTES
from .errors import UpmsError
from .ids import new_id
from .segment_cache import DEFAULT_BYTES, SegmentCache

APPEND, MERGE, REBUILD = "append", "merge", "rebuild"
MODES = (APPEND, MERGE, REBUILD)
VERSIONS = {"E1": analyzer.VERSION, "E2": eq.VERSION, "A": embedding.SERVED.identity}
VERSION_FIELD = {"E1": "analyzer_version", "E2": "extractor_version", "A": "embedding_version"}
SEARCH_VERSION = {"E1": "analyzer", "E2": "extractor", "A": "embedding"}
BATCH_SPANS = 256
RETRIEVAL_HINTS = 4 * BATCH_SPANS
RETRIEVAL = "retrieval"
RETRIEVAL_WITH_CREDIT = "retrieval_with_credit"
BATCH_BYTES = 1 << 20  # of canonical text; a lone long span or E1 note can have its own batch
FIELD_PAGE_BYTES = 1 << 20
BODY_BATCH = 16          # bodies of a tier that one commit removes: more would hold back a removal (D4 §15)
FAILURES = " FROM serving.index_retry w WHERE w.tenant_id = %s AND w.scope_id = %s AND w.tier = %s AND w.program = %s"
LOST = "(length(reason) - length(replace(reason, 'worker_lost', ''))) / 11"     # ends of a worker that a span shared
# What failed with its batch, whose size may be the cause:
SHARED = " AND (w.reason IN ('index_input', 'key_deadline') OR w.reason LIKE '%%worker_lost')"
REBUILD_QUEUE_LIMIT = 32  # optional explicit jobs; canonical span backlog stays in the delta
RETRY_REASONS = frozenset({"key", "key_deadline", "payload_integrity", "payload_io",
                           "embedding_dependency", "embedding_segment", "embedding_segment_full",
                           "embedding_inference", "extraction_input", "rendering_input", "rendering_integrity",
                           "index_input"})
TEXT_OPEN_FAILURES = frozenset({"key", "payload_integrity", "payload_io", "rendering_input", "rendering_integrity"})
REBUILD_TEXT_FAILURES = sorted("rebuild:" + reason for reason in TEXT_OPEN_FAILURES)
PEER_CHECK_SECONDS = 1


def worker_build():
    """The registry and computation identities an index worker was built to use."""
    from .db import migrate
    from .search import COMPILER_VERSION

    return {
        "registry": {str(m.version): [m.name, m.digest()] for m in migrate.MIGRATIONS},
        "analyzer": analyzer.VERSION,
        "extractor": eq.VERSION,
        # Each identity binds the model, tokenizer and passage-construction rules.
        "embedding": [v.identity for _, v in sorted(embedding.VERSIONS.items())],
        "compiler": COMPILER_VERSION,
    }


@dataclass
class Job:
    segment: index.Segment
    prior: tuple[str, ...]
    manifest: str
    owner: str
    classes: list[str]
    tags: list[str]
    units: frozenset[str]
    barrier: int
    mode: str
    started_at: datetime
    requests: tuple[str, ...]
    selected: tuple[tuple[str, int], ...] = ()
    excluded: tuple[str, ...] = ()
    carry: tuple[index.Segment, ...] = ()
    order: tuple[tuple[int, str, int], ...] = ()
    building: tuple[str, ...] = ()
    resume: dict | None = None
    retiring: tuple[index.Segment, ...] = ()
    attempt: crypto.Attempt | None = None       # the one of every key, text and body of the batch (D4 §15)

    def descriptor(self) -> dict:
        s = self.segment
        return {"identity": s.identity, "scope": s.scope, "first": s.first, "last": s.last,
                "key_version": s.key_version, "version": s.version, "span_ranges": s.span_ranges, "scan": self.resume,
                "analysis_generations": s.analysis_generations, "windowed_renderings": s.windowed_renderings,
                **({"tier": s.tier} if s.tier != "E1" else {})}


@dataclass(frozen=True)
class Verification:
    outcome: str
    execution: index.Execution | e2.ExactExecution
    expected: dict


def _complete_lexical(route):
    return (route.unavailable is None and not route.unevaluated_spans
            and route.delta.status == "evaluated"
            and all(part.status in ("evaluated", "pruned") for part in route.segments.values())
            and (route.rendering is None or _complete_lexical(route.rendering)))


def worker_lock(tenant, scope, tier):
    name = f"upms/{tier.lower()}/worker/{tenant}/{scope}"
    return int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "big", signed=True)


def table(tier, part):
    prefix = {"E1": "e1", "E2": "e2", "A": "a"}[tier]
    return f"serving.{prefix}_{part}"


def _ready(conn, tenant, scope, tier):
    return conn.execute(f"SELECT key_version FROM {table(tier, 'ready')} WHERE tenant_id = %s AND scope_id = %s",
                        (tenant, scope)).fetchone()


def _pending(conn, tenant, scope, tier):
    return tuple(row[0] for row in conn.execute(
        f"SELECT request_id FROM {table(tier, 'rebuild')} WHERE tenant_id = %s AND scope_id = %s"
        " AND completed_at IS NULL ORDER BY requested_at, request_id", (tenant, scope)))


def _key_row(conn, tenant, kind, subject, version=None):
    if version is None:
        criterion, args = "state = 'live' AND NOT rotation_target", ()
    else:
        criterion, args = "key_version = %s AND state IN ('live', 'retired')", (version,)
    return conn.execute(
        "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
        " WHERE tenant_id = %s AND key_kind = %s AND subject_ref = %s AND " + criterion,
        (tenant, kind, subject, *args)).fetchone()


def barred(tier, tags):
    """Whether a tag keeps a text out of ``tier``."""
    allowed = {"E1": tags, "E2": authz.TAG_SEMANTICS, "A": embedding.SATISFIED_TAGS}[tier]
    return not set(tags) <= set(allowed)


def barred_units(conn, tenant, tier, refs):
    """Find units with barred inputs. A also excludes renderings of another scope's source."""
    if tier == "E1":
        return set()
    rows = dict((ref, (tags, rendered, apart)) for ref, tags, rendered, apart in conn.execute(
        "SELECT r.revision_id, r.restriction_tags, n.revision_id IS NOT NULL, r.home_scope <> o.home_scope"
        " FROM canonical.record r LEFT JOIN canonical.rendering n USING (tenant_id, revision_id)"
        " LEFT JOIN canonical.record o ON (o.tenant_id, o.revision_id) = (n.tenant_id, n.of_revision)"
        " WHERE r.tenant_id = %s AND r.revision_id = ANY(%s)", (tenant, list(refs))))

    def allowed(ref, ancestors, remaining):
        if ref in ancestors or not remaining[0]:
            return False
        remaining[0] -= 1
        if ref not in rows:
            row = conn.execute("SELECT r.restriction_tags, n.revision_id IS NOT NULL FROM canonical.record r"
                               " LEFT JOIN canonical.rendering n USING (tenant_id, revision_id)"
                               " WHERE r.tenant_id = %s AND r.revision_id = %s", (tenant, ref)).fetchone()
            rows[ref] = (*row, False) if row is not None else ((), False, False)
        tags, rendered, _ = rows[ref]
        return not barred(tier, tags) and (not rendered or rendering.dependencies_allow(
            conn, tenant, ref, ancestors, remaining, allowed))

    return {ref for ref in tuple(rows) if tier == "A" and rows[ref][2] or not allowed(ref, frozenset(), [graph.NODES])}


def drop_bodies(conn, tenant, tier, scopes=()):
    """Remove the next ``BODY_BATCH`` bodies of retired parts and count them; after a full batch there can be more. The row
    of a retired part and its body are the record that a removal is due, so a restart loses nothing. In ``scopes``, whose
    worker locks the caller holds, also those that no part names: an attempt left them."""
    body = table(tier, "body")
    return conn.execute(
        f"DELETE FROM {body} WHERE tenant_id = %s AND segment_id IN (SELECT b.segment_id FROM {body} b"
        " LEFT JOIN canonical.segment s USING (tenant_id, segment_id) WHERE b.tenant_id = %s"
        " AND (s.state = 'retired' OR s.state IS NULL AND b.scope_id = ANY(%s)) LIMIT %s)",
        (tenant, tenant, list(scopes), BODY_BATCH)).rowcount


def retire_parts(txn, scope, tier, pieces):
    """From this commit on they serve nothing. One that was never published gives up its spans: it never served them
    (``WAITING``). A switch can retire hundreds, so later commits remove the bodies that are left (``drop_bodies``)."""
    ids = [part.identity for part in pieces]
    if not ids:
        return
    txn.conn.execute("UPDATE canonical.segment SET state = 'retired', span_ranges = CASE state WHEN 'building' THEN '{}'"
                     " ELSE span_ranges END WHERE tenant_id = %s AND segment_id = ANY(%s)", (txn.tenant_id, ids))
    drop_bodies(txn.conn, txn.tenant_id, tier)
    if tier == "A":
        retire_segment_keys(txn, ids)
    else:
        reset_rotation_tier(txn, scope, tier, {part.key_version for part in pieces})


def withdraw_staged(txn, hits):
    """A removal ends the staged parts that hold or name what it takes, in its own commit. So a part that is still staged
    under the commit lock has met no removal since its staging, in any scope (D4 §15). The other parts stay."""
    for scope, tier in sorted({hit[:2] for hit in hits}):
        staged = index.segments(txn.conn, txn.tenant_id, scope, tier, "building")
        lost = similarity.stream_closure(staged, {part for *place, part in hits if place == [scope, tier]})
        retire_parts(txn, scope, tier, [part for part in staged if part.identity in lost])


def retire_segment_keys(txn, identities):
    txn.conn.execute(
        "UPDATE canonical.key_inventory SET state = 'retired', unused_position = %s"
        " WHERE tenant_id = %s AND key_kind = 'segment' AND subject_ref = ANY(%s) AND state = 'live'",
        (txn.position, txn.tenant_id, list(identities)))


def reset_rotation_tier(txn, scope, tier, versions):
    column = {"E1": "e1_done", "E2": "e2_done"}[tier]
    txn.conn.execute(f"UPDATE canonical.index_rotation SET {column}=false"
                     " WHERE tenant_id=%s AND scope_id=%s AND NOT published AND key_version=ANY(%s)",
                     (txn.tenant_id, scope, list(versions)))


def ensure_scope_index_key(txn, scope):
    existing = _key_row(txn.conn, txn.tenant_id, "scope_index", scope)
    if existing is not None:
        return existing
    return _new_scope_key(txn, scope, "scope_index")


def _new_scope_key(txn, scope, kind, *, target=False):
    key_id = new_id()
    version = txn.conn.execute(
        "SELECT coalesce(max(key_version), 0) + 1 FROM canonical.key_inventory"
        " WHERE tenant_id = %s AND key_kind = %s AND subject_ref = %s",
        (txn.tenant_id, kind, scope)).fetchone()[0]
    wrapper = txn._committer.scope_key_ref(txn.conn, scope)
    wrapped = txn._committer.kms.wrap(
        wrapper, crypto.new_key(), crypto.wrap_context(txn.tenant_id, key_id, version, scope))
    txn.insert("key_inventory", {"key_id": key_id, "key_version": version, "key_kind": kind,
                                 "subject_ref": scope, "wrapped_key": wrapped, "scope_key_ref": wrapper,
                                 "copies": [{"wrapper": "kms", "identity": wrapper}], "state": "live",
                                 "rotation_target": target})
    return key_id, version, wrapped, wrapper


# When the waiting spans of a tier became due (D4 §20). Rows of parts are kept when a part is retired, so a span that
# none of them names has waited since its own commit. For one that a part served in an older language, the first later
# change is the time: exactly, if that part still serves it, and otherwise at least. Nothing dates the others. Their
# mark names the rebuilt parts that held them and the last other one (those before it had stopped to serve them by then),
# and says which still serve. A part never changes and never serves again, so work with the same mark has waited all the
# time since the mark was first seen. A part that was dropped before it was published names no span (``discard_pieces``).
# OFFSET 0 and MATERIALIZED keep the planner, which expects one waiting span, from joining every part with each.
WAITING = """
WITH missing AS MATERIALIZED ({}),
parts AS MATERIALIZED (
  SELECT p.*, p.segment_id = ANY(%(backed)s) AS serves,
         p.segment_id || CASE WHEN p.segment_id = ANY(%(backed)s) THEN '+' ELSE '' END AS name FROM canonical.segment p
  WHERE p.tenant_id = %(tenant)s AND p.scope_id = %(scope)s AND p.tier = %(tier)s AND p.state <> 'building'
    AND p.covered_watermark >= (SELECT min(at_position) FROM missing)
    AND p.first_position <= (SELECT max(at_position) FROM missing)),
held AS MATERIALIZED (
  SELECT m.rev, m.no, name, serves, rebuild_cut, commit_position, coalesce((changes->>m.no::text)::int, 0) AS generation
  FROM (SELECT name, serves, rebuild_cut, commit_position, key AS rev, no, analysis_generations->key AS changes
        FROM parts CROSS JOIN LATERAL jsonb_each(span_ranges) CROSS JOIN LATERAL jsonb_array_elements(value) run
        CROSS JOIN LATERAL generate_series((run->>0)::int, (run->>1)::int - 1) no
        WHERE key IN (SELECT rev FROM missing) OFFSET 0) p
  JOIN missing m USING (rev, no)),
had AS (
  SELECT rev, no, max(generation) AS newest, max(generation) FILTER (WHERE serves) AS served,
         concat_ws(',', string_agg(name, ',' ORDER BY name) FILTER (WHERE rebuild_cut IS NOT NULL),
           (array_agg(name ORDER BY commit_position DESC) FILTER (WHERE rebuild_cut IS NULL))[1]) AS mark
  FROM held GROUP BY rev, no),
changed AS MATERIALIZED (
  SELECT rev, no, generation, min(committed_at) AS committed_at FROM (
    SELECT target_refs->>0 AS rev, (language_tag->>'span')::int AS no, (language_tag->>'generation')::int AS generation,
           committed_at FROM canonical.control WHERE tenant_id = %(tenant)s AND language_tag IS NOT NULL
    UNION ALL
    SELECT p.output_ref, (span->>0)::int, (span->>1)::int + 1, p.committed_at
    FROM canonical.processing p JOIN canonical.input_manifest i
      ON (i.tenant_id, i.manifest_id) = (p.tenant_id, p.input_manifest_ref)
    CROSS JOIN LATERAL jsonb_array_elements(i.input_coverage->'spans') span
    WHERE p.tenant_id = %(tenant)s AND p.processing_kind = 'language_tags') changes
  WHERE rev IN (SELECT rev FROM missing WHERE generation > 0) GROUP BY rev, no, generation),
dated AS (
  SELECT had.mark, CASE WHEN had.newest IS NULL THEN m.committed_at ELSE c.committed_at END AS due,
         had.newest IS NULL OR had.newest = had.served AND c.committed_at IS NOT NULL AS proven
  FROM missing m LEFT JOIN had USING (rev, no)
  LEFT JOIN changed c ON (c.rev, c.no, c.generation) = (m.rev, m.no, had.newest + 1) AND had.newest < m.generation)
SELECT min(due), ARRAY(SELECT DISTINCT mark FROM dated WHERE proven IS NOT TRUE),
       min(due) FILTER (WHERE proven) FROM dated"""


def _rotation(conn, tenant, scope):
    return conn.execute(
        """SELECT r.key_version,
         r.e1_done AND EXISTS (SELECT 1 FROM canonical.segment s JOIN serving.e1_body b USING (tenant_id,segment_id)
          WHERE s.tenant_id=r.tenant_id AND s.scope_id=r.scope_id AND s.tier='E1'
          AND s.state='building' AND s.index_key_version=r.key_version),
         r.e2_done AND EXISTS (SELECT 1 FROM canonical.segment s JOIN serving.e2_body b USING (tenant_id,segment_id)
          WHERE s.tenant_id=r.tenant_id AND s.scope_id=r.scope_id AND s.tier='E2'
          AND s.state='building' AND s.index_key_version=r.key_version), r.committed_at
         FROM canonical.index_rotation r
         WHERE r.tenant_id=%s AND r.scope_id=%s AND NOT r.published""", (tenant, scope)).fetchone()


class IndexJobs:
    def __init__(self, committer, store, *, model_directory=None, hook=None, served=embedding.SERVED,
                 batch_spans=BATCH_SPANS, body_cap=None, segment_cache_bytes=DEFAULT_BYTES):
        self.committer, self.store, self.tenant = committer, store, committer.tenant_id
        # The embedding version the instance's retrieval configuration serves (D4 §9.7 item 6):
        # scheduling, building and coverage all follow it (F-I11A-01).
        self.served = served
        if batch_spans < 1 or (body_cap is not None and not 1 < body_cap <= similarity.MAX_BODY_BYTES):
            raise ValueError("invalid index batch limits")
        self.batch_spans, self.body_cap = batch_spans, body_cap
        self.batch_bytes = BATCH_BYTES
        self.clock = committer.key_cache.clock
        if committer.segment_cache is None:
            committer.segment_cache = SegmentCache(self.clock, segment_cache_bytes)
        self.segment_cache = committer.segment_cache
        self.model_directory = model_directory
        self.hook = hook
        self.discarded = None           # when parts were last retired, for the status of this run
        self._retrieval_lock = Lock()
        self._retrieval = {}             # insertion order, shared by the three local tiers
        self._processing = None
        self.peer_cursor: dict[tuple[str, str], str] = {}

    def note_retrieval(self, spans, versions, processing):
        if not spans:
            return
        programs = {tier: versions[field] for tier, field in SEARCH_VERSION.items()}
        with self._retrieval_lock:
            self._processing = processing
            for scope, ref, generation in spans:
                key = scope, ref
                if key not in self._retrieval and len(self._retrieval) == RETRIEVAL_HINTS:
                    del self._retrieval[next(iter(self._retrieval))]
                self._retrieval[key] = generation, programs.copy()

    def _forget_retrieval(self, scope, tier, program, refs):
        with self._retrieval_lock:
            for ref, generation in refs:
                key = scope, ref
                hint = self._retrieval.get(key)
                if hint is None or hint[1].get(tier) != program or generation is not None and hint[0] != generation:
                    continue
                del hint[1][tier]
                if not hint[1]:
                    del self._retrieval[key]

    def _retrieval_batch(self, conn, scope, tier, program, used, barrier, *, cut=None):
        """Hints reorder work the tier already owes. A pause or a rebuild cut can leave that work for later."""
        with self._retrieval_lock:
            hints = {ref: generation for (home, ref), (generation, versions) in self._retrieval.items()
                     if home == scope and versions.get(tier) == program}
        if not hints:
            return []
        revisions, numbers = map(list, zip(*hints))
        found = {}
        places = self._missing_places(conn, scope, tier, program, used, barrier, seek=False,
                                     retry=False, cut=cut if cut is not None else 2**63 - 1)
        for first, last, where, args in places:
            for span in lexical.spans(
                    conn, self.tenant, scope, first, last, confidence=True,
                    where=where + " AND (s.revision_id,s.span_no) IN (SELECT * FROM unnest(%s::text[],%s::integer[]))",
                    bindings=(*args, revisions, numbers)):
                if span.generation == hints[span.ref]:
                    found[span.ref] = span
        if cut is None:
            self._forget_retrieval(scope, tier, program, ((ref, gen) for ref, gen in hints.items() if ref not in found))
        if not found:
            return []
        if len(places) > 1:
            for ref in conn.execute(
                    "SELECT w.revision_id,w.span_no" + FAILURES + " AND w.retry_at > statement_timestamp()"
                    " AND (w.revision_id,w.span_no) IN (SELECT * FROM unnest(%s::text[],%s::integer[]))",
                    (self.tenant, scope, tier, program, *map(list, zip(*found)))):
                del found[ref]
        barred = barred_units(conn, self.tenant, tier, {span.revision for span in found.values()}) if found else ()
        return [span for ref in hints if (span := found.get(ref)) is not None and span.revision not in barred]

    def _lease(self, row, subject, *, cache=False) -> lexical.Lease:
        if row is None:
            raise UpmsError("payload_unavailable", reason="key")
        identity, version, wrapped, wrapper = row
        try:
            key, at = self.committer.unwrap_with_time(identity, version, subject, wrapped, wrapper, cache=cache)
        except (crypto.ScopeKeyAbsent, InvalidTag, ValueError):
            raise UpmsError("payload_unavailable", reason="key") from None
        return lexical.Lease(key, crypto.KeyCache.expires_at(at))

    def refresh_segments(self):
        """Refresh recently used resident A bodies through a fresh KMS authorization."""
        refreshed = 0
        for identity, scope, stamp, at in self.segment_cache.due():
            try:
                with self.committer.reading({scope}), self._snapshot() as conn:     # the reader before its snapshot
                    if embedding.policy(conn, self.tenant, scope) is None:
                        continue
                    epoch = self._epoch(conn, scope)
                    segment = next((s for s in index.published(conn, self.tenant, scope, "A") if s.identity == identity), None)
                    if (segment is not None and segment.version == self.served.identity
                            and similarity.body_stamp(conn, self.tenant, segment) == stamp):
                        refreshed += self.segment_cache.put(
                            identity, similarity.decrypt_copy(conn, self, segment, stamp), epoch, replaces=(stamp, at))
            except UpmsError:
                continue        # a denied or late refresh gives no new lease to the resident copy
        return refreshed

    def index_key(self, conn, scope, version, *, cache=True) -> lexical.Lease:
        return self._lease(_key_row(conn, self.tenant, "scope_index", scope, version), scope, cache=cache)

    def segment_key(self, conn, segment, *, cache=True):
        return self._lease(_key_row(conn, self.tenant, "segment", segment.identity), segment.identity, cache=cache)

    def new_segment_key_id(self, txn, scope):
        identity = new_id()
        wrapper = self.committer.scope_key_ref(txn.conn, scope)
        wrapped = self.committer.kms.wrap(
            wrapper, crypto.new_key(), crypto.wrap_context(self.tenant, identity, 1, identity))
        txn.insert("key_inventory", {"key_id": identity, "key_version": 1, "key_kind": "segment",
                                     "subject_ref": identity, "wrapped_key": wrapped, "scope_key_ref": wrapper,
                                     "copies": [{"wrapper": "kms", "identity": wrapper}], "state": "live"})
        return identity

    def retire_abandoned_a(self, txn, scope, *, keep=None):
        txn.conn.execute(
            "UPDATE canonical.key_inventory k SET state = 'retired', unused_position = %s"
            " FROM canonical.record r JOIN canonical.processing p USING (tenant_id, revision_id)"
            " WHERE k.tenant_id = %s AND k.key_kind = 'segment' AND k.state = 'live'"
            " AND k.tenant_id = r.tenant_id AND k.subject_ref = r.revision_id AND r.home_scope = %s"
            " AND k.subject_ref IS DISTINCT FROM %s AND p.processing_kind = 'embedding'"
            " AND NOT EXISTS (SELECT 1 FROM canonical.segment s WHERE s.tenant_id = k.tenant_id"
            " AND s.segment_id = k.subject_ref AND s.state IN ('building', 'published'))",
            (txn.position, self.tenant, scope, keep))

    def read(self, conn, span) -> bytes:
        return lexical.payload(self.store, self.tenant, span.payload_ref,
                               lambda: self.unit_key(conn, span.revision), self.clock)

    def unit_key(self, conn, revision):
        return self._lease(_key_row(conn, self.tenant, "unit_data", revision), revision)

    def read_edits(self, conn, span):
        # Under the limit of the operation around it, or at most as long as a key may be kept (F-B26-05).
        with lexical.statement_deadline(conn, crypto.KeyCache.expires_at(self.clock()), self.clock):
            row = conn.execute("SELECT sealed FROM canonical.rendering WHERE tenant_id = %s AND revision_id = %s",
                               (self.tenant, span.revision)).fetchone()
        lease = self.unit_key(conn, span.revision)
        if row is None:
            raise UpmsError("payload_unavailable", reason="rendering_input")
        try:
            edits = rendering.open_field(lease.use(self.clock), self.tenant,
                                         span.revision, "rendering", row[0])["edits"]
            lease.use(self.clock)
            return edits
        except (InvalidTag, ValueError, TypeError, KeyError):
            raise UpmsError("payload_unavailable", reason="rendering_integrity") from None

    def render_input(self, conn, span):
        """``(insertion ranges, source text, source span, rendered text)``: files and rows are read before the first key."""
        original = self.source_span(conn, span)
        sealed = [(s, lexical.fetch(self.store, s.payload_ref), _key_row(conn, self.tenant, "unit_data", s.revision))
                  for s in (original, span)]
        insertions = tuple(rendering.insertion_ranges(self.read_edits(conn, span)))
        text, rendered = (lexical.open_payload(raw, self.tenant, s.payload_ref, lambda: self._lease(key, s.revision),
                                               self.clock)[s.start:s.end].decode() for s, raw, key in sealed)
        return insertions, text, original, rendered

    def source_span(self, conn, span):
        row = conn.execute(
            "SELECT s.commit_position, e.payload_ref, s.byte_start, s.byte_end, s.language, s.script,"
            f" {lexical.CORRECTED}"
            " FROM canonical.open_span s JOIN canonical.event e USING (tenant_id, revision_id)"
            " WHERE s.tenant_id = %s AND (s.revision_id, s.span_no) = (%s, %s)",
            (self.tenant, *span.citation)).fetchone()
        if row is None:
            raise UpmsError("payload_unavailable", reason="rendering_input")
        return lexical.Span(*span.citation, *row[:-1], corrected=row[-1])

    def evaluate(self, snapshot: index.Snapshot, plan: lexical.Plan | e2.ExactPlan, *, stop=None
                 ) -> index.Execution | e2.ExactExecution:
        """Internal entry point for retrieval once it has fixed its eligible population. ``stop``
        is the search's checkpoint (its work budget and candidate cap, D2 §7.4)."""
        if snapshot.tenant != self.tenant:
            raise UpmsError("not_found_or_unauthorized")
        if isinstance(plan, e2.ExactPlan):
            return e2.evaluate(snapshot, plan, self, stop=stop)
        with connect(self.committer.conninfo, autocommit=True) as c:
            stopped = c.execute("SELECT 1 FROM canonical.e1_pruning_incident WHERE tenant_id = %s",
                                (self.tenant,)).fetchone() is not None
        execution = snapshot.evaluate(plan, index_key=self.index_key, read=self.read, clock=self.clock,
                                      prune=not stopped, render_input=self.render_input, stop=stop)
        self._record_prune_conflict(execution, snapshot, execution.satisfied)
        return execution

    def verify_against_reference(self, snapshot, predicate, language, script=None) -> Verification:
        """Verify the pinned execution and contain a reference-proven false prune before returning."""
        from . import index_reference

        execution = self.evaluate(snapshot, snapshot.compile(predicate, language, script))
        language = "und" if snapshot.contained else language

        def read(span):
            return self.read(snapshot.conn, span)

        def edits(span):
            return self.read_edits(snapshot.conn, span)

        def source_of(span):
            return self.source_span(snapshot.conn, span)

        if isinstance(execution, e2.ExactExecution):
            first_spans = {s.revision: s.number for s in reversed(snapshot.spans)}
            expected = index_reference.exact(
                predicate, language, snapshot.spans, read, edits=edits, script=script, source_of=source_of,
                fields=lambda s: self._reference_fields(snapshot, s, s.number == first_spans[s.revision]),
            )
            if (execution.unevaluated_spans or not all(map(_complete_lexical, execution.e1))
                    or any(route.unavailable is not None or any(part.status != "evaluated"
                           for part in route.parts.values()) for route in execution.e2.values())):
                return Verification("incomplete", execution, expected)
            actual = {}
            for ref, facts in execution.matches.items():
                actual[ref] = set()
                for fact in facts:
                    if "kind" in fact:
                        actual[ref].add((fact["kind"], fact["value"], fact["match_range"]))
                    else:
                        actual[ref].update(("lexical", None, hit) for hit in fact["match_ranges"])
            return Verification("agreement" if actual == expected else "mismatch", execution, expected)
        expected = index_reference.match(predicate, language, snapshot.spans, read, script=script, edits=edits,
                                         source_of=source_of)
        if execution.pruning_incident:
            return Verification("pruning_omission", execution, expected)
        raw_matches = index_reference.match(predicate, language, snapshot.spans, read, script=script, raw_truth=True)
        disagreed = raw_matches.keys() - execution.satisfied
        if self._record_prune_conflict(execution, snapshot, disagreed):
            return Verification("pruning_omission", execution, expected)
        if not _complete_lexical(execution):
            return Verification("incomplete", execution, expected)
        return Verification("agreement" if execution.matches == expected else "mismatch", execution, expected)

    def _reference_fields(self, snapshot, span, first):
        conn = snapshot.conn
        tags, = conn.execute("SELECT restriction_tags FROM canonical.record"
                             " WHERE tenant_id = %s AND revision_id = %s", (self.tenant, span.revision)).fetchone()
        yield from (("tag", tag) for tag in tags)
        if not first:
            return
        lease = self.unit_key(conn, span.revision)
        with lexical.statement_deadline(conn, lease.deadline, self.clock):
            for no, kind, ref, sealed in conn.execute(
                    "SELECT declaration_no, declaration_kind, referent_ref, sealed FROM canonical.declaration"
                    " WHERE tenant_id = %s AND revision_id = %s", (self.tenant, span.revision)):
                if kind == "index_term":
                    value = rendering.open_field(lease.use(self.clock), self.tenant, span.revision,
                                                 f"declaration:{no}", sealed)["term"]
                    if isinstance(value, str) and value:
                        yield "declared", value
                elif kind == "referent" and (snapshot.caller is None or authz.readable(conn, snapshot.caller, ref)):
                    yield "referent", ref
            lease.use(self.clock)

    def _record_prune_conflict(self, execution, snapshot, known_matches) -> bool:
        routes = [(execution, analyzer.ORIGINAL)]
        if execution.rendering is not None:
            routes.append((execution.rendering, analyzer.RENDERING))
        if not any(route.pruning_incident or index.pruned_matches(
                (segment for segment in snapshot.segments if segment.identity in route.pruned_segments),
                (span for span in snapshot.spans if span.representation == representation), known_matches)
                   for route, representation in routes):
            return False
        self.stop_pruning()
        execution.pruning_incident = execution.pruning_disabled = True
        return True

    def stop_pruning(self) -> None:
        """Record a verified false-negative prune, without content, and stop using E1 dictionaries."""
        def mark(txn):
            txn.conn.execute("INSERT INTO canonical.e1_pruning_incident (tenant_id, commit_position, committed_at)"
                             " VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                             (self.tenant, txn.position, txn.committed_at))

        self.committer.internal(mark, apart=True)

    def _ensure_key(self, txn, scope) -> int:
        return ensure_scope_index_key(txn, scope)[1]

    def _population(self, conn, scope, tier, program):
        spans = lexical.spans(conn, self.tenant, scope, 1, 2**63 - 1, confidence=True)
        if tier == "A" and program == embedding.VERSIONS[1].identity:
            spans = [span for span in spans if span.original_revision is None]
        return spans

    def _missing(self, conn, scope, tier, program, used, barrier, *, limit=1, oldest=False, sweep=False, revision=None,
                 max_start=None, **options):
        """What the next batch takes, in its order; or the ``oldest``, by which work is ranked and shown (D4 §15, §20). In the
        ``sweep`` by age (§16) what failed is as old as its retry: it goes before the notes that came after it was due."""
        found, failures = [], (self.tenant, scope, tier, program)
        due = "(SELECT w.retry_at" + FAILURES + " AND (w.revision_id, w.span_no) = (s.revision_id, s.span_no))"
        places = self._missing_places(conn, scope, tier, program, used, barrier, **options)
        if max_start is not None:
            places = [(first, last, where + " AND s.byte_start <= %s", (*bindings, max_start))
                      for first, last, where, bindings in places]
        for turn, (first, last, where, bindings) in enumerate(places):
            order = due + "," if turn and not oldest else ""
            if limit is None or len(found) < limit or oldest:
                found += lexical.spans(conn, self.tenant, scope, first, last, confidence=True, revision=revision,
                                       limit=limit, where=where, bindings=(*bindings, *(failures if order else ())),
                                       order=order)
            if sweep and not turn and found and places[1:]:
                # Only from positions before the first fresh note: the seek point must not pass over it.
                note, (first, _, where, bindings) = found[0], places[1]
                found = lexical.spans(
                    conn, self.tenant, scope, first, note.position - 1, confidence=True, revision=revision, limit=limit,
                    where=where + " AND " + due
                    + " <= (SELECT committed_at FROM canonical.record WHERE revision_id = %s)",
                    bindings=(*bindings, *failures, note.revision)) + found
        found = {span.ref: span for span in found}.values()
        return (sorted(found, key=lambda span: (span.position, span.ref)) if oldest else list(found))[:limit]

    def _missing_places(self, conn, scope, tier, program, used, barrier, *, cut=2**63 - 1, retry=True,
                        exclude=(), persistent=False, seek=True, paused=False, now=None):
        """Where ``used`` leaves spans out: the positions, the condition and its arguments. First the fresh ones, then
        those on the list of failures that are due, so that no file that failed holds up a note. With ``paused`` only
        those that a pause after a failure holds back ``now``, by default at the statement's time."""
        # Seek through the ordered prefix at this barrier. Its recorded failures
        # are looked up by primary key, independently of the new arrival scan.
        floor = max((tuple(part.scan[1:]) for part in used if seek and part.scan and part.scan[0] == barrier),
                    default=(0, "", -1))
        base = """ AND NOT EXISTS (
            SELECT 1 FROM canonical.segment p WHERE p.segment_id = ANY(%s)
            AND s.commit_position BETWEEN p.first_position AND p.covered_watermark
            AND (p.span_ranges IS NULL OR EXISTS (
                SELECT 1 FROM jsonb_array_elements(coalesce(p.span_ranges->s.revision_id, '[]')) run
                WHERE s.span_no >= (run->>0)::int AND s.span_no < (run->>1)::int))
            AND (p.tier = 'A' OR s.analysis_generation =
                 coalesce((p.analysis_generations->s.revision_id->>s.span_no::text)::int, 0))
            AND (p.tier <> 'A' OR ren.revision_id IS NULL OR p.windowed_renderings))"""
        args = ([part.identity for part in used],)
        if tier == "A" and program == embedding.VERSIONS[1].identity:
            base += " AND ren.revision_id IS NULL"
        if exclude:
            base += " AND (s.revision_id,s.span_no) NOT IN (SELECT * FROM unnest(%s::text[],%s::integer[]))"
            args += tuple(map(list, zip(*exclude)))
        failures = self.tenant, scope, tier, program
        moment = "coalesce(%s::timestamptz, statement_timestamp())"
        due, timed = ((f" AND w.retry_at > {moment}", (now,)) if paused else
                      (" AND (w.attempts < 2 OR NOT w.isolated OR w.reason <> ALL(%s))",
                       (REBUILD_TEXT_FAILURES,)) if persistent else
                      (f" AND w.retry_at <= {moment}", (now,)) if retry else ("", ()))
        listed = (1, cut, " AND (s.revision_id,s.span_no) IN (SELECT w.revision_id,w.span_no" + FAILURES + due + ")" + base,
                  (*failures, *timed, *args))
        if paused:
            return [listed]
        # Only a segment touching the seek point can cover a fresh candidate.
        possible = [part.identity for part in used if part.last >= floor[0]]
        place = (max(1, floor[0]), cut, " AND (s.commit_position,s.revision_id,s.span_no) > (%s,%s,%s)" + base)
        bindings = *floor, possible, *args[1:]
        if not conn.execute("SELECT 1" + FAILURES + " LIMIT 1", failures).fetchone():
            return [(*place, bindings)]
        fresh = (" AND NOT EXISTS (SELECT 1" + FAILURES + " AND w.revision_id = s.revision_id AND w.span_no = s.span_no)")
        return [(place[0], place[1], place[2] + fresh, (*bindings, *failures)), listed]

    def _rebuild_missing(self, conn, scope, tier, program, used, barrier, **options):
        # An append can clear a retry behind the rebuild's seek point. Use the
        # seek point to find work, but prove exhaustion from the staged ranges.
        return (self._missing(conn, scope, tier, program, used, barrier, **options)
                or self._missing(conn, scope, tier, program, used, barrier, seek=False, **options))

    def _catalog(self, conn, scope, tier, program, *, details=True):
        published = index.published(conn, self.tenant, scope, tier, details=details)
        compatible = [seg for seg in published if seg.version == program]
        if tier == "A":
            return compatible, compatible, 1
        key = _key_row(conn, self.tenant, "scope_index", scope)
        live = key[1] if key is not None else None
        ready = _ready(conn, self.tenant, scope, tier)
        key_version = ready[0] if ready is not None else live
        serving = [seg for seg in compatible if seg.key_version == key_version]
        return published, serving, live

    def _published_ids(self, conn, scope, tier, program):
        version = " AND embedding_version=%s" if tier == "A" else ""
        args = (self.tenant, scope, tier, program) if version else (self.tenant, scope, tier)
        return tuple(identity for identity, in conn.execute(
            "SELECT segment_id FROM canonical.segment"
            " WHERE tenant_id=%s AND scope_id=%s AND tier=%s AND state='published'"
            + version + " ORDER BY first_position,covered_watermark,segment_id", args))

    def _within_bytes(self, spans):
        """The first of ``spans``, up to the byte bound of a batch, and at least one."""
        total = 0
        for number, span in enumerate(spans):
            total += span.end - span.start
            if number and total > self.batch_bytes:
                return spans[:number]
        return spans

    def _e1_batch(self, conn, found, limit, take_revision):
        selected = self._within_bytes(found[:limit])
        if len(selected) == len(found) or selected[-1].revision != found[len(selected)].revision:
            return selected
        revision = selected[-1].revision
        # Retries can put the same revision on both sides of other fresh notes.
        first = next(i for i, span in enumerate(selected) if span.revision == revision)
        if first:
            return selected[:first]

        # A lone note can use the file bound within the normal worker lease, unless it failed so before (``_apart``).
        # Selection still honors retry isolation.
        if conn.execute(f"SELECT 1 FROM serving.index_retry w WHERE w.tenant_id = %s AND w.tier = 'E1' AND w.program = %s"
                        f" AND w.revision_id = %s AND w.span_no = %s AND greatest(w.attempts, {LOST} - 1) > 0"
                        + SHARED,
                        (self.tenant, analyzer.VERSION, *selected[0].ref)).fetchone():
            return selected
        note = take_revision(selected[0])
        if sum(span.end - span.start for span in note) <= MAX_FILE_BYTES:
            return note
        batch = self._within_bytes(note)
        if len(batch) == len(note):
            return batch
        gaps, _ = borders.gap_maps(conn, self.tenant, [revision]).get(revision, ((), False))
        for end in range(len(batch), 0, -1):
            left, right = note[end - 1:end + 1]
            if left.number + 1 != right.number or left.end != right.start or right.start in gaps:
                return note[:end]
        return batch

    def _merge_pair(self, conn, serving, *, force=False, planning=False, now=None):
        if len(serving) < (2 if force else 16):
            return ()
        sample = serving[0]
        tier = sample.tier
        cooling = set(conn.execute(
            "SELECT revision_id,span_no FROM serving.index_retry WHERE tenant_id=%s AND scope_id=%s"
            " AND tier=%s AND program=%s AND retry_at > coalesce(%s::timestamptz, statement_timestamp())",
            (self.tenant, sample.scope, tier, sample.version, now))) if not planning else set()
        counts = {seg.identity: seg.span_count for seg in serving
                  if seg.span_count is not None and not seg.continuation and not any(
                      index.covers_ref(seg, ref) for ref in cooling)}
        pairs = [(left, right) for left, right in zip(serving, serving[1:])
                 if counts.get(left.identity, self.batch_spans + 1) +
                    counts.get(right.identity, self.batch_spans + 1) <= self.batch_spans]
        if not pairs:
            return ()
        binding = self.tenant, list({seg.identity for pair in pairs for seg in pair})
        if tier != "A":
            # An exact merge analyzes its spans again, so it keeps the byte bound of a batch.
            sizes = dict(conn.execute(
                "SELECT p.segment_id, sum(s.byte_end - s.byte_start) FROM canonical.segment p"
                " CROSS JOIN LATERAL jsonb_each(p.span_ranges) covered(revision, runs)"
                " JOIN canonical.open_span s ON s.tenant_id = p.tenant_id AND s.revision_id = covered.revision"
                " WHERE p.tenant_id = %s AND p.segment_id = ANY(%s) AND EXISTS ("
                "SELECT 1 FROM jsonb_array_elements(covered.runs) run"
                " WHERE s.span_no >= (run->>0)::int AND s.span_no < (run->>1)::int)"
                " GROUP BY p.segment_id", binding))
            return next((pair for pair in pairs
                         if sum(sizes.get(seg.identity, 0) for seg in pair) <= self.batch_bytes), ())
        sizes = dict(conn.execute(
            "SELECT segment_id, octet_length(postings) FROM serving.a_body WHERE tenant_id = %s"
            " AND segment_id = ANY(%s)", binding))
        return next(((left, right) for left, right in pairs if left.identity in sizes and right.identity in sizes
                     and sizes[left.identity] + sizes[right.identity] - 1 <= self.cap), ())

    @property
    def cap(self):
        return self.body_cap or similarity.MAX_BODY_BYTES

    def _backed_stage(self, conn, parts):
        lost = similarity.stream_closure(parts, similarity.unbacked_parts(conn, self.tenant, parts))
        return [part for part in parts if part.identity not in lost]

    def _apart(self, conn, scope, tier, program, spans):
        """The first of ``spans`` that may share a batch. A batch that failed as a whole, or ended its worker twice, does
        not say which span did it. So each note of it is tried again apart from all others, and after another failure each
        of its spans: a healthy note fails at most once for another's sake, and only the bad span goes on waiting."""
        tried = {(revision, number): attempts for revision, number, attempts in conn.execute(
            f"SELECT w.revision_id, w.span_no, greatest(w.attempts, {LOST} - 1)" + FAILURES +
            f" AND greatest(w.attempts, {LOST} - 1) > 0"
            + SHARED + " AND (w.revision_id, w.span_no) IN (SELECT * FROM unnest(%s::text[], %s::integer[]))",
            (self.tenant, scope, tier, program, *map(list, zip(*(span.ref for span in spans)))))} if spans else {}
        if not tried:
            return spans
        first = spans[0]
        if first.ref not in tried:
            # The seek point may pass over a span on the retry list, never over a new one.
            return [span for span in spans if span.ref not in tried]
        if tried[first.ref] > 1:
            return [first]
        return [span for span in spans if span.revision == first.revision and tried.get(span.ref) == 1]

    def _work(self, conn, scope, tier, program):
        return [(mode, waiting) for mode, waiting, _ in self._outstanding(conn, scope, tier, program)]

    def _outstanding(self, conn, scope, tier, program, *, status=False, prioritize=False, now=None):
        """``(mode, first waiting spans, facts)`` of each job. For the ``status`` (D4 §20) also what only a pause holds
        back, and as facts whether something of the job is ``paused`` and its ``causes``, first its text and then the
        rest. A cause is its earliest recorded time that is not served, and the marks of all that no record dates exactly."""
        published, serving, live = self._catalog(conn, scope, tier, program, details=False)
        barrier = self._epoch(conn, scope)
        waiting = self._missing(conn, scope, tier, program, serving, barrier, oldest=True, retry=not status, now=now)
        requests = _pending(conn, self.tenant, scope, tier)
        building = index.segments(conn, self.tenant, scope, tier, "building")
        if tier == "A":
            shadow = {v.identity for v in embedding.VERSIONS.values()} - {program}
            building = [seg for seg in building if seg.version not in shadow]
        damaged = similarity.unbacked_parts(conn, self.tenant, serving)
        incompatible = not serving and (published or tier == "A" and index.published(conn, self.tenant, scope, tier))
        outdated = [s.identity for s in serving if s.key_version != live]
        rotation = _rotation(conn, self.tenant, scope) if tier != "A" else None
        append = waiting and not incompatible and (not rotation or serving) and not (tier == "A" and damaged)

        def facts(used, *causes, **options):
            return {"paused": bool(self._missing(conn, scope, tier, program, used, barrier, paused=True, now=now, **options)),
                    "causes": causes}

        none = None, []
        text, overdue_since = (self._waiting(conn, scope, tier, program, serving, barrier, damaged)
                               if status and waiting else (none, None))
        work = []
        if append:
            if status:
                detail = dict(facts(serving, text, none), overdue_since=overdue_since)
            else:
                detail = prioritize and not requests and bool(self._retrieval_batch(
                    conn, scope, tier, program, serving, barrier))
            work.append((APPEND, waiting, detail))
        if rotation:
            live = rotation[0]
            if rotation[1 if tier == "E1" else 2]:
                return work
        replacing = rotation or requests or building or damaged or incompatible or outdated
        if replacing:
            staged = [] if requests or rotation else [s.identity for s in building]      # either began its stage anew
            building = self._backed_stage(conn, [seg for seg in building
                                                 if seg.version == program and seg.key_version == live])
            cut = self._cut(building, published, live)
            next_span = self._rebuild_missing(conn, scope, tier, program, building, barrier, oldest=True, cut=cut,
                                              retry=not status, now=now)
            if status or next_span or not self._rebuild_missing(conn, scope, tier, program, building, barrier,
                                                                cut=cut, retry=False):
                if status:
                    asked, = conn.execute(f"SELECT min(requested_at) FROM {table(tier, 'rebuild')} WHERE tenant_id = %s"
                                          " AND request_id = ANY(%s)", (self.tenant, list(requests))).fetchone()
                    rest = (min(filter(None, (asked, rotation and rotation[3])), default=None),
                            [*damaged, *(("key", ref) for ref in outdated), *(("stage", ref) for ref in staged)])
                    detail = dict(facts(building, none if append else text, rest, cut=cut),
                                  overdue_since=None if append else overdue_since)
                else:
                    detail = prioritize and not requests and not append and bool(
                        self._retrieval_batch(conn, scope, tier, program, building, barrier, cut=cut))
                work.append((REBUILD, next_span if not serving else [], detail))
        elif pair := self._merge_pair(conn, serving, planning=True):
            # While these parts are published, there were enough of them, and the two were not merged.
            work.append((MERGE, [], status and {"paused": self._merge_pair(conn, serving, now=now) != pair, "causes": (
                none, (None, [("merge", *(s.identity for s in (*serving[:16], *pair)))]))}))
        return work

    def schedule(self, *, tier="E1", ranked=False, conn=None, status=False, now=None, sweep_credit=False):
        source = nullcontext(conn) if conn is not None else connect(self.committer.conninfo, autocommit=True)
        jobs = []
        with source as c:
            for scope, in c.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s", (self.tenant,)):
                a = tier == "A"
                if a and (not self.model_directory or embedding.policy(c, self.tenant, scope) is None):
                    continue
                program = self.served.identity if a else VERSIONS[tier]
                for mode, waiting, facts in self._outstanding(c, scope, tier, program, status=status, now=now,
                                                             prioritize=ranked and not status):
                    job = {"scope": scope, "mode": mode, **({"tier": tier} if tier != "E1" else {}),
                           **({"embedding_version": self.served.number} if a else {})}
                    if ranked:
                        job.update(oldest=waiting[0].committed_at if waiting else None, requested=mode == REBUILD)
                        if not status and facts:
                            job["requested"] = RETRIEVAL_WITH_CREDIT if sweep_credit else RETRIEVAL
                    if status:
                        job.update(facts)
                        job["paused"] |= self.purge_hold(c, scope, tier, requested_rebuild=mode == REBUILD) is not None
                        if a:               # it is due once it is allowed, and allowed anew it waits anew
                            allowed = embedding.allowed_since(c, self.tenant, scope)
                            job["causes"] = [(due and max(due, allowed), [(allowed, mark) for mark in seen])
                                             for due, seen in job["causes"]]
                            if job.get("overdue_since") is not None:
                                job["overdue_since"] = max(job["overdue_since"], allowed)
                    jobs.append(job)
        return jobs

    def unprocessed_spans(self, conn, tier):
        program = self.served.identity if tier == "A" else VERSIONS[tier]
        pending = 0
        for scope, in conn.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s", (self.tenant,)):
            spans = self._population(conn, scope, tier, program)
            _, served, _ = self._catalog(conn, scope, tier, program)
            _, delta = index.coverage(spans, served)
            if tier != "A":
                pending += len(delta)
                continue
            missing = {s.ref for s in delta}
            excluded = {ref for ref, in conn.execute(
                "SELECT revision_id FROM serving.a_unprocessed WHERE tenant_id = %s AND scope_id = %s"
                " AND embedding_version = %s", (self.tenant, scope, self.served.identity))}
            pending += sum(s.original_revision is None and (s.ref in missing or s.revision in excluded) for s in spans)
        return pending

    def _bind_request(self, txn, scope, request_id, operation, **arguments):
        """Check the canonical binding before new work and return the fields for a new receipt."""
        owner, = txn.conn.execute("SELECT owner FROM canonical.scope WHERE tenant_id=%s AND scope_id=%s",
                                  (self.tenant, scope)).fetchone()
        committer = self.committer
        binding = committer.binding(owner, request_id, operation, {"scope": scope, **arguments})
        prior = committer.stored(txn.conn, binding)
        ref, digest = (bytes.fromhex(binding[name]) for name in ("request_ref", "request_digest"))
        if prior is not None:
            if not hmac.compare_digest(bytes(prior[0]), digest):
                raise UpmsError("idempotency_conflict")
            return None
        if committer.pending_request is not None and committer.pending_request(owner, ref):
            raise UpmsError("idempotency_conflict")
        return dict(principal=owner, ref=ref, digest=digest, operation=operation, outcome="committed",
                    result_scope=scope, result_id=new_id(), log_position=None)

    def rotate(self, scope, request_id):
        """Reserve one target key and durable rebuild intent for both exact tiers."""
        def start(txn):
            c = txn.conn
            self.committer.require_local(c, scope=scope)
            self.committer.check_open(scope)
            binding = self._bind_request(txn, scope, request_id, "index_key_rotate")
            existing = c.execute(
                "SELECT key_version, published FROM canonical.index_rotation"
                " WHERE tenant_id=%s AND scope_id=%s AND request_id=%s",
                (self.tenant, scope, request_id)).fetchone()
            if existing is not None:
                return {"key_version": existing[0], "state": "published" if existing[1] else "pending"}
            if _rotation(c, self.tenant, scope):
                raise UpmsError("processing_deferred", reason="index_rotation_pending")
            ensure_scope_index_key(txn, scope)
            _, version, _, _ = _new_scope_key(txn, scope, "scope_index", target=True)
            txn.insert("index_rotation", {"scope_id": scope, "request_id": request_id, "key_version": version})
            for tier in ("E1", "E2"):
                self.discard_batch(txn, scope, tier)
                txn.conn.execute("UPDATE serving.index_retry SET attempts=0,isolated=false,retry_at='-infinity',"
                                 " reason=replace(reason,'rebuild:','')"
                                 " WHERE tenant_id=%s AND scope_id=%s AND tier=%s", (self.tenant, scope, tier))
            result = {"key_version": version, "state": "pending"}
            self.committer._store_result(txn, result=result, **binding)
            return result

        return self.committer.internal(start)

    def _publish_rotation(self, txn, scope, tier, version):
        from . import hub_storage
        from .coordination import rekey_scope

        c = txn.conn
        c.execute(
            f"UPDATE canonical.index_rotation SET {tier.lower()}_done=true"
            " WHERE tenant_id=%s AND scope_id=%s AND key_version=%s AND NOT published", (self.tenant, scope, version))
        for other in ("E1", "E2"):          # this tier's were looked at before; a lost body has its tier staged again
            staged = index.segments(c, self.tenant, scope, other, "building", details=False)
            lost = similarity.unbacked_parts(c, self.tenant, staged)
            self.discard_pieces(txn, scope, other, [part for part in staged if part.identity in lost])
        _, e1, e2, _ = _rotation(c, self.tenant, scope)
        if not (e1 and e2):
            return "staged"
        lease = self.index_key(c, scope, version)
        rekey_scope(txn, scope, version, lease)
        hub_storage.rotate(txn, scope)
        for tier in ("E1", "E2"):
            previous = index.published(c, self.tenant, scope, tier, details=False)
            self.discard_pieces(txn, scope, tier, previous)
            c.execute(
                "UPDATE canonical.segment SET state='published' WHERE tenant_id=%s AND scope_id=%s"
                " AND tier=%s AND state='building' AND index_key_version=%s", (self.tenant, scope, tier, version))
            self._mark_ready(c, scope, tier, version, lease)
            c.execute(f"UPDATE {table(tier, 'rebuild')} SET completed_at=%s"
                      " WHERE tenant_id=%s AND scope_id=%s AND completed_at IS NULL",
                      (txn.committed_at, self.tenant, scope))
            c.execute("UPDATE serving.index_retry SET isolated=false, reason=replace(reason,'rebuild:','') WHERE tenant_id=%s"
                      " AND scope_id=%s AND tier=%s AND isolated", (self.tenant, scope, tier))
        c.execute("UPDATE canonical.key_inventory SET state='retired', unused_position=%s"
                  " WHERE tenant_id=%s AND subject_ref=%s AND key_kind='scope_index' AND state='live'"
                  " AND NOT rotation_target", (txn.position, self.tenant, scope))
        c.execute("UPDATE canonical.key_inventory SET rotation_target=false"
                  " WHERE tenant_id=%s AND subject_ref=%s AND key_kind='scope_index' AND key_version=%s",
                  (self.tenant, scope, version))
        c.execute("UPDATE canonical.index_rotation SET published=true"
                  " WHERE tenant_id=%s AND scope_id=%s AND key_version=%s", (self.tenant, scope, version))
        if self.hook is not None:
            self.hook("index_rotation.mid_publish")
        return "published"

    def _mark_ready(self, conn, scope, tier, version, lease):
        check = index.key_check(lease.use(self.clock), self.tenant, scope, version, tier)
        conn.execute(f"INSERT INTO {table(tier, 'ready')} (tenant_id, scope_id, key_version, key_check)"
                     " VALUES (%s,%s,%s,%s) ON CONFLICT (tenant_id, scope_id) DO UPDATE SET"
                     " key_version=excluded.key_version, key_check=excluded.key_check",
                     (self.tenant, scope, version, check))

    def pending_requests(self, conn):
        return sum(conn.execute(f"SELECT count(*) FROM {table(tier, 'rebuild')}"
                                " WHERE tenant_id = %s AND completed_at IS NULL", (self.tenant,)).fetchone()[0]
                   for tier in VERSIONS)

    def queue(self, scope, request_id, tier="E1") -> None:
        def enqueue(txn):
            c = txn.conn
            self.committer.require_local(c, scope=scope)
            queue = table(tier, "rebuild")
            binding = self._bind_request(txn, scope, request_id, "rebuild", tier=tier)
            if c.execute(f"SELECT 1 FROM {queue} WHERE request_id = %s AND tenant_id = %s AND scope_id = %s",
                         (request_id, self.tenant, scope)).fetchone():
                return                                  # a restore keeps the binding, not the job: then queue it again
            if tier == "A" and (not self.model_directory or embedding.policy(c, self.tenant, scope) is None):
                raise UpmsError("processor_ineligible")
            if self.pending_requests(c) >= REBUILD_QUEUE_LIMIT:
                raise UpmsError("processing_deferred", reason="queue_saturated")
            if not c.execute(f"INSERT INTO {queue} (request_id, tenant_id, scope_id) VALUES (%s,%s,%s)"
                             " ON CONFLICT DO NOTHING RETURNING 1", (request_id, self.tenant, scope)).fetchone():
                raise UpmsError("idempotency_conflict")
            staged = index.segments(c, self.tenant, scope, tier, "building")
            self.discard_pieces(txn, scope, tier, [seg for seg in staged
                                if tier != "A" or seg.version == self.served.identity])
            c.execute("UPDATE serving.index_retry SET attempts=0,isolated=false,retry_at='-infinity',"
                      " reason=replace(reason,'rebuild:','')"
                      " WHERE tenant_id=%s AND scope_id=%s AND tier=%s",
                      (self.tenant, scope, tier))
            if tier == "E1":            # spans whose language detection has stopped are due again (§8.3)
                c.execute("UPDATE canonical.span x SET language_retry_at=NULL FROM canonical.record r"
                          " WHERE (r.tenant_id, r.revision_id) = (x.tenant_id, x.revision_id) AND x.tenant_id=%s"
                          " AND r.home_scope=%s AND x.language_deferred IS NOT NULL AND x.language_retry_at='infinity'",
                          (self.tenant, scope))
            if binding is not None:
                self.committer._store_result(txn, result={"state": "pending"}, **binding)

        self.committer.internal(enqueue)

    def work(self, *, conn=None, now=None):
        processing = self._processing
        credit = processing is not None and processing.sweep_can_yield()
        with nullcontext(conn) if conn is not None else self._snapshot() as c:
            return [job for tier in VERSIONS for job in self.schedule(
                tier=tier, ranked=True, conn=c, now=now, sweep_credit=credit)]

    @staticmethod
    def lane(work, lane, *, held=()):
        # Hand the oldest job to ordinary only when the sweep has worker-time credit.
        # Otherwise the lanes never compete to lock the same batch.
        def age(job):
            return job["scope"] in held, job["oldest"], job["scope"], job.get("tier", "E1")

        waiting = [job for job in work if job["oldest"] is not None]
        oldest = min(waiting, key=age, default=None)
        if oldest is not None and oldest["scope"] not in held and oldest["requested"] == RETRIEVAL_WITH_CREDIT:
            oldest = None  # the sweep may yield its turn, not sweep a younger job
        if lane == "sweep":
            return [oldest] if oldest is not None else []
        order = {True: 0, RETRIEVAL: 1, RETRIEVAL_WITH_CREDIT: 1, False: 2}
        return sorted((job for job in work if job is not oldest),
                      key=lambda job: (job["scope"] in held, job.get("tier") == "A",
                                       order[job["requested"]],
                                       job.get("tier", "E1"), job["scope"]))

    def outstanding(self, conn, now, held=()):
        """For the status at ``now`` (D4 §20): what each lane has still to do, when a commit last can have ``ended`` work, and
        whether this is the ``first`` upmsd of the instance."""
        jobs = [job for tier in VERSIONS for job in self.schedule(tier=tier, ranked=True, conn=conn, status=True, now=now)]
        restored, ended = conn.execute(
            """SELECT (SELECT max(committed_at) FROM canonical.restore_record WHERE tenant_id = %(tenant)s),
                 greatest(to_timestamp(0), %(discarded)s, max(r.committed_at),
                   (SELECT max(committed_at) FROM canonical.tombstone WHERE tenant_id = %(tenant)s),
                   (SELECT max((done->>'committed_at')::timestamptz) FROM canonical.deletion,
                    jsonb_array_elements(surfaces) done WHERE tenant_id = %(tenant)s))
               FROM canonical.record r LEFT JOIN canonical.processing p USING (tenant_id, revision_id)
               LEFT JOIN canonical.control c USING (tenant_id, revision_id) WHERE r.tenant_id = %(tenant)s AND (
                 r.prior_revision IS NOT NULL OR p.invoker = 'indexer' AND p.outcome <> 'uncertain'
                 AND (p.outcome <> 'failed' OR p.configuration_ref = 'rebuild')     -- its last batch can fail
                 OR r.kind = 'control' AND c.reason_class IS DISTINCT FROM 'language_tag')""",
            {"tenant": self.tenant, "discarded": self.discarded}).fetchone()
        for job in jobs if restored is not None else ():
            (due, seen), rest = job["causes"]       # parts from after the backup are gone, and with them what they served
            job["causes"] = (restored, [*seen, "restored"]) if due is not None and due < restored else (due, seen), rest
            if job.get("overdue_since") is not None:
                job["overdue_since"] = max(job["overdue_since"], restored)
        return {"lanes": {lane: found for lane in ("ordinary", "sweep") if (found := self.lane(jobs, lane, held=held))},
                # Each start takes the next generation, and `upms init` took the first.
                "ended": ended, "first": self.committer.generation <= 2 and restored is None}

    def _waiting(self, conn, scope, tier, program, serving, barrier, damaged):
        args = {"tenant": self.tenant, "scope": scope, "tier": tier,
                "backed": [s.identity for s in serving if s.identity not in damaged]}
        queries = []
        for first, last, where, bindings in self._missing_places(conn, scope, tier, program, serving, barrier, retry=False):
            named = {f"p{len(args) + n}": value for n, value in enumerate((self.tenant, scope, first, last, *bindings))}
            args |= named
            queries.append(
                "SELECT s.revision_id AS rev, s.span_no AS no, s.commit_position AS at_position, s.committed_at,"
                " CASE WHEN %(tier)s = 'A' THEN 0 ELSE s.analysis_generation END AS generation"
                + (lexical.SURVIVING + where) % tuple(f"%({name})s" for name in named))
        due, marks, proven = conn.execute(WAITING.format(" UNION ALL ".join(queries)), args).fetchone()
        return (due, marks), proven

    def request_status(self, scope, request_id, tier="E1") -> str:
        with connect(self.committer.conninfo, autocommit=True) as c:
            row = c.execute(f"SELECT completed_at FROM {table(tier, 'rebuild')} WHERE request_id = %s"
                            " AND tenant_id = %s AND scope_id = %s", (request_id, self.tenant, scope)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return "published" if row[0] is not None else "pending"

    def rewind_scan(self, txn, scope, tier, version, first):
        # Keep the certified prefix before the earliest possible gap.
        txn.conn.execute(
            "UPDATE canonical.segment SET scan=jsonb_build_array(scan->0, %s::bigint, '', -1)"
            " WHERE tenant_id=%s AND scope_id=%s AND tier=%s AND state='published'"
            f" AND {VERSION_FIELD[tier]}=%s AND (scan->>1)::bigint >= %s",
            (first, self.tenant, scope, tier, version, first))

    def discard_pieces(self, txn, scope, tier, pieces):
        if pieces:
            self.discarded = txn.committed_at       # they can have been the last reason for a rebuild
            retire_parts(txn, scope, tier, pieces)

    def discard_batch(self, txn, scope, tier):
        self.discard_pieces(txn, scope, tier, index.segments(txn.conn, self.tenant, scope, tier, "building"))

    def purge_hold(self, conn, scope, tier, *, requested_rebuild=False):
        """The refusal of work that a purge holds back, or None."""
        if conn.execute("SELECT 1 FROM canonical.deletion WHERE tenant_id = %s AND state = 'purging'"
                        " AND barrier_cutoff ? %s LIMIT 1", (self.tenant, scope)).fetchone():
            return UpmsError("revision_conflict", reason="purge_priority")
        if tier == "A" and conn.execute(
                "SELECT 1 FROM serving.a_cleanup WHERE tenant_id = %s AND scope_id = %s"
                " UNION ALL SELECT 1 FROM serving.a_rewrite WHERE tenant_id = %s AND scope_id = %s LIMIT 1",
                (self.tenant, scope, self.tenant, scope)).fetchone():
            # An explicit rebuild can replace an old body whose wrap the
            # correction cannot open. Its inputs still honor the barrier.
            if not requested_rebuild or not _pending(conn, self.tenant, scope, tier):
                return UpmsError("processing_deferred", reason="purge_priority")

    def check_purge(self, *place, **options):
        if refusal := self.purge_hold(*place, **options):
            raise refusal

    def _epoch(self, conn, scope):
        row = conn.execute("SELECT barrier_epoch FROM canonical.epoch WHERE tenant_id=%s AND scope_id=%s",
                           (self.tenant, scope)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return row[0]

    @staticmethod
    def _cut(building, prior, key, default=2**63-1):
        return max((building[0].rebuild_cut if building else default,
                    *(seg.last for seg in prior if seg.key_version != key)))

    def _snapshot(self):
        conn = connect(self.committer.conninfo)
        conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        conn.read_only = True
        return conn

    def begin(self, scope, mode, tier="E1", embedding_version=1, *, due=False, sweep=False, acquired=None,
              register=None) -> Job:
        version = embedding.VERSIONS[embedding_version]
        program = version.identity if tier == "A" else VERSIONS[tier]
        # Global admission precedes planning so a reserve refusal also reclaims staging.
        try:
            if self.committer.disk is not None:
                self.committer.disk.require()
            with self._snapshot() as c:
                self.committer.check_open(scope)
                self.check_purge(c, scope, tier,
                                 requested_rebuild=mode == REBUILD and program == self.served.identity)
                barrier = self._epoch(c, scope)
                published, serving, live = self._catalog(c, scope, tier, program)
                rotation = _rotation(c, self.tenant, scope) if tier != "A" else None
                key = rotation[0] if mode == REBUILD and rotation else live
                if rotation and (mode == MERGE or mode == APPEND and not serving
                                 or mode == REBUILD and rotation[1 if tier == "E1" else 2]):
                    raise UpmsError("processing_deferred", reason="index_not_due")
                building = index.segments(c, self.tenant, scope, tier, "building")
                used = self._backed_stage(c, [s for s in building if s.version == program and s.key_version == key])
                if tier == "A" and mode != REBUILD and similarity.unbacked_parts(c, self.tenant, serving):
                    raise UpmsError("processing_deferred", reason="index_not_due")
                carry = ()
                cut = None
                requests = _pending(c, self.tenant, scope, tier)
                if sweep and mode == REBUILD and (serving or not published and tier != "A"):
                    raise UpmsError("processing_deferred", reason="index_not_due")
                priority = []
                if mode == MERGE:
                    carry = self._merge_pair(c, serving, force=not due)
                    if not carry:
                        raise UpmsError("processing_deferred", reason="merge_not_due")
                    spans = lexical.spans(c, self.tenant, scope, carry[0].first, max(s.last for s in carry))
                    assigned, _ = index.coverage(spans, carry)
                    selected = sorted({s.ref:s for rows in assigned.values() for s in rows}.values(),
                                      key=lambda s: (s.position, s.ref))
                    key = carry[0].key_version
                else:
                    if mode == REBUILD:
                        if due and REBUILD not in {m for m,_ in self._work(c, scope, tier, program)}:
                            raise UpmsError("processing_deferred", reason="index_not_due")
                        head, = c.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id=%s",
                                          (self.tenant,)).fetchone()
                        cut = self._cut(used, published, key, head)
                    else:
                        used = serving
                        if due and not serving and (published or tier == "A" and index.published(c, self.tenant, scope, tier)):
                            raise UpmsError("processing_deferred", reason="index_not_due")
                        if serving:
                            key = serving[0].key_version
                    missing = self._rebuild_missing if mode == REBUILD else self._missing
                    def take(limit, **options):
                        select = self._missing if options.get("seek") is False else missing
                        found = select(c, scope, tier, program, used, barrier, limit=limit, sweep=sweep,
                                       cut=cut if cut is not None else 2**63-1, **options)
                        return self._apart(c, scope, tier, program, found)

                    span_limit = self.batch_spans
                    if not sweep and not requests and (mode == APPEND or due and not serving):
                        priority = self._retrieval_batch(c, scope, tier, program, used, barrier, cut=cut)
                    # Reorder notes, in the same span order and batching as the sweep. E1 keeps each whole.
                    fill, selected = span_limit + (tier == "E1"), []
                    for note in dict.fromkeys(span.revision for span in priority):
                        selected += take(fill - len(selected), revision=note, seek=False)
                        if len(selected) >= fill:
                            break
                    selected = self._apart(c, scope, tier, program, selected) if priority else take(fill)
                    if tier == "E1":
                        selected = self._e1_batch(c, selected, span_limit, lambda first: take(
                            None, revision=first.revision, max_start=first.start + MAX_FILE_BYTES,
                            seek=not priority))
                    else:
                        selected = self._within_bytes(selected)
                    if not selected and (mode == APPEND or missing(
                            c, scope, tier, program, used, barrier, cut=cut, retry=False)):
                        raise UpmsError("processing_deferred", reason="index_not_due")
                catalog = tuple(s.identity for s in published)
                staged = tuple(s.identity for s in building)
                resume = {}
                selected_renderings = {span.revision for span in selected if span.original_revision is not None}
                for part in used:
                    if part.continuation:
                        revision, number, chunk, *window = part.continuation
                        if not part.windowed_renderings and revision in selected_renderings:
                            continue  # retained custody pointer for a predecessor rendering
                        ref = f"{revision}/{number}"
                        resume[ref] = max(resume.get(ref, (0, 0)), (chunk, window[0] if window else 0))
        except UpmsError as error:
            if error.code == "disk_reserve":
                self.committer.internal(lambda txn: self.discard_batch(txn, scope, tier), apart=True)
            raise

        def bind(txn):
            c = txn.conn
            self.committer.require_local(c, scope=scope)
            self.committer.check_open(scope)
            self.check_purge(c, scope, tier,
                             requested_rebuild=mode == REBUILD and program == self.served.identity)
            if acquired is not None:
                acquired()
            if self.committer.disk is not None:
                self.committer.disk.require()
            policy = embedding.policy(c, self.tenant, scope) if tier == "A" else None
            if tier == "A" and (not self.model_directory or policy is None):
                raise UpmsError("processor_ineligible")
            current_key = _key_row(c, self.tenant, "scope_index", scope) if tier != "A" else None
            owner, = c.execute("SELECT owner FROM canonical.scope WHERE tenant_id=%s AND scope_id=%s",
                               (self.tenant, scope)).fetchone()
            current_rotation = _rotation(c, self.tenant, scope) if tier != "A" else None
            if (current_rotation != rotation or self._epoch(c, scope) != barrier or self._published_ids(c, scope, tier, program) != catalog
                    or (current_key[1] if current_key else 1 if tier == "A" else None) != live or (mode == REBUILD and
                    (_pending(c, self.tenant, scope, tier) != requests or staged != tuple(
                        s.identity for s in index.segments(c, self.tenant, scope, tier, "building"))))):
                raise UpmsError("revision_conflict", reason="index_selection")
            bound_key = key or self._ensure_key(txn, scope)
            if mode == REBUILD:
                obsolete = [s for s in building if s not in used and (tier != "A" or
                            s.version == program or s.version not in {v.identity for v in embedding.VERSIONS.values()})]
                self.discard_pieces(txn, scope, tier, obsolete)
            positions = [span.position for span in selected]
            first = min(positions, default=min((s.first for s in carry), default=1))
            last = max(positions, default=txn.position - 1)
            selected_refs = tuple(span.ref for span in selected)
            if selected_refs and c.execute(
                    "SELECT count(*) FROM unnest(%s::text[],%s::integer[]) chosen(ref,no)"
                    " JOIN canonical.open_span s ON s.revision_id=chosen.ref AND s.span_no=chosen.no"
                    " WHERE s.tenant_id=%s", (*map(list, zip(*selected_refs)), self.tenant)).fetchone()[0] != len(selected_refs):
                raise UpmsError("revision_conflict", reason="index_selection")
            if priority and _pending(c, self.tenant, scope, tier):
                raise UpmsError("revision_conflict", reason="index_selection")
            units = {span.revision for span in selected}
            parents = {span.original_revision for span in selected if span.original_revision}
            rows = {rev: (cls, tags) for rev, cls, tags in c.execute(
                "SELECT revision_id, source_classes, restriction_tags FROM canonical.record"
                " WHERE tenant_id = %s AND home_scope = %s AND revision_id = ANY(%s)",
                (self.tenant, scope, list(units | parents)))}
            excluded = barred_units(c, self.tenant, tier, rows)
            inputs = {ref: value for ref, value in rows.items() if ref not in excluded}
            identity = self.new_segment_key_id(txn, scope) if tier == "A" else new_id()
            if tier == "A":
                self.retire_abandoned_a(txn, scope, keep=identity)
            manifest = new_id()
            renderings = {span.revision for span in selected if span.original_revision}
            processor = embedding.PROCESSOR if tier == "A" else "indexer"
            versions = ({"embedding": program, "model": version.model_hash, "tokenizer": version.tokenizer_hash}
                        if tier == "A" else {("analyzer" if tier == "E1" else "extractor"): program, "index_key": key})
            txn.insert("input_manifest", {
                "manifest_id": manifest, "processor_identity": processor, "versions": versions,
                "snapshot_position": txn.position - 1,
                "input_revisions": [
                    {"revision_id": ref, "source_classes": cls, "restriction_tags": tags,
                     **({"fields": (["a_vector"] if carry else ["edits"] if ref in renderings else
                                    ["payload", "channel", "heading_path"] if version.header_maximum else ["payload"])}
                        if tier == "A" else {})}
                    for ref, (cls, tags) in sorted(inputs.items())],
                **({"policy_refs": [str(policy)]} if tier == "A" else {}),
                "input_coverage": {"spans": sum(s.revision not in excluded for s in selected),
                                   "placement_fields": ["revision", "spans"] if tier == "A" else [],
                                   "carried_segments": [seg.identity for seg in carry] if tier == "A" else [],
                                   "excluded_count": len(excluded),
                                   "excluded": [{"revision_id": ref, "reason": "processor_ineligible" if tier == "A"
                                                 else "tags_unsatisfiable"} for ref in sorted(excluded)]}})
            job = Job(index.Segment(identity, scope, first, last, bound_key, program, tier=tier,
                                    span_ranges=index.span_ranges(selected_refs), rebuild_cut=cut,
                                    analysis_generations=index.analysis_generations(selected) if tier != "A" else None),
                      catalog, manifest, owner,
                      sorted({"M"}.union(*(set(row[0]) for row in inputs.values()))),
                      sorted(set().union(*(set(row[1]) for row in inputs.values()))), frozenset(inputs),
                      barrier, mode, txn.committed_at,
                      _pending(c, self.tenant, scope, tier) if mode == REBUILD and
                      (tier != "A" or program == self.served.identity) else (),
                      selected_refs, tuple(sorted(excluded)), carry,
                      () if priority else tuple((s.position, *s.ref) for s in selected),
                      tuple(s.identity for s in building if s in used), resume,
                      tuple(part for part in published if cut is not None and part.last <= cut),
                      crypto.Attempt(self.clock))
            if register is not None:
                register(txn, job)
            self._record(txn, job, identity, "uncertain")
            return job

        try:
            return self.committer.internal(bind)
        except UpmsError as error:
            if error.code == "disk_reserve":
                self.committer.internal(lambda txn: self.discard_batch(txn, scope, tier), apart=True)
            raise

    def _record(self, txn, job, identity, outcome, coverage=None):
        txn.insert("record", {"revision_id": identity, "logical_id": identity, "kind": "processing",
                              "home_scope": job.segment.scope, "owner": job.owner, "schema_version": 1,
                              "source_classes": job.classes, "restriction_tags": job.tags})
        txn.insert("processing", {
            "revision_id": identity,
            "processing_kind": {"E1": "e1_segment", "E2": "e2_rule_extraction", "A": "embedding"}[job.segment.tier],
            "invoker": "indexer",
            "input_manifest_ref": job.manifest, "program_version": job.segment.version,
            "configuration_ref": job.mode, "outcome": outcome, "started_at": job.started_at,
            **({"output_ref": job.segment.identity if outcome != "failed" else None, "completed_at": txn.committed_at,
                "output_coverage": coverage or {}}
               if outcome in ("completed", "partial", "failed") else {})})

    def _check_barrier(self, conn, job):
        scope = job.segment.scope
        if conn.execute("SELECT barrier_epoch FROM canonical.epoch WHERE tenant_id = %s AND scope_id = %s",
                        (self.tenant, scope)).fetchone() != (job.barrier,):
            raise UpmsError("revision_conflict", reason="e1_barrier")
        if job.segment.tier == "A" and embedding.policy(conn, self.tenant, scope) is None:
            raise UpmsError("processor_ineligible")

    def lease(self, job: Job, unit: str | None, prior=None, register=None) -> lexical.Lease:
        """Only keys for the bound attempt, and only against its barrier epoch. ``register`` runs the
        last check of that epoch and records the lease on this key, as one operation (§13.2)."""
        with self.committer.reading({job.segment.scope}), connect(self.committer.conninfo, autocommit=True) as c:
            self._check_barrier(c, job)
            if prior is not None:
                segment = next((segment for segment in job.carry if segment.identity == prior), None)
                if segment is None:
                    raise UpmsError("forbidden", reason="index_attempt")
                kind, subject, version = "segment", segment.identity, None
            elif unit is None:
                kind, subject, version = (("segment", job.segment.identity, None) if job.segment.tier == "A"
                                          else ("scope_index", job.segment.scope, job.segment.key_version))
            else:
                if unit not in job.units:
                    raise UpmsError("forbidden", reason="index_attempt")
                kind, subject, version = "unit_data", unit, None
            row = _key_row(c, self.tenant, kind, subject, version)
            lease = self._lease(row, subject)
            with lexical.statement_deadline(c, lease.deadline, self.clock):
                if register is None:
                    self._check_barrier(c, job)
                else:
                    register(lambda: self._check_barrier(c, job),
                             {"key_id": row[0], "version": row[1], "kind": kind, "until": lease.deadline})
            return lease

    def input_fields(self, job: Job, unit: str | None, offset: int) -> dict:
        if unit is None and job.segment.tier == "A":
            with connect(self.committer.conninfo, autocommit=True) as conn:
                self._check_barrier(conn, job)
            return self._field_page({"selected": list(dict.fromkeys(ref for ref, _ in job.selected if ref not in job.excluded)),
                                     "excluded": job.excluded,
                                     "carry": [asdict(seg) for seg in job.carry],
                                     "body_cap": self.body_cap or similarity.MAX_BODY_BYTES}, offset)
        if unit is None and job.segment.tier == "E2":
            # The units left out of this E2 segment (R8-2); identities only.
            with connect(self.committer.conninfo, autocommit=True) as conn:
                self._check_barrier(conn, job)
            return self._field_page({"excluded": job.excluded}, offset)
        if job.segment.tier not in ("E1", "E2", "A") or unit not in job.units:
            raise UpmsError("forbidden", reason="index_attempt")
        # The connection can obtain these fields only after begin committed its manifest.
        with self.committer.reading({job.segment.scope}), connect(self.committer.conninfo, autocommit=True) as c:
            with c.transaction():
                c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                self._check_barrier(c, job)
                if job.segment.tier == "A":
                    return self._field_page(self._a_fields(c, job, unit), offset)
                if job.segment.tier == "E1":
                    gaps, complete = borders.gap_maps(c, self.tenant, [unit]).get(unit, ([], False))
                    return self._field_page({"gaps": gaps, "complete": complete}, offset)
                tags, declarations = e2.fields(c, self.tenant, unit)
                hidden = barred_units(c, self.tenant, "E2", [ref for _, _, ref, _ in declarations])
                sealed = c.execute("SELECT sealed FROM canonical.rendering WHERE tenant_id = %s AND revision_id = %s",
                                   (self.tenant, unit)).fetchone()
                lease = self.unit_key(c, unit)
                try:
                    values = [[no, *e2._declaration(self.tenant, unit, no, kind, ref, body, lease.use(self.clock))]
                              for no, kind, ref, body in declarations if kind != "none" and ref not in hidden]
                    insertions = []
                    if sealed is not None:
                        edit = rendering.open_field(lease.use(self.clock), self.tenant, unit, "rendering", sealed[0])
                        insertions = [[a, b - a] for a, b in rendering.insertion_ranges(edit["edits"])]
                        del edit
                    lease.use(self.clock)
                except (InvalidTag, ValueError, KeyError, TypeError):
                    raise UpmsError("payload_unavailable", reason="extraction_input") from None
        return self._field_page({
            "tags": tags,
            "declarations": values,
            "insertions": insertions,
        }, offset)

    def _a_fields(self, conn, job, unit):
        tenant = self.tenant
        source = conn.execute("SELECT of_revision, of_span FROM canonical.rendering"
                              " WHERE tenant_id = %s AND revision_id = %s", (tenant, unit)).fetchone()
        original = source[0] if source else unit
        if original not in job.units:
            raise UpmsError("forbidden", reason="index_attempt")
        row = conn.execute("SELECT channel, payload_ref FROM canonical.event"
                           " WHERE tenant_id = %s AND revision_id = %s", (tenant, original)).fetchone()
        if row is None:
            raise UpmsError("payload_unavailable", reason="embedding_dependency")
        channel, payload = row
        spans = conn.execute("SELECT s.span_no, s.byte_start, s.byte_end FROM canonical.open_span s"
                             f" WHERE s.tenant_id = %s AND s.revision_id = %s AND {checkpoint.retrieval_span()}"
                             " ORDER BY s.span_no",
                             (tenant, original)).fetchall()
        fields = {"payload": payload, "revision": original, "spans": spans, "edits": []}
        if job.segment.version == embedding.VERSIONS[2].identity:
            fields["channel"] = channel
        if source:
            bound = next((span for span in spans if span[0] == source[1]), None)
            if bound is None:
                raise UpmsError("payload_unavailable", reason="embedding_dependency")
            _, begin, end = bound
            stub = lexical.Span(unit, 0, 0, "", 0, 0, "und", None)
            fields["edits"] = [[begin + item["insert_at"], item["text"], end] for item in self.read_edits(conn, stub)]
        return fields

    @staticmethod
    def _field_page(fields, offset):
        encoded = canonical.dumps(fields)
        end = offset + FIELD_PAGE_BYTES
        if offset >= len(encoded):
            raise UpmsError("plan_invalid", reason="index_fields_offset")
        return {"chunk": encoded[offset:end].hex(), "next_offset": end if end < len(encoded) else None}

    def admit_staging(self, need: int):
        if self.committer.disk is not None:
            return self.committer.disk.staging(need)
        return nullcontext()

    def _readable_stage(self, conn, pending):
        # A fresh authenticated read distinguishes a persistent hole from an
        # outage that began after the other pieces were staged. Stay outside
        # the commit lock, and use only inputs that the tier could process.
        tried = set()
        staged = [(part, *entry) for part in pending for entry in (part.span_ranges or {}).items()]
        if not staged:
            return False
        place = staged[0][0].scope, staged[0][0].tier
        staged.sort(key=lambda entry: entry[1])
        start = bisect_right(staged, self.peer_cursor.get(place, ""), key=lambda entry: entry[1])
        deadline = self.clock() + PEER_CHECK_SECONDS
        for offset in range(len(staged)):
            part, revision, ranges = staged[(start + offset) % len(staged)]
            if revision in tried or barred_units(conn, self.tenant, part.tier, [revision]):
                continue
            rows = lexical.spans(conn, self.tenant, part.scope, part.first, part.last, revision=revision,
                                 where=" AND s.span_no=%s", bindings=(ranges[0][0],), limit=1)
            if not rows or part.tier == "A" and rows[0].original_revision:
                continue
            tried.add(revision)
            try:
                self.read(conn, rows[0])
                self.peer_cursor.pop(place, None)
                return True
            except (UpmsError, OSError):
                if len(tried) >= 4 and self.clock() >= deadline:
                    # Continue after these failures on the next check, even if parts were replaced.
                    self.peer_cursor[place] = revision
                    return False
        self.peer_cursor.pop(place, None)
        return False

    def _unreadable_at_switch(self, conn, span):
        try:
            self.read(conn, span)
        except UpmsError as error:
            return error.code == "payload_unavailable"
        except OSError:
            return True
        return False

    def _rotation_peer(self, conn, scope, tier, rotation, barrier, *, check_text=False):
        other = "E2" if tier == "E1" else "E1"
        staged = [part for part in index.segments(conn, self.tenant, scope, other, "building")
                  if part.key_version == rotation[0]] if rotation[2 if tier == "E1" else 1] else []
        stale = False
        if check_text and staged:
            basis = (conn, scope, other, staged[0].version, staged, barrier)
            cut = max(part.rebuild_cut for part in staged)
            holes = self._missing(*basis, cut=cut, retry=False, seek=False, limit=None)
            stale = bool(holes) and (self._rebuild_missing(*basis, cut=cut, retry=False, persistent=True)
                                     or not self._readable_stage(conn, staged)
                                     or any(not self._unreadable_at_switch(conn, span) for span in holes))
        return other, staged, stale

    def publish(self, job: Job, skipped=(), *, failed=(), deferred=(), continuation=None, acquired=None) -> str:
        seg = job.segment
        tier = seg.tier
        body, ready, rebuild = (table(tier, part) for part in ("body", "ready", "rebuild"))
        selected = set(job.selected)
        reasons = {(ref, no): reason for ref, no, reason in failed}
        if job.mode == MERGE:                       # it takes all of its parts, or it failed
            reasons.update((tuple(ref), "key_deadline") for ref in deferred)
            deferred = ()
        failed, deferred = set(reasons), set(map(tuple, deferred))
        if not (failed | deferred) <= selected or failed & deferred:
            raise UpmsError("forbidden", reason="index_attempt")
        covered = selected - failed - deferred
        if continuation is not None and (tier != "A" or tuple(continuation[:2]) not in deferred):
            raise UpmsError("forbidden", reason="index_attempt")
        # The seek point only certifies ordered inputs handled or placed on the
        # retry list, stopping before the first deferred input.
        scan = max((part.scan for part in job.carry if part.scan and part.scan[0] == job.barrier), default=None)
        if job.mode != MERGE:
            for order in job.order:
                if order[1:] in deferred:
                    break
                scan = max(scan or [], [job.barrier, *order])       # what failed before comes after fresh ones
        generations = {rev: kept for rev, entries in (seg.analysis_generations or {}).items()
                       if (kept := {no: gen for no, gen in entries.items() if (rev, int(no)) in covered})}
        output = replace(seg, span_ranges=index.span_ranges(covered), scan=scan, continuation=continuation,
                         analysis_generations=generations or None)
        complete = False
        partial = False
        peer_proof = None
        if job.mode == REBUILD:
            with self.committer.reading({seg.scope}), self._snapshot() as c:       # the reader before its snapshot
                pending = [p for p in index.segments(c, self.tenant, seg.scope, tier, "building")
                           if p.identity in job.building]
                complete = not self._rebuild_missing(c, seg.scope, tier, seg.version, pending, job.barrier,
                                                     cut=seg.rebuild_cut, retry=False, exclude=covered)
                if not complete and (covered or pending) and all(
                        reason in TEXT_OPEN_FAILURES for reason in reasons.values()):
                    # Open a peer at this check, even if the current worker just indexed it.
                    isolated = self._readable_stage(c, [*pending, output])
                    recurring = set(c.execute(
                        "SELECT revision_id,span_no FROM serving.index_retry"
                        " WHERE tenant_id=%s AND scope_id=%s AND tier=%s AND program=%s AND attempts >= 1"
                        " AND isolated AND reason = ANY(%s)"
                        " AND (revision_id,span_no) IN (SELECT * FROM unnest(%s::text[],%s::integer[]))",
                        (self.tenant, seg.scope, tier, seg.version, REBUILD_TEXT_FAILURES,
                         *map(list, zip(*failed))))) if isolated and failed else set()
                    partial = isolated and not self._rebuild_missing(
                        c, seg.scope, tier, seg.version, pending, job.barrier, cut=seg.rebuild_cut,
                        retry=False, persistent=True, exclude=covered | recurring)
                    if partial:
                        holes = self._missing(c, seg.scope, tier, seg.version, pending, job.barrier,
                                              cut=seg.rebuild_cut, retry=False, seek=False, exclude=covered, limit=None)
                        partial = all(self._unreadable_at_switch(c, span) for span in holes)
                    complete = partial
                if complete and tier != "A":
                    rotation = _rotation(c, self.tenant, seg.scope)
                    if rotation and rotation[0] == seg.key_version:
                        _, peer, stale = self._rotation_peer(c, seg.scope, tier, rotation, job.barrier, check_text=True)
                        peer_proof = tuple(part.identity for part in peer), stale
        wrote = bool(covered or continuation or not selected)
        merged_bad = job.mode == MERGE and bool(failed)
        if merged_bad:
            wrote = False
            covered = set()

        def publish_(txn):
            c = txn.conn
            if acquired is not None:
                acquired()
            self._check_barrier(c, job)
            self.check_purge(c, seg.scope, tier,
                             requested_rebuild=job.mode == REBUILD and seg.version == self.served.identity)
            if self.committer.disk is not None:
                self.committer.disk.require()
            if self._published_ids(c, seg.scope, tier, seg.version) != job.prior:
                raise UpmsError("revision_conflict", reason="e1_publication")
            if tier != "A":
                live = _key_row(c, self.tenant, "scope_index", seg.scope)
                rotation = _rotation(c, self.tenant, seg.scope)
                rotating = bool(rotation and seg.key_version == rotation[0] and job.mode == REBUILD)
                if rotation and job.mode != APPEND and not rotating:
                    raise UpmsError("revision_conflict", reason="e1_publication")
                if not rotating and (not live or seg.key_version != live[1]) and (
                        job.mode != APPEND or _ready(c, self.tenant, seg.scope, tier) != (seg.key_version,)):
                    raise UpmsError("revision_conflict", reason="e1_publication")
                lease = self.index_key(c, seg.scope, seg.key_version)
                lease.use(self.clock)
            pending = []
            if job.mode == REBUILD:
                pending = [p for p in index.segments(c, self.tenant, seg.scope, tier, "building")
                           if p.version == seg.version and p.key_version == seg.key_version]
                if (tuple(p.identity for p in pending) != job.building or
                        (tier != "A" or seg.version == self.served.identity) and
                        _pending(c, self.tenant, seg.scope, tier) != job.requests):
                    raise UpmsError("revision_conflict", reason="index_selection")
                if similarity.unbacked_parts(c, self.tenant, pending):
                    raise UpmsError("revision_conflict", reason="index_selection")
            self._record_failures(c, job, reasons, covered if job.mode != REBUILD else ())
            if tier == "A" and self.hook is not None:
                self.hook("segment.mid_publish")
            if wrote:
                if tier == "A" and _key_row(c, self.tenant, "segment", output.identity) is None:
                    raise UpmsError("revision_conflict", reason="e1_publication")
                self._insert_segment(txn, self._receipt(c, output, body, enforce_cap=tier == "A"),
                                     "building" if job.mode == REBUILD else "published")
            coverage = (self._embedding_coverage(c, seg, selected, covered, job.excluded, skipped)
                        if tier == "A" else {})
            if failed:
                coverage["failed_spans"] = [list(ref) for ref in sorted(failed)]
                coverage["failure_reasons"] = [[*ref, reasons[ref]] for ref in sorted(failed)]
            outcome = "failed" if not wrote else "partial" if failed or deferred else "completed"
            if coverage:
                self._record(txn, job, new_id(), outcome, coverage)
            else:
                self._record(txn, job, new_id(), outcome)
            drop_bodies(c, self.tenant, tier, [seg.scope])          # among them this one's, if it wrote no part
            if not wrote:
                if tier == "A":
                    retire_segment_keys(txn, [seg.identity])
                if not complete or not pending:
                    return "failed"
            if job.mode == REBUILD:
                # The tier worker lock and the catalog, request and barrier
                # checks preserve the proof, including the retries just recorded.
                if not complete:
                    return "staged"
                # Clear only retries handled by the replacement. Its holes still
                # need their reason, backoff and durable seek-prefix entries.
                replacements = [part.identity for part in pending] + ([output.identity] if wrote else [])
                c.execute("DELETE FROM serving.index_retry w USING canonical.span s"
                          " WHERE w.tenant_id=%s AND w.scope_id=%s AND w.tier=%s AND w.program=%s"
                          " AND (s.tenant_id,s.revision_id,s.span_no)=(w.tenant_id,w.revision_id,w.span_no)"
                          " AND s.commit_position <= %s AND (NOT %s OR EXISTS ("
                          " SELECT 1 FROM canonical.segment p WHERE p.segment_id = ANY(%s)"
                          " AND EXISTS (SELECT 1 FROM jsonb_array_elements(p.span_ranges->w.revision_id) run"
                          " WHERE w.span_no >= (run->>0)::int AND w.span_no < (run->>1)::int)))",
                          (self.tenant, seg.scope, tier, seg.version, seg.rebuild_cut, partial, replacements))
                if tier != "A" and rotating:            # with a proven hole too, as any rebuild (D4 §§9.5, 9.6; F-CE-02)
                    other, peer, _ = self._rotation_peer(c, seg.scope, tier, rotation, job.barrier)
                    if peer_proof is None or tuple(part.identity for part in peer) != peer_proof[0]:
                        raise UpmsError("revision_conflict", reason="index_selection")
                    if peer_proof[1]:
                        self.discard_pieces(txn, seg.scope, other, peer)
                    return self._publish_rotation(txn, seg.scope, tier, seg.key_version)
                c.execute("UPDATE serving.index_retry SET isolated=false, reason=replace(reason,'rebuild:','') WHERE tenant_id=%s"
                          " AND scope_id=%s AND tier=%s AND program=%s AND isolated",
                          (self.tenant, seg.scope, tier, seg.version))
                replaced = job.retiring
                if tier == "A":
                    old = index.published(c, self.tenant, seg.scope, tier)
                    old = [part for part in old if part.version == seg.version]
                    lost = similarity.stream_closure(old, similarity.unbacked_parts(c, self.tenant, old))
                    retiring = {part.identity for part in replaced}
                    backed = [part for part in old if part.identity not in lost]
                    keep = {part.identity for part in backed if part.identity not in retiring}
                    if partial:
                        holes = self._missing(c, seg.scope, tier, seg.version, pending, job.barrier,
                                              cut=seg.rebuild_cut, retry=False, exclude=covered, seek=False, limit=None)
                        revisions = {span.revision for span in holes}
                        keep.update(part.identity for part in backed if (
                            (part.span_ranges is None and any(part.first <= span.position <= part.last for span in holes))
                            or revisions.intersection(part.span_ranges or {})
                            or part.continuation and part.continuation[0] in revisions))
                    keep = similarity.stream_closure(backed, keep, prefixes=True)
                    replaced = [part for part in old if part.identity not in keep]
                    first_lost = min((part.first for part in replaced if part.last > seg.rebuild_cut), default=None)
                self.discard_pieces(txn, seg.scope, tier, replaced)
                if tier == "A" and first_lost is not None:
                    self.rewind_scan(txn, seg.scope, tier, seg.version, max(first_lost, seg.rebuild_cut + 1))
                c.execute("UPDATE canonical.segment SET state = 'published' WHERE tenant_id = %s AND segment_id = ANY(%s)",
                          (self.tenant, replacements))
            elif job.mode == MERGE:
                self.discard_pieces(txn, seg.scope, tier, job.carry)

            if tier == "A":
                c.execute(f"INSERT INTO {ready} (tenant_id, scope_id, embedding_version)"
                          " VALUES (%s,%s,%s) ON CONFLICT DO NOTHING", (self.tenant, seg.scope, seg.version))
            else:
                self._mark_ready(c, seg.scope, tier, seg.key_version, lease)
                if rotation and job.mode == APPEND:
                    reset_rotation_tier(txn, seg.scope, tier, {rotation[0]})
            if job.requests:
                c.execute(f"UPDATE {rebuild} SET completed_at = %s WHERE tenant_id = %s AND scope_id = %s"
                          " AND request_id = ANY(%s)",
                          (txn.committed_at, self.tenant, seg.scope, list(job.requests)))
            return "published"

        attempt = job.attempt if wrote else crypto.Attempt(self.clock)      # a failure takes nothing from the batch

        try:
            with self.committer.key_cache.attempt(attempt):
                state = self.committer.internal(publish_)
            if state in ("published", "staged") and self._retrieval:
                # A coverage is independent of the span's analysis generation.
                self._forget_retrieval(seg.scope, tier, seg.version,
                                       ((ref, None if tier == "A" else generations.get(ref[0], {}).get(str(ref[1]), 0))
                                        for ref in covered))
            return state
        except UpmsError as error:
            if isinstance(error, crypto.LeaseEnded) and wrote and selected:
                # Nothing was published. After a pause its spans come again in smaller batches (``_apart``).
                return self.publish(job, failed=[(*ref, "key_deadline") for ref in selected], acquired=acquired)
            if error.code == "disk_reserve":
                self.committer.internal(lambda txn: self.discard_batch(txn, seg.scope, tier), apart=True)
            raise

    def _insert_segment(self, txn, seg, state):
        txn.insert("segment", {"segment_id": seg.identity, "scope_id": seg.scope,
                               "first_position": seg.first, "covered_watermark": seg.last, "tier": seg.tier,
                               "index_key_version": seg.key_version, VERSION_FIELD[seg.tier]: seg.version,
                               "state": state, "summary_ref": seg.summary_ref, "stats_ref": seg.stats_ref,
                               "span_ranges": Jsonb(seg.span_ranges), "rebuild_cut": seg.rebuild_cut,
                               "analysis_generations": Jsonb(seg.analysis_generations),
                               "windowed_renderings": seg.tier == "A" and seg.windowed_renderings,
                               "scan": Jsonb(seg.scan), "continuation": Jsonb(seg.continuation),
                               "span_count": sum(hi-lo for runs in seg.span_ranges.values() for lo,hi in runs)})

    def abandoned(self, job):
        """The process of ``job``'s worker ended; its attempt stays uncertain (D4 §9.2). Once says
        nothing of the input, so the spans can be retried at once, and what is known of them stays. A
        batch of several that ends its worker again is only divided (``_apart``): nothing says which span
        did it. One span alone waits then, twice as long each time, as a failed one does."""
        def mark(txn):
            self._check_barrier(txn.conn, job)
            seg = job.segment
            again = ("(serving.index_retry.isolated OR serving.index_retry.reason LIKE '%%worker_lost')"
                     if len(job.selected) == 1 else "false")
            with txn.conn.cursor() as cur:
                cur.executemany(
                    "INSERT INTO serving.index_retry VALUES (%s,%s,%s,%s,%s,%s,0,statement_timestamp(),'worker_lost',false)"
                    " ON CONFLICT (tenant_id,scope_id,tier,program,revision_id,span_no) DO UPDATE SET"
                    " reason = serving.index_retry.reason || CASE WHEN serving.index_retry.isolated OR serving.index_retry.reason"
                    " LIKE '%%worker_lost,worker_lost,worker_lost' THEN '' ELSE ',worker_lost' END,"
                    f" attempts = CASE WHEN {again} AND NOT serving.index_retry.isolated"
                    " THEN least(serving.index_retry.attempts + 1, 9)"
                    " ELSE serving.index_retry.attempts END,"
                    f" retry_at = CASE WHEN {again} THEN statement_timestamp() + interval '1 second' *"
                    " power(2, least(serving.index_retry.attempts, 8)) ELSE serving.index_retry.retry_at END",
                    [(self.tenant, seg.scope, seg.tier, seg.version, *ref) for ref in job.selected])

        self.committer.internal(mark)

    def _record_failures(self, conn, job, failed, covered):
        seg = job.segment
        binding = (self.tenant, seg.scope, seg.tier, seg.version)
        if covered:
            conn.execute("DELETE FROM serving.index_retry WHERE tenant_id = %s AND scope_id = %s"
                         " AND tier = %s AND program = %s AND (revision_id, span_no) IN"
                         " (SELECT * FROM unnest(%s::text[], %s::integer[]))",
                         (*binding, *map(list, zip(*covered))))
        if not failed:
            return
        with conn.cursor() as cur:
            # Earlier binaries used the flag without recording retry provenance.
            # The reason also identifies failures that were counted under this rebuild's rule.
            cur.executemany("INSERT INTO serving.index_retry VALUES (%s,%s,%s,%s,%s,%s,1,"
                            " statement_timestamp() + interval '1 second', %s,%s)"
                            " ON CONFLICT (tenant_id,scope_id,tier,program,revision_id,span_no)"
                            " DO UPDATE SET attempts = CASE WHEN excluded.isolated"
                            " AND (NOT serving.index_retry.isolated OR serving.index_retry.reason <> ALL(%s))"
                            " THEN 1 WHEN serving.index_retry.isolated AND NOT excluded.isolated"
                            " THEN serving.index_retry.attempts ELSE least(serving.index_retry.attempts + 1, 9) END,"
                            " reason = CASE WHEN serving.index_retry.isolated AND NOT excluded.isolated"
                            " THEN serving.index_retry.reason ELSE excluded.reason END,"
                            " isolated = serving.index_retry.isolated OR excluded.isolated,"
                            " retry_at = statement_timestamp() + interval '1 second' *"
                            " power(2, least(serving.index_retry.attempts, 8))",
                            [(*binding, *ref, ("rebuild:" if qualifies else "") + reason, qualifies, REBUILD_TEXT_FAILURES)
                             for ref, reason in failed.items()
                             for qualifies in (job.mode == REBUILD and reason in TEXT_OPEN_FAILURES,)])

    def _receipt(self, conn, segment, body, *, enforce_cap):
        refs = conn.execute(
            "SELECT encode(sha256(summary), 'hex'), encode(sha256(statistics), 'hex'), octet_length(postings)"
            f" FROM {body} WHERE tenant_id = %s AND scope_id = %s AND segment_id = %s FOR SHARE",
            (self.tenant, segment.scope, segment.identity)).fetchone()
        if refs is None or None in refs:
            raise UpmsError("revision_conflict", reason="e1_staging")
        if enforce_cap and refs[2] > (self.body_cap or similarity.MAX_BODY_BYTES):
            raise UpmsError("processing_deferred", reason="embedding_segment_full")
        return replace(segment, summary_ref=refs[0], stats_ref=refs[1])

    @staticmethod
    def _validate_skipped(selected, skipped):
        selected = set(selected)
        if any(ref not in selected for ref, _ in skipped):
            raise UpmsError("forbidden", reason="index_attempt")

    def _embedding_coverage(self, conn, seg, selected, covered, excluded, skipped):
        self._validate_skipped({ref for ref, _ in selected}, skipped)
        identity = (self.tenant, seg.scope, seg.version)
        # A batch or a merge covering a span does not prove all its vectors
        # exist. Retain a length skip for this immutable revision and identity.
        conn.execute("DELETE FROM serving.a_unprocessed WHERE tenant_id = %s AND scope_id = %s"
                     " AND embedding_version = %s AND revision_id = ANY(%s)"
                     " AND reason <> 'embedding_input_too_long'", (*identity, list({ref for ref, _ in covered})))
        unprocessed = {ref: "processor_ineligible" for ref in excluded}
        unprocessed.update({ref: "embedding_input_too_long" for ref, _ in skipped})
        if unprocessed:
            with conn.cursor() as cur:
                cur.executemany("INSERT INTO serving.a_unprocessed"
                                " (tenant_id, scope_id, embedding_version, revision_id, reason)"
                                " VALUES (%s,%s,%s,%s,%s) ON CONFLICT"
                                " (tenant_id, scope_id, embedding_version, revision_id)"
                                " DO UPDATE SET reason = excluded.reason",
                                [(*identity, ref, reason) for ref, reason in unprocessed.items()])
        return {"unprocessed": [{"revision_id": ref, "chunk_no": number, "reason": "embedding_input_too_long"}
                                for ref, number in skipped]}
