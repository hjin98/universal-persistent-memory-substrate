"""Read operations for agent sessions: ``expand`` (D4 0.51 §10.8, §10.9, §10.10; reading I-80).

``expand{revision, span?, neighbors?, detail?, max_content?, task_ref?, continuation?}`` returns
an event revision's original text under current eligibility:

- at ``detail: full``, the whole revision;
- at ``detail: excerpt`` (the default), the span with its surrounding text. Until increment 10
  builds retrieval chunks and the enclosing section (§9.7), the surrounding text is the
  ``neighbors`` spans on each side (default 1): the stand-in reading I-80 names. ``chunk`` is
  refused (``plan_invalid{reason: chunk_unavailable}``);
- ``detail: index``, which ``expand`` does not serve, is answered at ``excerpt``, the smallest
  layer it serves, and the envelope states the layer served (§10.8's layer rule).

The content part is a text rendering: the data notice, a citation of the revision with its byte
range, spans, source classes and attribution, the text, and the limitations a recall-class
result carries in text (execution status, skipped parts, capture gaps, the scope note; §10.5).
A result cut to its bound reports what it returned of the whole and a continuation: an opaque
token (``tokens`` kind ``continuation``, 1 h) bound to the principal, the session and the
position in the text, revalidated against current eligibility on use (§10.9, TOKEN-1).
The text read is the payload, decrypted with its unit key; authenticated decryption verifies
it (``source integrity verified``).
"""
from __future__ import annotations

import psycopg

from . import authz, crypto, tokens
from .capture import parse_payload_ref
from .committer import Committer
from .delivery import CLASS_LIMITS, DATA_NOTICE, Content, Delivery, NothingFits, Outbound
from .errors import UpmsError
from .ids import is_id
from .objectstore import ObjectStore, ObjectUnavailable

LAYERS = ("index", "excerpt", "full")
SERVED = ("excerpt", "full")
MAX_NEIGHBORS = 16
CAPTURE_GAP = "turns not saved through UPMS tools are not captured"
SCOPE_NOTE = "results cover only records you may read"
ARGUMENTS = {"revision", "span", "chunk", "neighbors", "detail", "max_content", "task_ref", "continuation"}


def served_layer(requested: str | None, served: tuple[str, ...] = SERVED, default: str = "excerpt") -> str:
    """§10.8: the requested layer if served; else the largest served layer smaller than it; else
    the smallest served layer."""
    if requested is None:
        return default
    if requested in served:
        return requested
    smaller = [l for l in served if LAYERS.index(l) < LAYERS.index(requested)]
    return max(smaller, key=LAYERS.index) if smaller else min(served, key=LAYERS.index)


