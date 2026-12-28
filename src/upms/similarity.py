"""A tier data, exact flat scoring and version-safe segment reads."""
from __future__ import annotations

from dataclasses import dataclass, replace
import json
import struct
import time

from cryptography.exceptions import InvalidTag

from . import canonical, chunks, crypto, embedding, index, lexical
from .errors import UpmsError
from .segment_cache import Copy

_LENGTH = struct.Struct(">I")
_FORMAT = 1
MAX_BODY_BYTES = 128 << 20


class DamagedBody(UpmsError):
    def __init__(self):
        super().__init__("payload_unavailable", reason="embedding_segment")


def unbacked_parts(conn, tenant, parts):
    """Parts of one tier with no complete body or, for A, no live segment key in this snapshot."""
    ids = {part.identity: part.tier for part in parts}
    if not ids:
        return set()
    tier, = set(ids.values())
    return ids.keys() - {ref for ref, in conn.execute(
        f"SELECT b.segment_id FROM serving.{tier.lower()}_body b WHERE b.tenant_id=%s AND b.segment_id=ANY(%s)"
        " AND b.summary IS NOT NULL AND b.statistics IS NOT NULL" + (
            " AND EXISTS (SELECT 1 FROM canonical.key_inventory k WHERE k.tenant_id=b.tenant_id"
            " AND k.key_kind='segment' AND k.subject_ref=b.segment_id AND k.state='live'"
            " AND k.wrapped_key IS NOT NULL)" if tier == "A" else ""), (tenant, list(ids)))}


def stream_closure(parts, seeds, *, prefixes=False):
    """A completion mark depends on the parts that supplied its prefix.

    Keep the prefixes of a retained tail, or discard the tails of a lost
    prefix. Old catalogs do not identify which copy supplied the prefix, so
    treat all parts touching that split owner as possible dependencies.
    """
    included = set(seeds)
    streams = {}
    for part in parts:
        if part.continuation:
            revision, number = part.continuation[:2]
            heads, tails = streams.setdefault((part.version, revision), {}).setdefault(number, (set(), set()))
            heads.add(part.identity)
            tails.add(part.identity)
    if not included or not streams:
        return included
    for part in parts:
        for revision in part.span_ranges or ():
            for number, (_, tails) in streams.get((part.version, revision), {}).items():
                if index.covers_ref(part, (revision, number)):
                    tails.add(part.identity)
    links, groups = {}, []
    for owners in streams.values():
        for heads, tails in owners.values():
            start, end = (tails, heads) if prefixes else (heads, tails)
            for identity in start:
                links.setdefault(identity, []).append(len(groups))
            groups.append(end)
    pending = list(included)
    while pending:
        for group in links.get(pending.pop(), ()):
            unseen = groups[group] - included
            groups[group].clear()
            pending.extend(unseen)
            included.update(unseen)
    return included


@dataclass(frozen=True)
class Locator:
    revision: str
    chunk: int
    start: int
    end: int
    spans: tuple[tuple[int, int, int], ...]
    region: int
    representation: str
    version: int
    rendering: str | None = None
    window: int = 0

    def survives(self, surviving):
        return (all((self.revision, number) in surviving for number, _, _ in self.spans)
                and (self.rendering is None or (self.rendering, 0) in surviving))

    def data(self):
        return [self.revision, self.chunk, self.start, self.end, self.spans, self.region,
                self.representation, self.version, self.rendering, *([self.window] if self.window else [])]


def render_chunk(raw, start, end, edits):
    covered = [(at, insertion) for at, insertion, span_end in edits
               if start <= at < end or at == span_end == end]
    parts = []
    for at, insertion in covered:
        parts.extend((raw[start:at], insertion.encode("utf-8")))
        start = at
    return b"".join((*parts, raw[start:end]))


def vector_inputs(model, raw, revision, spans, channel, version, *, checkpoint=False,
                  rendering=None, rendering_span=None, edits=()):
    """Yield locators and exact model inputs, with rendering bytes inserted into original chunks."""
    split = chunks.checkpoint_chunks if checkpoint else chunks.split
    for chunk in split(model, raw, spans, version):
        text = raw[chunk.start:chunk.end]
        if rendering is not None:
            if not any(number == rendering_span for number, _, _ in chunk.spans):
                continue
            text = render_chunk(raw, chunk.start, chunk.end, edits)
        locator = Locator(revision, chunk.number, chunk.start, chunk.end, chunk.spans, chunk.region,
                          "rendering" if rendering else "original", version.number, rendering)
        if rendering is not None and model.count(version.body(text.decode())) > version.maximum:
            for window, (start, end) in enumerate(chunks.byte_windows(model, text, version)):
                yield replace(locator, window=window), text[start:end].decode(), chunk.headings
        else:
            yield locator, text.decode(), chunk.headings


