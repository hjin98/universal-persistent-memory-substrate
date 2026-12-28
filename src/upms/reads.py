"""Read operations for agent sessions: ``expand`` (D4 0.51 §10.5, §10.8, §10.9, §10.10;
readings I-80 and I-82).

``expand{revision, span?, neighbors?, detail?, max_content?, task_ref?, continuation?}`` returns
an event revision's original text under current eligibility:

- at ``detail: full``, the whole revision;
- at ``detail: excerpt`` (the default), the span, or a proposal's ``chunk``, with its
  surrounding text: its enclosing section (D4 §9.7 item 4) when that fits the content bound,
  otherwise the target with ``neighbors`` chunks on each side (default 1), chunks being the
  served embedding version's (reading I-210). Without a bound model, chunks are unavailable:
  ``chunk`` is refused (``plan_invalid{reason: chunk_unavailable}``) and a span's neighbours are
  spans, as the earlier stand-in I-80 had it;
- ``detail: index``, which ``expand`` does not serve, is answered at ``excerpt``, the smallest
  layer it serves, and the envelope states the layer served (§10.8's layer rule).

**Eligibility** is the complete authorization owner's (``authz.require``): rights on the
target, then restore containment (§14.6), so a reader of a contained scope gets
``scope_contained`` and anyone else ``not_found_or_unauthorized`` (F-I8B-01). It is checked,
with the row, its spans and the position seen, in one read-only snapshot: once before the
release right is taken, again after it (§13.2), and the release commit checks it a third time.

**The content part** is two texts, both counted in ``C_ref`` (§10.10 sizes "JSON and text
rendering"; reading I-82):

1. the operation's JSON, a ``MemoryResult`` with every field of core §10.3 and of annex R4's
   additions and coverage dimensions (D4 §10.5), ``null``, empty or ``not_evaluated`` where
   ``expand`` has nothing to report or this increment evaluates nothing. It carries no memory
   text: identities, byte ranges, classes, attribution and coverage. Its ``items[]`` has one
   item whose ``source_classes`` are the record's canonical classes (F-I8B-02), with the classes
   observed on the returned spans beside them as ``span_classes``;
2. the text rendering: the data notice, a citation of the revision with its byte range, spans,
   the record's source classes, the spans' observed classes and attribution, the text, and the
   limitations a recall-class result carries in text (execution status, skipped parts, capture
   gaps, the scope note; §10.5).

A result cut to its bound reports what it returned of the whole and a continuation: an opaque
token (``tokens`` kind ``continuation``, 1 h) bound to the principal, the session and the
position in the text, revalidated against current eligibility on use (§10.9, TOKEN-1).
The text read is the payload, decrypted with its unit key; authenticated decryption verifies
it (``source integrity verified``).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, replace

import psycopg
from .db.serving import connect
from cryptography.exceptions import InvalidTag

from . import authz, checkpoint, crypto, embedding, lexical, release, tokens
from .capture import _publish_ref, parse_payload_ref, payload_io
from .committer import Committer
from .delivery import CLASS_LIMITS, DATA_NOTICE, UNASSESSED, Content, Delivery, NothingFits, Outbound, escape, render, support_text
from .errors import UpmsError
from .ids import is_id
from .objectstore import ObjectStore, ObjectUnavailable
from .protocol import MAX_FRAME

LAYERS = ("index", "excerpt", "full")
SERVED = ("excerpt", "full")
MAX_NEIGHBORS = 16
CAPTURE_GAP = "turns not saved through UPMS tools are not captured"
PRECEDING_GAP = "captured session turns name a preceding turn that UPMS does not hold or you may not read"
SCOPE_NOTE = "results cover only records you may read"
ARGUMENTS = {"revision", "span", "chunk", "neighbors", "detail", "max_content", "task_ref", "continuation",
             "min_position"}
NO_LIMIT = 1 << 30             # direct entry: §10.10 does not bind it
DIRECT_PAGE_CHARS = 256 << 10  # leave room for UTF-8, JSON escaping and bounded send ownership
# MemoryResult dimensions this increment does not evaluate for expand: stated, never guessed (I-82).
NOT_EVALUATED = ["index", "embedding", "structure", "screening", "traversal", "impact", "projections"]
CAPTURE_ROUTES = ["upms_tools", "direct_entry"]      # the MCP-only profile's capture routes
TOKEN_UNIT = "reference_tokens"


def served_layer(requested: str | None, served: tuple[str, ...] = SERVED, default: str = "excerpt") -> str:
    """§10.8: the requested layer if served; else the largest served layer smaller than it; else
    the smallest served layer."""
    if requested is None:
        return default
    if requested in served:
        return requested
    smaller = [l for l in served if LAYERS.index(l) < LAYERS.index(requested)]
    return max(smaller, key=LAYERS.index) if smaller else min(served, key=LAYERS.index)


@dataclass(frozen=True)
class Target:
    """A readable event revision as one snapshot saw it."""

    scope: str
    channel: str
    witness: str
    payload_ref: str
    key: tuple | None                  # (key_id, version, wrapped, scope_key_ref) of its live unit key
    record_classes: list[str]
    archive_state: str
    spans: list[tuple]                 # (span_no, byte_start, byte_end, source_class, language)
    position: int                      # the tenant's last commit position the snapshot saw
    processing: list[tuple]            # (kind, program_version, outcome) of readable processing over it
    session_id: str | None = None
    suppressed: bool = False
    embedding_exclusion: str | None = None
    opening: dict | None = None


def target(conn: psycopg.Connection, caller: authz.Caller, tenant: str, revision: object, *,
           payload_only=False, expanding=False) -> Target:
    """The readable event revision, or §7.2's indistinguishable refusal, or ``scope_contained``
    for a reader of a contained scope (§14.6). ``conn`` should be a snapshot (``read_snapshot``)."""
    if not is_id(revision):
        raise UpmsError("not_found_or_unauthorized")
    authz.require(conn, caller, revision, "r")
    row = conn.execute(
        "SELECT r.home_scope, e.channel, e.witness_principal, e.payload_ref, k.key_id, k.key_version,"
        "       k.wrapped_key, k.scope_key_ref, r.source_classes, r.archive_state, e.session_id"
        " FROM canonical.record r JOIN canonical.event e USING (revision_id)"
        " LEFT JOIN canonical.key_inventory k ON k.key_kind = 'unit_data' AND k.state = 'live'"
        "  AND k.subject_ref = r.revision_id AND k.tenant_id = r.tenant_id"
        " WHERE r.revision_id = %s AND r.tenant_id = %s AND r.kind = 'event'", (revision, tenant)).fetchone()
    if row is None:
        if expanding:
            raise UpmsError("unsupported_in_slice")
        raise UpmsError("not_found_or_unauthorized")
    from . import opening
    status = opening.state(conn, tenant, revision)
    spans = [] if payload_only else conn.execute("SELECT span_no, byte_start, byte_end, source_class, language FROM canonical.open_span"
                         " WHERE revision_id = %s AND tenant_id = %s ORDER BY span_no",
                         (revision, tenant)).fetchall()
    position = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                            (tenant,)).fetchone()[0]
    # Work recorded in one commit keeps the order in which it was written (``ctid``), whatever the plan.
    processing = [] if payload_only else [(k, v, o) for pid, k, v, o in conn.execute(
        "SELECT p.revision_id, p.processing_kind, p.program_version, p.outcome FROM canonical.processing p"
        " JOIN canonical.input_manifest m ON m.manifest_id = p.input_manifest_ref"
        " WHERE p.tenant_id = %s AND m.input_revisions @> jsonb_build_array(jsonb_build_object('revision_id', %s::text))"
        " ORDER BY p.commit_position, p.ctid", (tenant, revision)).fetchall() if authz.readable(conn, caller, pid)]
    key = None if row[4] is None else (row[4], row[5], bytes(row[6]), row[7])
    from .lifecycle import suppressed

    exclusion = conn.execute("SELECT reason FROM serving.a_unprocessed WHERE tenant_id = %s AND scope_id = %s"
                             " AND embedding_version = %s AND revision_id = %s",
                             (tenant, row[0], embedding.served(tenant).identity, revision)).fetchone()
    return Target(row[0], row[1], row[2], row[3], key, sorted(row[8]), row[9], spans, position, processing,
                  row[10], suppressed(conn, tenant, revision), exclusion[0] if exclusion else None, status)


def read_snapshot(conninfo: str, **options) -> psycopg.Connection:
    """A read-only REPEATABLE READ connection: every statement of one check sees one snapshot."""
    conn = connect(conninfo, **options)
    conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
    conn.read_only = True
    return conn



def readable_scopes(conn, tenant, caller):
    """Scopes visible to this reader under the current scope and session policy."""
    scopes = []
    for scope, in conn.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s ORDER BY scope_id",
                               (tenant,)):
        try:
            authz.require_record_scope(conn, caller, scope)
        except UpmsError as error:
            if error.code not in ("not_found_or_unauthorized", "forbidden", "scope_contained"):
                raise
        else:
            scopes.append(scope)
    return scopes


def limitations(cut=False, skipped=None) -> str:
    """The line in which a text of class recall states its limitations (D4 §10.5, D1 F-49)."""
    parts = "; ".join([*(["cut: continue with next_calls"] if cut else []),
                       *([f"skipped: {skipped or 'none'}"] if skipped or not cut else [])])
    return (f"[execution: {'lower_bound' if skipped else 'exact'}; {parts};"
            f" capture gaps: {CAPTURE_GAP}; {SCOPE_NOTE}]")


def frame_fits(parts) -> bool:
    """Whether one reply frame carries both texts: the only bound of a page by direct entry (D4 §10.10)."""
    room = MAX_FRAME - (64 << 10)       # the envelope and the frame's own fields
    return parts is not None and (4 * (len(parts[0]) + len(parts[1])) <= room      # no character needs more bytes
                                  or len(json.dumps(parts[:2], ensure_ascii=False).encode("utf-8")) <= room)


def _fit_frame(start, total, page):
    """The longest page that a frame carries, found without the cost of every shorter one."""
    parts = page(total)
    if frame_fits(parts):
        return total, parts
    best, low, high = None, start + 1, total - 1
    while low <= high:
        middle = (low + high) // 2
        if frame_fits(parts := page(middle)):
            best, low = (middle, parts), middle + 1
        else:
            high = middle - 1
    return best


def fit_page(sizer, bound, start, total, page, *, accept=None):
    """Fit a contiguous page and preserve the exact rendering measured for release.

    ``accept(parts)``, when given, decides whether a page fits instead of ``bound`` (a result
    that counts its memory text apart from its structure, D-186)."""
    if not 0 <= start <= total:
        raise UpmsError("position_unsatisfied", reason="token")
    def fits(parts):
        if parts is None:
            return False
        if accept is not None:
            return accept(parts)
        return page_size(sizer, parts) <= bound and frame_fits(parts)

    if accept is None and bound >= NO_LIMIT:
        return _fit_frame(start, total, page)
    if start == total:
        parts = page(total)
        return (total, parts) if fits(parts) else None
    best = None
    # Accumulate from the front. This avoids tokenizing an unbounded candidate result.
    for end in range(start + 1, total + 1):
        parts = page(end)
        if not fits(parts):
            # The terminal page can be smaller because it carries no continuation.
            if end == total - 1:
                last = page(total)
                if fits(last):
                    return total, last
            break
        best = end, parts
    return best


def page_size(sizer, parts):
    return sizer.count(parts[0]) + sizer.count(parts[1]) if parts is not None else float("inf")


def first_page_size(sizer, total, page):
    """Measure a restart at the first row, including required metadata and any paging token."""
    return _minimum_page_size(sizer, 0, total, page)


def later_page_size(sizer, start, total, page):
    """Measure the smallest page at a later row, if there is one."""
    return _minimum_page_size(sizer, start, total, page) if 0 < start < total else 0


def _minimum_page_size(sizer, start, total, page):
    one_row = page_size(sizer, page(min(start + 1, total)))
    # fit_page also tries both rows when completing the result removes the token.
    return min(one_row, page_size(sizer, page(total))) if total - start == 2 else one_row


def _eligible(committer: Committer, caller: authz.Caller, revision: object) -> Target:
    with read_snapshot(committer.conninfo) as c:
        return target(c, caller, committer.tenant_id, revision, expanding=True)


def _payload_key(committer: Committer, t: Target) -> lexical.Lease:
    if t.key is None:
        raise UpmsError("payload_unavailable", reason="key")
    key_id, version, wrapped, scope_key_ref = t.key
    unit, _, _ = parse_payload_ref(t.payload_ref)
    try:
        key, at = committer.unwrap_with_time(key_id, version, unit, wrapped, scope_key_ref)
    except (crypto.ScopeKeyAbsent, InvalidTag, ValueError):
        raise UpmsError("payload_unavailable", reason="key") from None
    return lexical.Lease(key, crypto.KeyCache.expires_at(at))


def _text(committer: Committer, store: ObjectStore, t: Target, make=bytes, *, step=None, allow_waiting=False):
    """The text, or what ``make`` makes of it while its decrypted copy may be used."""
    from . import opening
    if opening.waiting(t.opening) and not allow_waiting:
        raise opening.unavailable(t.payload_ref.split(":", 1)[0])
    unit, digest, _ = parse_payload_ref(t.payload_ref)
    run = step if step is not None else _run
    with payload_io():
        try:
            sealed = run(store.get, unit, digest)
        except ObjectUnavailable:
            # A committed replacement may still have its staged name.
            crypto.check_read(unit)
            run(_publish_ref, committer, store, t.payload_ref)
            try:
                sealed = run(store.get, unit, digest)
            except ObjectUnavailable:
                raise UpmsError("payload_unavailable", reason="object") from None
    # No key waits for a disk (D4 §9.6; F-B17-01).
    return lexical.open_copy(lambda: _payload_key(committer, t), committer.key_cache.clock,
                             committer.tenant_id, unit, "payload", sealed, make, step=step)


def _run(action, *args):
    return action(*args)


def minimum_position(server_key, token, tenant, caller):
    if token is not None:
        return tokens.verify(server_key, token, kind="snapshot", tenant=tenant, principal=caller.principal).position
    return None


def snapshot_at(server_key, tenant, caller, scopes, position, minimum):
    snapshot = tokens.issue(server_key, kind="snapshot", tenant=tenant, principal=caller.principal,
                            scopes=scopes, position=position)
    if minimum is not None and position < minimum:
        raise UpmsError("position_unsatisfied", reached=snapshot)
    return snapshot


def check_args(args: dict) -> None:
    if set(args) - ARGUMENTS:
        raise UpmsError("plan_invalid", reason="argument")
    detail = args.get("detail")
    if detail is not None and detail not in LAYERS:
        raise UpmsError("plan_invalid", reason="detail")
    for k, top in (("span", 1 << 30), ("chunk", 1 << 30), ("neighbors", MAX_NEIGHBORS), ("max_content", 1 << 30)):
        v = args.get(k)
        if v is not None and (type(v) is not int or not 0 <= v <= top):
            raise UpmsError("plan_invalid", reason=k)
    t = args.get("task_ref")
    if t is not None and not (isinstance(t, str) and 0 < len(t) <= 128):
        raise UpmsError("plan_invalid", reason="task_ref")
    if args.get("continuation") is None and args.get("revision") is None:
        raise UpmsError("plan_invalid", reason="revision")


def _n(value: int | None, unit: str | None, status: str = "exact") -> dict:
    """A count with its unit and status (R4: "every count names its unit and its status")."""
    return {"value": value, "unit": unit, "status": status}


def memory_result(*, t: Target, revision: str, snapshot: str, release_id: str, detail: str, a: int, end: int,
                  lo: int, hi: int, chosen: list[tuple], span_classes: list[str], status: str,
                  continuation: str | None, requested: int | None, selected: int, tokenizer: str) -> dict:
    """``expand``'s ``MemoryResult``: core §10.3's fields and R4's, each present (D4 §10.5), with
    ``null``, an empty list or ``{"status": "not_evaluated"}`` where ``expand`` has nothing to
    report or this increment evaluates nothing; no memory text (reading I-82). ``selected`` is
    the rendering's size ("tokens in MemoryResult refer to the selected rendering", §10.4)."""
    unit = tokenizer if tokenizer.startswith("stand-in/") else TOKEN_UNIT
    ends = [chosen[0][0], chosen[-1][0]] if chosen else None
    item = {
        "revision_ref": revision,
        "selected_span": {"bytes": [a, end], "of": [lo, hi], "spans": ends},
        "source_refs": [], "judgment_refs": [], "statement_refs": [], "flag_refs": [],
        "source_classes": t.record_classes, "span_classes": span_classes,
        "attribution": {"channel": t.channel, "witness": t.witness},
        "support": UNASSESSED,
        "modality": None, "act_state": None,            # an event carries no modality (core §5.1)
        "conditions": None, "synthesis": None, "standing_ref": None,
        "applicable_objection_refs": [], "review_obligation_refs": [], "freshness": None,
        "qualifications": [], "restriction_tags": [], "correction_or_deletion_status": None,
        "archive_state": t.archive_state,
        "exact_facts": {"source_integrity": "verified", "eligible_at": snapshot, "population_member": True,
                        "route_matches": [{"route": "identifier", "representation": "original",
                                           "match": "matched", "versions": None}]},
        "via": "original", "interpretation": None, "assessments": [],
    }
    if t.suppressed:
        item["status"] = "suppressed"
    und = [s[0] for s in chosen if s[4] == "und"]
    return {
        "operation": "expand", "query_id": None, "intent": None, "consequence_class": "recall",
        "plan_ref": None, "effective_scope": [t.scope], "time_constraints": None,
        "snapshot_position": snapshot, "index_watermarks": None, "projection_versions": None,
        "barrier_epoch": None, "vocabulary_version": None, "lineage_exclusions_applied": [],
        "release_record_ref": release_id, "detail": detail,
        # Each item appears once, in ``items``; a group names its items by ``revision_ref``.
        "groups": {"exact": [revision], "similarity_only": []},
        "items": [item],
        "coverage": {
            "capture": {"capture_extent": {"routes": CAPTURE_ROUTES}, "known_gaps": [CAPTURE_GAP]},
            "execution": {"evaluated": _n(1, "record"), "skipped": _n(0, "record"), "reason": None,
                          "total": _n(1, "record"), "returned": _n(1, "record"),
                          "continuation": continuation is not None,      # the token: continuation_token
                          "text": {"status": status, "returned": _n(end - a, "byte"), "total": _n(hi - lo, "byte")},
                          "timeout": False},
            "processing": {"by_version": [{"kind": k, "version": v, "outcome": o} for k, v, o in t.processing],
                           "unprocessed": {"revision": revision, "spans": ends, "for": ["index", "embedding"],
                                           "language_und_spans": und,
                                           **({"embedding_reason": t.embedding_exclusion} if t.embedding_exclusion else {})},
                           "not_evaluated": NOT_EVALUATED},
            "availability": {"unavailable_bytes": _n(0, "byte"),
                             "deletion_markers": _n(None, None, "not_evaluated"),
                             "private_source_endpoints": _n(None, None, "not_evaluated")},
            "interpretation": {"interpretation_only_matches": _n(0, "item"),
                               "ambiguous_sources": _n(None, None, "not_evaluated")},
            "answer_support": {"assessed": 0, "unassessed": 1},
            "archive_included": t.archive_state != "active",
            "impact_pending": {"status": "not_evaluated"},
            "objection_coverage": None,
            "scope_note": SCOPE_NOTE,
        },
        "authorized_conflict_or_pending_correction_refs": [],
        "budget": {"requested_tokens": None if requested is None else _n(requested, unit),
                   "selected_tokens": _n(selected, unit),
                   "tokenizer": tokenizer,
                   "omissions": [{"bytes": [end, hi], "reason": "bound"}] if end < hi else []},
        "continuation_token": continuation,
    }


