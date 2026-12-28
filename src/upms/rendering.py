"""Author insertions over one canonical original span."""
from __future__ import annotations

import json
from dataclasses import dataclass

from . import authz, crypto, graph
from .errors import UpmsError
from .ids import is_id


@dataclass(frozen=True)
class Edit:
    revision: str
    span: int
    edits: list[dict]
    context: list[str]

    def logical(self):
        return {"of_revision": self.revision, "of_span": self.span, "edits": self.edits,
                "context_drawn_on": self.context}

    def dependencies(self):
        return dict.fromkeys([self.revision, *self.links(), *self.context])

    def links(self):
        return list(dict.fromkeys(e["link_ref"] for e in self.edits))

    def authorize(self, conn, tenant, caller):
        from . import opening

        budget = [graph.NODES]
        if not all(authz.readable(conn, caller, ref, remaining=budget) for ref in self.dependencies()):
            raise UpmsError("not_found_or_unauthorized")
        retired = inactive(conn, tenant, self.dependencies())
        if retired:
            raise UpmsError("not_found_or_unauthorized")
        if opening.waiting(opening.state(conn, tenant, self.revision)):
            raise opening.unavailable(self.revision)
        row = conn.execute(
            "SELECT s.byte_start, s.byte_end FROM canonical.open_span s"
            " JOIN canonical.event e USING (tenant_id, revision_id)"
            " JOIN canonical.record r USING (tenant_id, revision_id)"
            " WHERE s.tenant_id = %s AND s.revision_id = %s AND s.span_no = %s AND r.kind = 'event'"
            " AND e.channel <> 'task_checkpoint'",
            (tenant, self.revision, self.span)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return row


def dependencies_allow(conn, tenant, revision, ancestors, remaining, allowed, *, current=None, deleted_link=None):
    """Visit one rendering's source and links under the shared authorization budget."""
    row = conn.execute("SELECT of_revision, edit_link_refs FROM canonical.rendering"
                       " WHERE tenant_id = %s AND revision_id = %s", (tenant, revision)).fetchone()
    if row is None:
        return False
    source, links = row
    parents = ancestors | {revision}
    if len(parents) > graph.HOPS or len(links) + 1 > remaining[0]:
        return False
    return ((current is None or current({revision, source, *links}))
            and allowed(source, parents, remaining)
            and all(allowed(ref, parents, remaining)
                    or deleted_link is not None and remaining[0] > 0 and deleted_link(ref) for ref in links))


def dependents(conn, tenant, revision):
    """Follow the same source and edit edges in reverse for every potentially eligible rendering."""
    seen = {revision}
    frontier = seen.copy()
    for _ in range(graph.HOPS):
        # One lookup in each index for each reference: with many at once the planner compares every pair instead.
        frontier = {ref for ref, in conn.execute(
            "SELECT named.revision_id FROM unnest(%s::text[]) f(ref) CROSS JOIN LATERAL ("
            "SELECT revision_id FROM canonical.rendering WHERE tenant_id = %s AND of_revision = f.ref UNION ALL "
            "SELECT revision_id FROM canonical.rendering WHERE tenant_id = %s AND edit_link_refs ? f.ref) named",
            (list(frontier), tenant, tenant))} - seen
        if not frontier:
            break
        seen.update(frontier)
    return seen


def inactive(conn, tenant, revisions):
    """Dependency controls committed at the snapshot; tombstones are checked separately."""
    if not revisions:
        return set()
    refs = list(revisions)
    retired = conn.execute(
        "SELECT jsonb_array_elements_text(c.target_refs) AS ref FROM canonical.control c"
        " WHERE c.tenant_id = %s AND c.control_kind IN ('correction', 'redaction')"
        " AND c.state = 'applied' AND c.reason_class IS DISTINCT FROM 'language_tag' AND c.target_refs ?| %s"
        " UNION SELECT prior_revision FROM canonical.record WHERE tenant_id = %s AND prior_revision = ANY(%s)"
        " UNION SELECT parent_ref FROM canonical.ancestry_edge WHERE tenant_id = %s"
        " AND edge_kind = 'redaction_of' AND parent_ref = ANY(%s)", (tenant, refs, tenant, refs, tenant, refs))
    return {ref for ref, in retired if ref in revisions}


def parse(revision, span, edits, context):
    if not is_id(revision) or type(span) is not int or not 0 <= span <= 2**31 - 1:
        raise UpmsError("not_found_or_unauthorized")
    if not isinstance(context, list) or not all(is_id(ref) for ref in context):
        raise UpmsError("capture_rejected", reason="rendering_context")
    if not isinstance(edits, list) or not edits:
        raise UpmsError("capture_rejected", reason="rendering_edit")
    for e in edits:
        if (not isinstance(e, dict) or set(e) != {"insert_at", "text", "link_ref", "basis"}
                or type(e["insert_at"]) is not int or e["insert_at"] < 0
                or not isinstance(e["text"], str) or not e["text"]
                or not is_id(e["link_ref"]) or not isinstance(e["basis"], str) or not e["basis"].strip()):
            raise UpmsError("capture_rejected", reason="rendering_edit")
        try:
            e["text"].encode("utf-8")
            e["basis"].encode("utf-8")
        except UnicodeEncodeError:
            raise UpmsError("capture_rejected", reason="invalid_utf8") from None
    if len({revision, *context, *(e["link_ref"] for e in edits)}) >= graph.NODES:
        raise UpmsError("capture_rejected", reason="ancestry_limit")
    return Edit(revision, span, sorted(edits, key=lambda e: e["insert_at"]), context)


def apply(original: bytes, edits: list[dict]) -> bytes:
    pieces, previous = [], 0
    for edit in edits:
        at = edit["insert_at"]
        if at > len(original) or (at < len(original) and original[at] & 0xC0 == 0x80):
            raise UpmsError("capture_rejected", reason="rendering_offset")
        pieces.extend((original[previous:at], edit["text"].encode("utf-8")))
        previous = at
    return b"".join([*pieces, original[previous:]])


def insertion_ranges(edits):
    shift = 0
    for edit in edits:
        start = edit["insert_at"] + shift
        size = len(edit["text"].encode("utf-8"))
        yield start, start + size
        shift += size


def intersects(interval, insertions):
    lo, hi = interval
    return any(lo < end and start < hi for start, end in insertions)


def project(interval, insertions, source_start):
    """Translate rendered offsets to original offsets by removing inserted bytes."""
    return tuple(source_start + at - sum(max(0, min(at, end) - start) for start, end in insertions)
                 for at in interval)


def open_field(key, tenant, revision, purpose, sealed):
    return json.loads(crypto.open_sealed(key, tenant, revision, purpose, sealed))