def sealed_size(locator):
    return _LENGTH.size + 1 + crypto.NONCE_BYTES + 16 + embedding.DIMENSIONS * 4 + len(canonical.dumps(locator.data()))


def _seal_vector(tenant, segment, key, locator, vector, number):
    raw = vector.tobytes()
    if len(raw) != embedding.DIMENSIONS * 4:
        raise ValueError("invalid vector length")
    data = raw + canonical.dumps(locator.data())
    return crypto.seal(key() if callable(key) else key, tenant, segment.identity,
                       segment.associated_data(f"vector/{number}"), data)


class Builder:
    """Only sealed vectors accumulate across unit leases."""
    def __init__(self, tenant, segment, *, cap=None):
        self.tenant, self.segment = tenant, segment
        self.body = bytearray([_FORMAT])
        self.count = 0
        self.cap = cap

    def add(self, locator, vector, key):
        sealed = _seal_vector(self.tenant, self.segment, key, locator, vector, self.count)
        if len(self.body) + _LENGTH.size + len(sealed) > (self.cap or MAX_BODY_BYTES):
            raise UpmsError("processing_deferred", reason="embedding_segment_full")
        self.body.extend(_LENGTH.pack(len(sealed)))
        self.body.extend(sealed)
        self.count += 1

    def seal(self, key):
        """Check a live key after preparing each body, including the vector digest."""
        summary = index.encode(self.tenant, self.segment, index.SUMMARY, key,
                               {"body_digest": index.digest(self.body)})
        stats = index.encode(self.tenant, self.segment, index.STATISTICS, key, {"vectors": self.count})
        return bytes(self.body), summary, stats


def segment_body(conn, tenant, segment):
    return conn.execute(
        "SELECT postings, summary, statistics FROM serving.a_body"
        " WHERE tenant_id = %s AND scope_id = %s AND segment_id = %s",
        (tenant, segment.scope, segment.identity)).fetchone()


def vectors(tenant, segment, parts, lease, clock):
    """Verify a sealed immutable body and yield one decrypted vector at a time."""
    import numpy as np

    body, summary, stats = parts
    try:
        lease.use(clock)
        if not body or body[0] != _FORMAT:
            raise ValueError("unknown vector format")
        if index.digest(summary) != segment.summary_ref or index.digest(stats) != segment.stats_ref:
            raise ValueError("vector catalog mismatch")
        desc = index.decode(tenant, segment, index.SUMMARY, lease.use(clock), summary)
        count = index.decode(tenant, segment, index.STATISTICS, lease.use(clock), stats)["vectors"]
        if desc["body_digest"] != index.digest(body) or type(count) is not int or count < 0:
            raise ValueError("invalid vector catalog")
        pos = 1
        for number in range(count):
            size, = _LENGTH.unpack_from(body, pos)
            pos += _LENGTH.size
            if not size or pos + size > len(body):
                raise ValueError("invalid vector extent")
            raw = crypto.open_sealed(lease.use(clock), tenant, segment.identity,
                                     segment.associated_data(f"vector/{number}"), body[pos:pos + size])
            pos += size
            split = embedding.DIMENSIONS * 4
            meta = json.loads(raw[split:])
            meta[4] = tuple(tuple(span) for span in meta[4])
            locator = Locator(*meta)
            # Purge also rewrites segments of identities no longer built. Search
            # checks the full identity against the plan before opening a body.
            if (not segment.version.startswith(f"e5-{locator.version}-") or not locator.spans
                    or any(len(span) != 3 for span in locator.spans)):
                raise ValueError("invalid vector locator")
            vector = np.frombuffer(raw, count=embedding.DIMENSIONS, dtype="<f4")
            if not np.isfinite(vector).all():
                raise ValueError("invalid vector")
            lease.use(clock)
            yield locator, vector
        if pos != len(body):
            raise ValueError("unexpected vector data")
    except (InvalidTag, TypeError, ValueError, IndexError, KeyError, RecursionError, struct.error):
        lease.use(clock)
        raise DamagedBody() from None


def best(query, candidates, k):
    """Group before top k. A serving stream can supply scores checked inside its lease."""
    if query is not None:
        candidates = ((locator, float(query @ vector)) for locator, vector in candidates)
    scores = {}
    for locator, score in candidates:
        key = locator.revision, locator.chunk
        prior = scores.get(key)
        if prior is None or score > prior[0] or (score == prior[0] and
                (locator.representation, locator.rendering or "") <
                (prior[1].representation, prior[1].rendering or "")):
            scores[key] = (score, locator)
    return sorted(scores.values(), key=lambda hit: (-hit[0], hit[1].revision, hit[1].chunk))[:k]