def _chunks(committer, tenant, text: bytes, spans) -> list | None:
    """The served embedding version's chunks of a revision, or ``None`` when no model is bound:
    the same deterministic chunker the A tier used (D4 §9.7 item 3), so a proposal's chunk number
    names the same bytes (reading I-210)."""
    from . import chunks
    binding = getattr(committer, "label_model", None)
    if binding is None:
        return None
    try:
        model = binding.get()
        version = embedding.served(tenant)
        return list(chunks.split(model, text, [(n, a, b) for n, a, b, *_ in spans], version))
    except UpmsError:
        return None


def _section(text: bytes, lo: int, hi: int) -> tuple[int, int] | None:
    """The innermost section (a heading with its subsections, D4 §9.7 item 4) holding [lo, hi)."""
    from . import chunks
    decoded = text.decode("utf-8")
    byte_at = [0]
    for char in decoded:
        byte_at.append(byte_at[-1] + len(char.encode("utf-8")))
    _, headings = chunks._structure(decoded)
    best = None
    for section in chunks._sections(headings, byte_at):
        if section.start <= lo and hi <= section.end and (best is None or section.end - section.start
                                                            < best[1] - best[0]):
            best = (section.start, section.end)
    return best


def _around(first: int, last: int, neighbors: int, units: list[tuple[int, int]]) -> tuple[int, int]:
    """Units ``first`` to ``last`` (chunk numbers, or span numbers without a model) with ``neighbors``
    units on each side, counted by number: version 1's windows overlap by 32 tokens, so counting by
    byte overlap would add a unit on each side (F-11B-05)."""
    a, b = max(0, first - neighbors), min(len(units) - 1, last + neighbors)
    return units[a][0], units[b][1]