def target(conn: psycopg.Connection, caller: authz.Caller, tenant: str, revision: object):
    """The readable event revision's row and spans, or the indistinguishable refusal (§7.2)."""
    if not is_id(revision) or "r" not in authz.rights_on(conn, caller, revision):
        raise UpmsError("not_found_or_unauthorized")
    row = conn.execute(
        "SELECT r.home_scope, e.channel, e.witness_principal, e.payload_ref, k.key_id, k.key_version,"
        "       k.wrapped_key, k.scope_key_ref"
        " FROM canonical.record r JOIN canonical.event e USING (revision_id)"
        " LEFT JOIN canonical.key_inventory k ON k.key_kind = 'unit_data' AND k.state = 'live'"
        "  AND k.subject_ref = r.revision_id AND k.tenant_id = r.tenant_id"
        " WHERE r.revision_id = %s AND r.tenant_id = %s", (revision, tenant)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    spans = conn.execute("SELECT span_no, byte_start, byte_end, source_class FROM canonical.span"
                         " WHERE revision_id = %s AND tenant_id = %s ORDER BY span_no",
                         (revision, tenant)).fetchall()
    return row, spans


def _text(committer: Committer, store: ObjectStore, row) -> bytes:
    _, _, _, payload_ref, key_id, version, wrapped, scope_key_ref = row
    if key_id is None:
        raise UpmsError("payload_unavailable", reason="key")
    unit, digest, _ = parse_payload_ref(payload_ref)
    key = committer.unwrap(key_id, version, unit, bytes(wrapped), scope_key_ref)
    try:
        sealed = store.get(unit, digest)
    except ObjectUnavailable:
        raise UpmsError("payload_unavailable", reason="object") from None
    try:
        return crypto.open_sealed(key, committer.tenant_id, unit, "payload", sealed)
    except Exception:  # noqa: BLE001: an object that does not open is unavailable, never guessed
        raise UpmsError("payload_unavailable", reason="integrity") from None


def check_args(args: dict) -> None:
    if set(args) - ARGUMENTS:
        raise UpmsError("plan_invalid", reason="argument")
    if args.get("chunk") is not None:
        raise UpmsError("plan_invalid", reason="chunk_unavailable")
    detail = args.get("detail")
    if detail is not None and detail not in LAYERS:
        raise UpmsError("plan_invalid", reason="detail")
    for k, top in (("span", 1 << 30), ("neighbors", MAX_NEIGHBORS), ("max_content", 1 << 30)):
        v = args.get(k)
        if v is not None and (type(v) is not int or not 0 <= v <= top):
            raise UpmsError("plan_invalid", reason=k)
    t = args.get("task_ref")
    if t is not None and not (isinstance(t, str) and 0 < len(t) <= 128):
        raise UpmsError("plan_invalid", reason="task_ref")


def expand(delivery: Delivery, store: ObjectStore, server_key: bytes, *, caller: authz.Caller,
           connection_id: str, process_id: str, args: dict, home_scope: str) -> Outbound:
    committer = delivery.committer
    tenant = committer.tenant_id
    check_args(args)
    max_content, task_ref = args.get("max_content"), args.get("task_ref")
    start = 0
    if args.get("continuation") is not None:
        # The session is bound as associated data, so another session's token does not open.
        tok = tokens.verify(server_key, args["continuation"], kind="continuation", tenant=tenant,
                            principal=caller.principal, bind=caller.session_id)
        page = tok.extra or {}
        if type(page.get("f")) is not int or page.get("d") not in SERVED:
            raise UpmsError("position_unsatisfied", reason="token")
        revision, span = page.get("r"), page.get("s")
        neighbors, detail, start = page.get("n", 1), page["d"], page["f"]
    else:
        revision, span = args.get("revision"), args.get("span")
        neighbors, detail = args.get("neighbors", 1), served_layer(args.get("detail"))
    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        scope = target(c, caller, tenant, revision)[0][0]

    def build(bound: int) -> Content:
        # The eligibility check runs here, after the release right was taken (§13.2).
        with psycopg.connect(committer.conninfo, autocommit=True) as c:
            row, spans = target(c, caller, tenant, revision)
        text = _text(committer, store, row)
        if detail == "full" or not spans:
            lo, hi, chosen = 0, len(text), spans
        else:
            i = 0 if span is None else span
            if not 0 <= i < len(spans):
                raise UpmsError("plan_invalid", reason="span")
            chosen = spans[max(0, i - neighbors): i + neighbors + 1]
            lo, hi = chosen[0][1], chosen[-1][2]
        a = max(lo, min(start, hi))
        body = text[a:hi].decode("utf-8")

        def render(n: int, cut: bool) -> str:
            part = body[:n]
            end = a + len(part.encode("utf-8"))
            classes = sorted({s[3] for s in chosen if s[1] < max(end, a + 1) and s[2] > a} or {"unknown"})
            head = (f"[record {revision} bytes {a}-{end} of {lo}-{hi}"
                    + (f" (spans {chosen[0][0]}-{chosen[-1][0]})" if chosen else "")
                    + f"; source class {','.join(classes)}; {row[1]} by {row[2]}; status active;"
                    f" source integrity verified]")
            tail = (f"[execution: exact; {'cut: continue with next_calls' if cut else 'skipped: none'};"
                    f" capture gaps: {CAPTURE_GAP}; {SCOPE_NOTE}]")
            return f"{DATA_NOTICE}\n{head}\n{part}\n{tail}"

        whole = render(len(body), False)
        counts = {"items": 1, "returned_bytes": hi - a, "total_bytes": hi - lo}
        if delivery.sizer.count(whole) <= bound:
            return Content(whole, [revision], "complete", detail, counts)
        lo_n, hi_n = 0, len(body)                         # the longest prefix that fits
        while lo_n < hi_n:
            mid = (lo_n + hi_n + 1) // 2
            if delivery.sizer.count(render(mid, True)) <= bound:
                lo_n = mid
            else:
                hi_n = mid - 1
        if lo_n == 0:
            need = min(delivery.sizer.count(whole), CLASS_LIMITS["recall"])
            raise NothingFits([{"tool": "upms_expand",
                                "args": {"revision": revision, "detail": detail, "max_content": need},
                                "estimated_content_ref": need}],
                              {**counts, "returned_bytes": 0})
        end = a + len(body[:lo_n].encode("utf-8"))
        cont = tokens.issue(server_key, kind="continuation", tenant=tenant, principal=caller.principal,
                            scopes=[], position=0, bind=caller.session_id,
                            extra={"r": revision, "s": span, "n": neighbors, "d": detail, "f": end})
        rest = min(delivery.sizer.count(text[end:hi].decode("utf-8")), CLASS_LIMITS["recall"])
        return Content(render(lo_n, True), [revision], "cut", detail, {**counts, "returned_bytes": end - a},
                       [{"tool": "upms_expand", "args": {"continuation": cont}, "estimated_content_ref": rest}])

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id, operation="expand",
                         class_limit=CLASS_LIMITS["recall"], max_content=max_content, task_ref=task_ref,
                         scopes=[scope], home_scope=home_scope, build=build)