def published_vectors(conn, jobs, scope, version, eligible, covers=None, catalog=None, timing=None, stop=None, population=None, query=None):
    """Read one snapshot's compatible A bodies, checking all span and rendering inputs.

    The caller fixes the authorization and lineage population. Incompatible,
    missing and corrupt bodies are surfaced for canonical delta evaluation. A segment
    ``covers`` rejects is neither fetched nor named (O-1, R8-3).
    """
    tenant = jobs.tenant
    segments = index.published(conn, tenant, scope, "A") if catalog is None else catalog
    policy = embedding.policy(conn, tenant, scope)
    epoch = jobs._epoch(conn, scope) if policy else 0
    high = max((s.last for s in segments), default=0)
    if policy is None:
        surviving = set()
    elif population is None:
        surviving = eligible_spans(conn, tenant, scope, high)
    else:
        # The search snapshot already applied SURVIVING and caller eligibility.
        # Recheck processor tags on those revisions without loading their spans twice.
        revisions = {span.revision for span in population if span.position <= high}
        allowed = {ref for ref, in conn.execute(
            "SELECT revision_id FROM canonical.record WHERE tenant_id=%s AND home_scope=%s"
            " AND revision_id=ANY(%s) AND restriction_tags <@ %s::text[]",
            (tenant, scope, list(revisions), sorted(embedding.SATISFIED_TAGS)))}
        surviving = {span.ref for span in population if span.position <= high and span.revision in allowed}
    for segment in segments:
        if covers is not None and not covers(segment):
            continue
        if segment.version != version.identity:
            yield segment, "version", ()
            continue
        if policy is None:
            yield segment, "processor_ineligible", ()
            continue
        stamp = body_stamp(conn, tenant, segment)
        if stamp is None:
            yield segment, "missing", ()
            continue
        yield segment, None, _eligible_vectors(conn, jobs, segment, stamp, epoch, eligible, surviving, timing, stop, query)


def body_stamp(conn, tenant, segment):
    # Bind authenticated plaintext to the immutable row version in this snapshot.
    row = conn.execute(
        "SELECT xmin::text, ctid::text FROM serving.a_body WHERE tenant_id=%s AND scope_id=%s AND segment_id=%s",
        (tenant, segment.scope, segment.identity)).fetchone()
    return (*row, segment.summary_ref, segment.stats_ref) if row is not None else None


def decrypt_copy(conn, jobs, segment, stamp, stop=None):
    parts = segment_body(conn, jobs.tenant, segment)
    if parts is None:
        raise UpmsError("payload_unavailable", reason="body_missing")
    lease = jobs.segment_key(conn, segment, cache=False)
    rows = []
    size = 0
    for locator, vector in vectors(jobs.tenant, segment, parts, lease, jobs.clock):
        size += len(vector.base)
        rows.append((locator, vector))
        if len(rows) % 256 == 0 and stop is not None and stop():
            raise UpmsError("payload_unavailable", reason="work_budget")
    return Copy(segment.scope, stamp, lease.deadline - crypto.KEY_CACHE_SECONDS, size, tuple(rows))


def eligible_spans(conn, tenant, scope, high):
    return set(conn.execute("SELECT s.revision_id, s.span_no" + lexical.SURVIVING +
                            " AND r.restriction_tags <@ %s::text[]",
                            (tenant, scope, 1, high, sorted(embedding.SATISFIED_TAGS))))


def current_rendering(segment, locator):
    return locator.rendering is None or segment.windowed_renderings


def _eligible_vectors(conn, jobs, segment, stamp, epoch, eligible, surviving, timing, stop, query):
    cache, keys = jobs.segment_cache, jobs.committer.key_cache
    crypto.uses(segment.identity)           # also a copy that is there already
    entry = cache.get(segment.identity, stamp, epoch, segment.scope)
    if entry is None or not keys.takes(entry.unwrapped_at):
        start = time.monotonic()
        try:
            anew = decrypt_copy(conn, jobs, segment, stamp, stop)
            cache.put(segment.identity, anew, epoch)
            entry = anew
        except crypto.KmsUnavailable:
            if entry is None:
                raise
            timing = None                   # nothing was decrypted: the copy near its end serves until then (KMS-1)
        finally:
            if timing is not None:
                timing["segments_decrypted_on_demand"] += 1
                timing["segment_decryption_ms"] += (time.monotonic() - start) * 1000
    entry, _ = keys.timed(lambda: entry, entry.unwrapped_at)

    def alive():
        crypto.check()                      # a younger copy does not outlast the work that took it
        entry.check(jobs.clock)

    for done, (locator, vector) in enumerate(entry.rows, 1):
        if done % 256 == 0 and stop is not None and stop():
            raise UpmsError("payload_unavailable", reason="work_budget")
        if not cache.current(segment.scope, epoch):
            raise UpmsError("payload_unavailable", reason="key")
        alive()
        if current_rendering(segment, locator) and locator.survives(surviving) and eligible(locator):
            alive()                         # the look for the caller's rights can wait
            value = vector if query is None else float(query @ vector)
            alive()
            yield locator, value