def _target_units(pieces, spans, chunk, span_index):
    """The first and last unit numbers of the target: the chunk itself, or the chunks that cite the
    span (D4 §9.7 item 5: a chunk records its spans), or the span without a model."""
    if chunk is not None:
        return chunk, chunk
    if pieces:
        number = spans[span_index][0]
        citing = [i for i, c in enumerate(pieces) if any(n == number for n, _, _ in c.spans)]
        if citing:
            return citing[0], citing[-1]
    return span_index, span_index


def _turn_gaps(conn, tenant, caller, revision):
    row = conn.execute(
        "SELECT e.declarations_state, f.preceding_turn_refs FROM canonical.event e"
        " LEFT JOIN canonical.context_frame f USING (tenant_id, revision_id)"
        " WHERE e.tenant_id = %s AND e.revision_id = %s AND e.channel = 'captured_turn'",
        (tenant, revision)).fetchone()
    if row is None:
        return []
    declarations, preceding = row
    gaps = []
    if declarations == "missing":
        gaps.append("captured session records are missing declarations")
    if preceding == "unknown":
        gaps.append("captured session turns have unknown preceding-turn references")
    if isinstance(preceding, list) and any(
            not authz.readable(conn, replace(caller, route="inspection"), ref) for ref in preceding):
        gaps.append(PRECEDING_GAP)
    return gaps


