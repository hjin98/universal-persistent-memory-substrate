"""Amendment 6 border signs. Compare spellings to signs without reading across spans."""
from array import array
from bisect import bisect_right
from itertools import groupby
import unicodedata

import regex

from . import analyzer

WIDTH = 4
IDENTITY = [analyzer.VERSION, regex.__version__, unicodedata.unidata_version, WIDTH]
SPACE = regex.compile(r"\p{White_Space}+")
CLUSTER = "cluster"
REASON = "span_border"
NOTICE = ("Some phrases or references can be missed where the language or script changes or a sentence ends. "
          "Try the parts separately.")


def spelling(text, *, reference=False):
    normalized = SPACE.sub(" ", analyzer.normalize(text)[0])
    return normalized.strip(" ") if reference else analyzer._OUTER.sub("", normalized)


def signs(raw, cuts, step=analyzer.no_step):
    normalized, starts, ends = analyzer.normalize(raw.decode("utf-8"), step)
    pieces, starts_at, ends_at = [], array("I"), array("I")
    prev = 0
    for count, match in enumerate(SPACE.finditer(normalized)):
        if count % analyzer.STEP == 0:
            step()
        first, last = match.span()
        pieces.extend((normalized[prev:first], " "))
        starts_at.extend(starts[prev:first])
        ends_at.extend(ends[prev:first])
        starts_at.append(starts[first])
        ends_at.append(ends[last - 1])
        prev = last
    pieces.append(normalized[prev:])
    starts_at.extend(starts[prev:])
    ends_at.extend(ends[prev:])
    text = "".join(pieces)
    out = []
    for cut in cuts:
        step()
        original = bisect_right(ends, cut)
        if original < len(normalized) and starts[original] < cut:
            cluster_end = bisect_right(ends, ends[original], lo=original)
            if not SPACE.fullmatch(normalized[original:cluster_end]):
                out.append(CLUSTER)
                continue
        right = bisect_right(ends_at, cut)
        left = right - 1
        space = False
        if right < len(text) and starts_at[right] < cut:
            right += 1
            space = True
        if left >= 0 and text[left] == " ":
            left -= 1
            space = True
        if right < len(text) and text[right] == " ":
            right += 1
            space = True
        out.append([text[max(0, left + 1 - WIDTH):left + 1], space, text[right:right + WIDTH]])
    return out


def valid(sign):
    return sign == CLUSTER or (isinstance(sign, list) and len(sign) == 3
                               and isinstance(sign[0], str) and isinstance(sign[2], str)
                               and type(sign[1]) is bool and len(sign[0]) <= WIDTH and len(sign[2]) <= WIDTH
                               and not sign[0].endswith(" ") and not sign[2].startswith(" "))


def possible(sign, query):
    if sign is None or sign == CLUSTER:
        return bool(query)
    left, space, right = sign
    if not query or not left or not right:
        return False
    middle = " " if space else ""
    hinge = left[-1] + middle + right[0]
    at = query.find(hinge)
    while at >= 0:
        split = at + 1
        tail = split + len(middle)
        before, after = min(split, len(left)), min(len(query) - tail, len(right))
        if query[split - before:split] == left[-before:] and query[tail:tail + after] == right[:after]:
            return True
        at = query.find(hinge, at + 1)
    return False


def gap_maps(conn, tenant, revisions):
    """Known cuts and whether the map proves every inherited gap."""
    if not revisions:
        return {}
    return {ref: gap_map(offsets, nested) for ref, offsets, nested in conn.execute(
        "SELECT e.revision_id, e.redaction_offsets, EXISTS (SELECT 1 FROM canonical.ancestry_edge a"
        " JOIN canonical.ancestry_edge p ON p.tenant_id=a.tenant_id AND p.child_revision=a.parent_ref"
        " AND p.edge_kind='redaction_of' WHERE a.tenant_id=e.tenant_id AND a.child_revision=e.revision_id"
        " AND a.edge_kind='redaction_of') FROM canonical.event e"
        " WHERE e.tenant_id=%s AND e.revision_id=ANY(%s)", (tenant, list(revisions)))}


def gap_map(offsets, nested):
    complete = not nested
    if isinstance(offsets, dict):
        gaps = offsets.get("gaps")
        if isinstance(gaps, list):
            return gaps, offsets.get("complete", True) is True
        offsets, complete = offsets.get("offsets"), False
    return [start for start, _, _ in (offsets or [])[1:]], complete


def redaction_map(offsets, gaps, complete=True):
    inside = {start + gap - old for start, end, old in offsets for gap in gaps
              if old < gap < old + end - start}
    inside.update(start for start, _, _ in offsets[1:])
    return {"offsets": offsets, "gaps": sorted(inside), **({} if complete else {"complete": False})}


def runs(spans, gaps):
    """Break at missing neighbors, a change of representation, or a retained-byte discontinuity."""
    for _, spans in groupby(sorted(spans, key=lambda s: s.ref), key=lambda s: s.revision):
        run = []
        for span in spans:
            if run and (span.number != run[-1].number + 1 or span.start != run[-1].end
                        or span.start in gaps):
                if len(run) > 1:
                    yield run
                run = []
            run.append(span)
        if len(run) > 1:
            yield run


def queries(node):
    if hasattr(node, "spelling"):
        return {node.spelling} - {""}
    return set().union(*(queries(child) for child in node.operands))