def rewrite(jobs, txn, previous, parts):
    conn, tenant = txn.conn, txn.tenant_id
    old_key = jobs.segment_key(conn, previous, cache=False)
    replacement = replace(previous, identity=jobs.new_segment_key_id(txn, previous.scope))
    new_key = jobs.segment_key(conn, replacement, cache=False)
    builder = Builder(tenant, replacement)
    with lexical.statement_deadline(conn, min(old_key.deadline, new_key.deadline), jobs.clock):
        surviving = eligible_spans(conn, tenant, previous.scope, previous.last)
        for locator, vector in vectors(tenant, previous, parts, old_key, jobs.clock):
            if current_rendering(previous, locator) and locator.survives(surviving):
                builder.add(locator, vector, lambda: new_key.use(jobs.clock))
        parts = builder.seal(lambda: new_key.use(jobs.clock))
        new_key.use(jobs.clock)
        return replacement, parts


def ready_scopes(conn, tenant, version=None, *, allow_damaged=False):
    """The served version has a catalog and policy, and normally all parts are backed."""
    intact = "" if allow_damaged else (
        " AND NOT EXISTS (SELECT 1 FROM canonical.segment s"
        " WHERE s.tenant_id = r.tenant_id AND s.scope_id = r.scope_id"
        " AND s.embedding_version = r.embedding_version AND s.state = 'published'"
        " AND (NOT EXISTS (SELECT 1 FROM serving.a_body b WHERE b.segment_id = s.segment_id"
        "     AND b.tenant_id = s.tenant_id AND b.scope_id = s.scope_id"
        "     AND b.summary IS NOT NULL AND b.statistics IS NOT NULL)"
        " OR NOT EXISTS (SELECT 1 FROM canonical.key_inventory k WHERE k.tenant_id = s.tenant_id"
        "     AND k.key_kind = 'segment' AND k.subject_ref = s.segment_id AND k.state = 'live')))")
    return {scope for scope, in conn.execute(
        "SELECT r.scope_id FROM serving.a_ready r"
        " JOIN canonical.scope sc USING (tenant_id, scope_id)"
        " JOIN canonical.scope_config cfg ON (cfg.tenant_id, cfg.scope_id, cfg.revision_no)"
        "   = (sc.tenant_id, sc.scope_id, sc.config_revision)"
        " WHERE r.tenant_id = %s AND r.embedding_version = %s AND sc.containment IS NULL"
        " AND cfg.eligible_processors ? %s AND EXISTS (SELECT 1 FROM canonical.segment s"
        " WHERE s.tenant_id = r.tenant_id AND s.scope_id = r.scope_id"
        " AND s.embedding_version = r.embedding_version AND s.state = 'published')" + intact,
        (tenant, (version or embedding.SERVED).identity, embedding.PROCESSOR))}


def queue_rewrite(txn, scope, target):
    """A correction retains old fidelity but schedules erasure of affected A representations."""
    from .deletion import _affected

    # Start from the few revisions concerned: a join from the segments reads every record of the scope (F-P40-01).
    # A rendering in another scope can name the target.
    affected = _affected(txn.conn, txn.tenant_id, [target], tier="A")
    txn.conn.execute("INSERT INTO serving.a_cleanup (tenant_id, scope_id) SELECT %s, unnest(%s::text[])"
                     " ON CONFLICT DO NOTHING", (txn.tenant_id, sorted({scope, *(home for home, *_ in affected)})))
    parts = {part: home for home, _, part, _, listed in affected if listed}
    txn.conn.execute("INSERT INTO serving.a_rewrite (tenant_id, scope_id, segment_id)"
                     " SELECT %s, * FROM unnest(%s::text[], %s::text[]) ON CONFLICT DO NOTHING",
                     (txn.tenant_id, list(parts.values()), list(parts)))