def expand(delivery: Delivery, store: ObjectStore, server_key: bytes, *, caller: authz.Caller,
           connection_id: str, process_id: str, args: dict, home_scope: str) -> Outbound:
    from . import restore_coverage

    committer = delivery.committer
    tenant = committer.tenant_id
    max_content, task_ref = args.get("max_content"), args.get("task_ref")
    minimum = minimum_position(server_key, args.get("min_position"), tenant, caller)
    start = 0
    page = {}
    if args.get("continuation") is not None:
        # The session is bound as associated data, so another session's token does not open.
        try:
            tok = tokens.verify(server_key, args["continuation"], kind="continuation", tenant=tenant,
                                principal=caller.principal, bind=caller.session_id)
            page = tok.extra or {}
        except UpmsError:
            rev = args.get("revision")
            if caller.session_id is not None or not is_id(rev):
                raise
            tokens.verify(server_key, args["continuation"], kind="history_expansion", tenant=tenant,
                          principal=caller.principal, plan=rev)
            page = {"r": rev, "f": 0, "d": "full", "history": True}
        if type(page.get("f")) is not int or page.get("d") not in LAYERS:
            raise UpmsError("position_unsatisfied", reason="token")
        revision, span, chunk = page.get("r"), page.get("s"), page.get("c")
        neighbors, detail, start = page.get("n", 1), page["d"], page["f"]
        fixed = page.get("range")          # the range the first page chose, kept for every page
        if fixed is not None and not (isinstance(fixed, list) and len(fixed) == 2
                                      and all(type(v) is int and v >= 0 for v in fixed)):
            raise UpmsError("position_unsatisfied", reason="token")
    else:
        revision, span, chunk = args.get("revision"), args.get("span"), args.get("chunk")
        neighbors, detail = args.get("neighbors", 1), args.get("detail")
        fixed = None
    historical = page.get("history") is True
    if historical:
        if caller.session_id is not None or args.get("revision", revision) != revision:
            raise UpmsError("position_unsatisfied", reason="token")
        caller = replace(caller, route="history")
    selected = _eligible(committer, caller, revision)
    from . import opening
    if opening.waiting(selected.opening):
        raise opening.unavailable(revision)
    structured = selected.channel == "task_checkpoint"
    if structured:
        span = chunk = neighbors = None
    elif args.get("chunk") is not None and args.get("span") is not None:
        raise UpmsError("plan_invalid", reason="span_and_chunk")
    detail = served_layer(detail, LAYERS if structured else SERVED)
    scopes = [selected.scope]
    if structured:                      # the release names the cited records too, and one can be in another scope
        with read_snapshot(committer.conninfo) as conn:
            scopes = sorted({*scopes, *readable_scopes(conn, tenant, caller)})
    task_args = {"task_ref": task_ref} if task_ref is not None else {}
    target_args = {k: v for k, v in (("span", span), ("chunk", chunk), ("neighbors", neighbors))
                   if v is not None and not structured}
    retry = {"revision": revision, **target_args, "detail": detail, **task_args}
    if historical:
        retry["continuation"] = args["continuation"]
    class_limit = CLASS_LIMITS["recall"] if caller.session_id else 1 << 30

    def build(bound: int, release_id: str) -> Content:
        # The eligibility check runs here, after the release right was taken (§13.2).
        document, watermark, fingerprint, author, sources = None, None, None, None, [revision]
        with read_snapshot(committer.conninfo) as conn:
            t = target(conn, caller, tenant, revision, expanding=True)
            snapshot = snapshot_at(server_key, tenant, caller, [t.scope], t.position, minimum)
            text = None if structured else _text(committer, store, t)
            restore_lines = restore_coverage.required(
                lambda: restore_coverage.gap_lines(conn, tenant, record=revision))
            tiers = restore_coverage.required(restore_coverage.tiers, conn, tenant, [t.scope])
            turn_gaps = _turn_gaps(conn, tenant, caller, revision) if t.channel == "captured_turn" else []
            if structured:
                position, document, sources = checkpoint.project(
                    conn, committer, store, caller, revision, check=lambda: None, target=t)
                author = document.pop("author")
                watermark = tokens.issue(server_key, kind="watermark", tenant=tenant, principal=caller.principal,
                                         scopes=[t.scope], position=position)
                text = render(document).encode("utf-8")
                fingerprint = hashlib.sha256(text).hexdigest()
                if page and (not historical or start) and page.get("checkpoint") != fingerprint:
                    raise UpmsError("position_unsatisfied", reason="checkpoint_projection_changed")
        spans = t.spans

        def validate_turn(txn):
            if _turn_gaps(txn.conn, tenant, caller, revision) != turn_gaps:
                raise release.Reassemble()

        validate = validate_turn if t.channel == "captured_turn" else None
        rule = None
        if structured:
            lo, hi, chosen = 0, len(text), []
        elif detail == "full" or not spans:
            # At full the whole revision, whatever the target (D4 §10.8; F-11B-06).
            lo, hi, chosen = 0, len(text), spans
            if chunk is not None and not spans:
                raise UpmsError("plan_invalid", reason="chunk")
        else:
            pieces = _chunks(committer, tenant, text, spans)
            i = None
            if chunk is not None:
                if pieces is None:
                    raise UpmsError("plan_invalid", reason="chunk_unavailable")
                if not 0 <= chunk < len(pieces):
                    raise UpmsError("plan_invalid", reason="chunk")
                target_lo, target_hi = pieces[chunk].start, pieces[chunk].end
            else:
                i = 0 if span is None else span
                if not 0 <= i < len(spans):
                    raise UpmsError("plan_invalid", reason="span")
                target_lo, target_hi = spans[i][1], spans[i][2]
            units = [(c.start, c.end) for c in pieces] if pieces else [(s_[1], s_[2]) for s_ in spans]
            first_unit, last_unit = _target_units(pieces, spans, chunk, None if chunk is not None else i)
            if not pieces:
                first_unit = last_unit = i
            around = _around(first_unit, last_unit, neighbors, units)
            around = (min(around[0], target_lo), max(around[1], target_hi))
            section = _section(text, target_lo, target_hi)
            # The enclosing section when it fits the content bound, otherwise the target with its
            # neighbours (D4 §10.8; reading I-210). A continuation keeps the first page's range.
            lo, hi, rule = around[0], around[1], "neighbors" if pieces else "neighbor_spans"
            if fixed is not None:
                lo, hi = fixed
                rule = page.get("rule", rule)
            elif section is not None and section != around:
                lo, hi, rule = section[0], section[1], "section"
            chosen = [s_ for s_ in spans if s_[1] < hi and s_[2] > lo] or spans[:1]
        a = max(lo, min(start, hi))
        body = text[a:hi].decode("utf-8")
        def continuation(end: int) -> str:
            extra = {"r": revision, "s": span, "c": chunk, "n": neighbors, "d": detail, "f": end,
                     "range": [lo, hi], "rule": rule}
            if structured:
                extra["checkpoint"] = fingerprint
            if historical:
                extra["history"] = True
            return tokens.issue(server_key, kind="continuation", tenant=tenant, principal=caller.principal,
                                scopes=[], position=0, bind=caller.session_id,
                                extra=extra)

        def parts(n: int, cut: bool) -> tuple[str, str, str | None]:
            part = body[:n]
            end = a + len(part.encode("utf-8"))
            observed = sorted({s[3] for s in chosen if s[1] < max(end, a + 1) and s[2] > a} or {"unknown"})
            cont = continuation(end) if cut else None
            head = (f"[record {revision} bytes {a}-{end} of {lo}-{hi}"
                    + (f" (spans {chosen[0][0]}-{chosen[-1][0]})" if chosen else "")
                    + f"; source classes {','.join(t.record_classes)}; span classes {','.join(observed)};"
                    f" {t.channel} by {escape(t.witness)}; status {'suppressed' if t.suppressed else t.archive_state}; source integrity verified]")
            if structured:
                head = (f"[checkpoint {revision} by {escape(author)}; projected UTF-8 bytes {a}-{end} of {hi};"
                        f" source classes {','.join(t.record_classes)};"
                        f"{' status suppressed;' if t.suppressed else ''} source integrity verified]")
            head = head[:-1] + "; " + support_text() + "]"
            if historical:
                head += "\nHistorical revision."
            tail = limitations(cut)
            # A whole checkpoint is one JSON object already; a part of one could start inside a text.
            quoted = part if structured and a == 0 and not cut else render(part)
            rendering = f"{DATA_NOTICE}\n{head}\n{quoted}\n{tail}"
            if turn_gaps:
                rendering += "\n" + "\n".join(turn_gaps)
            if restore_lines:
                rendering += "\n" + "\n".join(restore_lines)
            result = memory_result(t=replace(t, processing=[], embedding_exclusion=None) if structured else t,
                                          revision=revision, snapshot=snapshot, release_id=release_id,
                                          detail=detail, a=a, end=end, lo=lo, hi=hi, chosen=chosen,
                                          span_classes=observed, status="cut" if cut else "complete",
                                          continuation=cont, requested=max_content,
                                          selected=delivery.sizer.count(rendering),
                                          tokenizer=delivery.sizer.identity)
            if restore_lines:
                result["coverage"]["restore"] = restore_lines
            if historical:
                result["items"][0]["historical"] = True
            result["coverage"]["capture"]["known_gaps"].extend(turn_gaps)
            if rule is not None:
                # Which rule chose the bytes, and of what: identities and offsets only (I-210).
                result["items"][0]["expansion"] = {"rule": rule, "chunk": chunk, "span": span,
                                                   "neighbors": neighbors, "byte_range": [lo, hi]}
            if tiers is not None:
                result["coverage"]["execution"]["tiers"] = tiers
            if structured:
                item = result["items"][0]
                item["selected_span"] = None
                item["attribution"]["author"] = author
                item["checkpoint_page"] = {"bytes": [a, end], "total_bytes": hi}
                item["watermark"] = watermark
                item["exact_facts"]["route_matches"][0]["representation"] = "checkpoint_projection"
                if a == 0 and not cut:
                    item["checkpoint"] = document
            return render(result), rendering, cont

        def size(p: tuple[str, str, str | None]) -> int:
            return delivery.sizer.count(p[0]) + delivery.sizer.count(p[1])

        if rule == "section" and fixed is None and size(parts(len(body), False)) > bound:
            # The section does not fit: the target with its neighbours instead (D4 §10.8).
            lo, hi = around
            rule = "neighbors" if pieces else "neighbor_spans"
            chosen = [s_ for s_ in spans if s_[1] < hi and s_[2] > lo] or spans[:1]
            a = max(lo, min(start, hi))
            body = text[a:hi].decode("utf-8")
        counts = {"items": 1, "returned_bytes": hi - a, "total_bytes": hi - lo}
        page_chars = len(body) if caller.session_id else min(len(body), DIRECT_PAGE_CHARS)
        whole = parts(page_chars, False) if page_chars == len(body) else None
        if whole is not None and size(whole) <= bound:
            return Content(whole[1], sources, "complete", detail, counts, result=whole[0],
                           spans=[] if structured else [(revision, a, hi)], validate=validate)
        # The longest prefix that fits. The parts returned are the very ones whose size was
        # checked: a fresh token's characters, and so its count, differ from another's.
        lo_n, hi_n, best = 0, min(page_chars, len(body) - int(structured and a == 0)), None
        while lo_n < hi_n:
            mid = (lo_n + hi_n + 1) // 2
            p = parts(mid, True)
            if size(p) <= bound:
                lo_n, best = mid, p
            else:
                hi_n = mid - 1
        def smallest() -> int:
            # The smallest page from ``a``: the rest whole without a token, or one character and
            # a continuation, whichever is smaller (R2-02's terminal pair).
            rest = size(parts(len(body), False))
            return rest if len(body) <= 1 else min(rest, size(parts(1, True)))

        if lo_n == 0 or best is None:
            # A continuation's own page is measured before the restart's reset: D-202 judges it
            # against the class and the allowance (D4 0.69 §10.10, R-41; F-11D-01).
            later = smallest() if a > lo else 0
            a = lo
            body = text[a:hi].decode("utf-8")
            need = smallest()
            raise NothingFits([{"tool": "upms_expand",
                                "args": {**retry, "max_content": CLASS_LIMITS["recall"]},
                                "estimated_content_ref": min(need, class_limit)}],
                              {**counts, "returned_bytes": 0}, minimum=need, later_minimum=later)
        result, rendering, cont = best
        end = a + len(body[:lo_n].encode("utf-8"))
        rest = min(delivery.sizer.count(render(text[end:hi].decode("utf-8"))), CLASS_LIMITS["recall"])
        return Content(rendering, sources, "cut", detail, {**counts, "returned_bytes": end - a},
                       [{"tool": "upms_expand", "args": {"continuation": cont, **task_args},
                         "estimated_content_ref": rest}],
                       result=result, spans=[] if structured else [(revision, a, end)], validate=validate)

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id, operation="expand",
                         class_limit=class_limit,
                         max_content=max_content, task_ref=task_ref,
                         scopes=scopes, home_scope=home_scope, build=build)
