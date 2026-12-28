"""Exact lookup over recorded structural values (D2 §4, D4 §§9.1–9.6)."""
from __future__ import annotations

import hmac
from collections import defaultdict
from dataclasses import dataclass, field

from cryptography.exceptions import InvalidTag

from . import analyzer, authz, borders, canonical, crypto, eq, index, lexical, rendering
from .errors import UpmsError

READING = "E2 covers only values recorded by the named version; absence says nothing about missed identifiers."


def term_hash(key, kind, value, version=eq.VERSION):
    return hmac.digest(key, b"upms/E2/identifier\0" + canonical.dumps([version, kind, value]), "sha256").hex()


def _declaration(tenant, revision, number, kind, referent, sealed, key):
    if kind == "referent":
        return "referent", referent
    if kind == "index_term":
        return "declared", rendering.open_field(key, tenant, revision, f"declaration:{number}", sealed)["term"]
    return None, None


def fields(conn, tenant, revision):
    tags, = conn.execute("SELECT restriction_tags FROM canonical.record WHERE tenant_id = %s AND revision_id = %s",
                         (tenant, revision)).fetchone()
    declarations = list(conn.execute(
        "SELECT declaration_no, declaration_kind, referent_ref, sealed"
        " FROM canonical.declaration d WHERE tenant_id = %s AND revision_id = %s"
        " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = %s"
        " AND t.logical_or_revision_id = d.referent_ref)"
        " ORDER BY declaration_no", (tenant, revision, tenant)))
    return tags, declarations


def sources(spans, raw, metadata, step=lambda: None, place=None):
    """Yield a value and its typed canonical locator. Called under the job's leases, which ``step`` checks.
    With ``place``, an ``analyzer.Place`` in the one span, only the part that begins there is read."""
    first = spans[0]
    end = 0
    for start, length in metadata["insertions"]:
        if start < end or length <= 0 or start + length > len(raw):
            raise ValueError("rendering locator")
        end = start + length
    for span in spans:
        if place is None or not place.byte:
            for tag in metadata["tags"]:
                yield "tag", tag, span.ref, ()
        start, end = span.start + (place.byte if place is not None else 0), span.end
        if place is not None:
            text = raw[start:end].decode("utf-8")
            end = start + len(text[:analyzer.part_end(text, eq.PART_END)].encode("utf-8"))
            del text
        for hit in eq.extract(raw[start:end], span.ref, start, step):
            yield hit.kind, hit.value, hit.span, hit.byte_range
        if end < span.end:
            place.next = analyzer.Place(end - span.start)
            return
    # Declarations are revision fields with no byte offsets. Cite the first span.
    for no, domain, value in metadata["declarations"]:
        if first.number == 0 and isinstance(value, str) and value:
            yield domain, value, first.ref, (no,)


class Builder:
    def __init__(self, segment):
        self.segment = segment
        self.postings = defaultdict(list)
        self.span_count = 0

    def add(self, kind, value, span, locator, key):
        digest = term_hash(key, kind, value, self.segment.version)
        self.postings[digest].append([*span, *locator])

    def _entries(self, term):
        entries = self.postings[term]
        for at in range(0, len(entries), index.PIECE):
            yield ("," if at else "") + canonical.dumps(entries[at:at + index.PIECE])[1:-1].decode()

    def seal(self, tenant, key):
        return index.seal_parts(tenant, self.segment, key, self.postings, self._entries, lambda terms: canonical.dumps({
            "spans": self.span_count, "identifiers": sum(map(len, self.postings.values()))}).decode())


@dataclass
class Lookup:
    routes: dict[tuple[str, int], list[dict]] = field(default_factory=dict)
    evaluated: set[tuple[str, int]] = field(default_factory=set)
    satisfied: set[tuple[str, int]] = field(default_factory=set)
    parts: dict[str, index.Part] = field(default_factory=dict)
    unavailable: str | None = None


def _canonical_value(snapshot, span, atom, locator, jobs):
    """``(value, its byte range, the span's text)``, or ``None``: neither the key nor the rest of the text is kept."""
    conn, tenant = snapshot.conn, snapshot.tenant
    lease = None

    def key():
        nonlocal lease
        lease = jobs.unit_key(conn, span.revision)
        return lease

    payload = lexical.payload(jobs.store, tenant, span.payload_ref, key, jobs.clock)
    with lexical.statement_deadline(conn, lease.deadline, jobs.clock):
        lo, hi = span.start, span.end
        if atom.kind == "tag":
            row = conn.execute("SELECT restriction_tags FROM canonical.record WHERE tenant_id = %s AND revision_id = %s",
                               (tenant, span.revision)).fetchone()
            value = atom.value if not locator and atom.value in row[0] else None
            matched = None
        elif atom.kind in ("declared", "referent"):
            if len(locator) != 1:
                raise ValueError("declaration locator")
            row = conn.execute(
                "SELECT declaration_kind, referent_ref, sealed FROM canonical.declaration"
                " WHERE tenant_id = %s AND revision_id = %s AND declaration_no = %s",
                (tenant, span.revision, locator[0])).fetchone()
            if row is None:
                raise ValueError("missing declaration")
            kind, value = _declaration(tenant, span.revision, locator[0], *row, lease.use(jobs.clock))
            if kind != atom.kind:
                value = None
            if kind == "referent" and snapshot.caller is not None and not authz.readable(conn, snapshot.caller, value):
                value = None
            matched = None
        else:
            if len(locator) != 2 or not lo <= locator[0] < locator[1] <= hi:
                raise ValueError("extraction locator")
            lease.use(jobs.clock)
            matched = tuple(locator)
            value = payload[matched[0]:matched[1]].decode()
        lease.use(jobs.clock)
        if value != atom.value:
            return None
        text = payload[lo:hi].decode()
        lease.use(jobs.clock)
        return value, matched, text


def _canonical_match(snapshot, span, atom, locator, jobs):
    found = _canonical_value(snapshot, span, atom, locator, jobs)
    if found is None:
        return False, None
    value, matched, text = found
    lo, hi, extra = span.start, span.end, {}
    via = {"tag": "tag", "declared": "declaration", "referent": "declaration"}.get(atom.kind, "extraction")
    if span.original_revision is not None:
        found = text = None                                 # files are read next (F-B19-02)
        inserted, original, source, rendered = jobs.render_input(snapshot.conn, span)
        if matched is not None:
            projected = rendering.project(matched, inserted, source.start)
            if not rendering.intersects(matched, inserted) and any(
                    (hit.kind, hit.value, hit.byte_range) == (atom.kind, value, projected)
                    for hit in eq.extract(original.encode(), source.ref, source.start)):
                return True, None
            via = "rendering_insertion"
        extra = {"rendered_text": rendered, "insertion_ranges": inserted,
                 "modality": "interpretation", "act_state": "unconfirmed",
                 "span_classes": span.source_classes}
        text, lo, hi = original, source.start, source.end
    return True, {"via": via,
            "representation": span.representation, "revision": span.revision, "span": span.citation,
            "byte_range": (lo, hi), "match_range": matched, "text": text, "value": value,
            "kind": atom.kind, "extractor_version": eq.VERSION, "assessments": [], **extra}


def lookup(snapshot, atom, jobs, *, catalog=None, stop=None):
    """Use only published records. Unprocessed inputs remain unknown, including under NOT."""
    tenant, scope, conn = snapshot.tenant, snapshot.scope, snapshot.conn
    segments, ready = catalog if catalog is not None else _catalog(snapshot)
    result = Lookup()
    if ready is None or not segments:
        result.unavailable = "e2_unbuilt"
        return result

    def held(version):
        """The index key of one version. The scope's own is checked against the published catalog."""
        lease = jobs.index_key(conn, scope, version)
        if version == ready[0] and not hmac.compare_digest(
                index.key_check(lease.use(jobs.clock), tenant, scope, version, "E2"), ready[1]):
            raise UpmsError("payload_unavailable", reason="index_key")
        return lease

    def select(segment):
        """The atom's locators in one segment, read and decrypted within one lease of each key."""
        current = held(ready[0])
        lease = current if segment.key_version == ready[0] else held(segment.key_version)
        with lexical.statement_deadline(conn, min(lease.deadline, current.deadline), jobs.clock):
            row = conn.execute(
                "SELECT b.postings, b.summary, b.statistics FROM serving.e2_body b"
                " WHERE b.tenant_id = %s AND b.scope_id = %s AND b.segment_id = %s",
                (tenant, scope, segment.identity)).fetchone()
        if row is None:
            raise UpmsError("payload_unavailable", reason="body_missing")
        postings, summary, stats = row
        if summary is None or stats is None or (index.digest(summary), index.digest(stats)) != (
                segment.summary_ref, segment.stats_ref):
            raise ValueError("E2 metadata integrity")
        index.decode(tenant, segment, index.SUMMARY, lease.use(jobs.clock), summary)
        index.decode(tenant, segment, index.STATISTICS, lease.use(jobs.clock), stats)
        locators = index.decode(tenant, segment, index.POSTINGS, lease.use(jobs.clock), postings)
        selected = locators.get(term_hash(lease.use(jobs.clock), atom.kind, atom.value), ())
        lease.use(jobs.clock)
        current.use(jobs.clock)
        return selected

    def confirm(span, locator):
        with lexical.statement_deadline(conn, until, jobs.clock):
            answer = _canonical_match(snapshot, span, atom, locator, jobs)
        if jobs.clock() >= until:
            raise lexical.LeaseEnded("key_deadline")
        return answer

    try:
        until = held(ready[0]).deadline                     # no key waits for the files read next (F-B19-02)
    except UpmsError:
        result.unavailable = "index_key"
        return result

    assigned, uncovered = index.coverage(snapshot.spans, segments, eq.VERSION)
    delta = {s.ref for s in uncovered}
    for segment in segments:
        spans = {s.ref: s for s in assigned.get(segment.identity, ())}
        status, reason = "evaluated", None
        if not spans:
            # Nothing of the population is here.
            result.parts[segment.identity] = index.Part("evaluated", 0)
            continue
        halt = stop(result.satisfied) if stop is not None else None
        if halt is not None:
            result.parts[segment.identity] = index.Part("unevaluated", len(spans), halt, frozenset(spans))
            continue
        try:
            if segment.version != eq.VERSION:
                raise UpmsError("payload_unavailable", reason="extractor_version")
            selected = select(segment)
            # Each posting is authorized by the eligible canonical span in this snapshot.
            eligible = set(spans)
            pending = {}
            matched = set()
            for revision, number, *locator in selected:
                ref = (revision, number)
                if ref not in eligible:
                    continue
                halt = stop(result.satisfied | matched) if stop is not None else None
                if halt is not None:
                    # Stop with what was checked; the rest of this segment is reported unevaluated.
                    eligible = {r for r in eligible if r in matched or r in pending}
                    status, reason = "unevaluated", halt
                    break
                try:
                    confirmed, hit = confirm(spans[ref], locator)
                except (UpmsError, ValueError, InvalidTag, KeyError, TypeError):
                    eligible.discard(ref)
                    pending.pop(ref, None)
                    matched.discard(ref)
                    status, reason = "unevaluated", "canonical_or_key_unavailable"
                    continue
                if confirmed:
                    matched.add(ref)
                if hit:
                    pending.setdefault(ref, []).append(hit)
            crypto.check()
            result.evaluated.update(eligible)
            result.satisfied.update(matched)
            result.routes.update(pending)
        except UpmsError as exc:
            status, reason = "unevaluated", exc.fields.get("reason", "index_key")
        except InvalidTag:
            status, reason = "unevaluated", "segment_key_or_integrity"
        except (ValueError, TypeError, KeyError, AttributeError):
            status, reason = "unevaluated", "segment_integrity"
        pending_spans = frozenset(spans.keys() - result.evaluated) if status == "unevaluated" else frozenset()
        result.parts[segment.identity] = index.Part(status, len(spans), reason, pending_spans)
    pending = delta - result.evaluated
    result.parts["delta"] = index.Part("unevaluated" if pending else "evaluated", len(delta),
                                       "rule_extraction_pending_or_unavailable" if pending else None,
                                       frozenset(pending))
    return result


def _catalog(snapshot):
    ready = snapshot.conn.execute("SELECT key_version, key_check FROM serving.e2_ready"
                                  " WHERE tenant_id = %s AND scope_id = %s",
                                  (snapshot.tenant, snapshot.scope)).fetchone()
    return index.published(snapshot.conn, snapshot.tenant, snapshot.scope, "E2"), ready


@dataclass(frozen=True)
class Formula:
    conjunction: bool
    children: tuple


@dataclass(frozen=True)
class Literal:
    atom: eq.Structural | lexical.Plan
    negated: bool = False


@dataclass(frozen=True)
class ExactPlan:
    root: Formula | Literal


@dataclass
class ExactExecution:
    position: int
    matches: dict[tuple[str, int], list[dict]]
    unevaluated_spans: set[tuple[str, int]]
    e1: list[index.Execution]
    e2: dict[eq.Structural, Lookup]
    reading: str = READING
    assessments: list = field(default_factory=list)
    border_spans: set[tuple[str, int]] = field(default_factory=set)
    border_stopped: bool = False

    @property
    def absence(self):
        return (not self.matches and not self.unevaluated_spans
                and all(route.unavailable is None and all(p.status == "evaluated" for p in route.parts.values())
                        for route in self.e2.values())
                and all(route.unavailable is None and not route.pruning_disabled
                        and (route.rendering is None or route.rendering.unavailable is None) for route in self.e1))

    @property
    def answer_support(self):
        return {"assessed": 0, "unassessed": len(self.matches)}


def contains_structural(node):
    if isinstance(node, eq.Structural):
        return True
    if isinstance(node, lexical.Not):
        return contains_structural(node.operand)
    if isinstance(node, (lexical.And, lexical.Or)):
        return any(contains_structural(p) for p in node.operands)
    return False


def compile_plan(predicate, language, script):
    def compile_(node, negated=False):
        if isinstance(node, eq.Structural):
            if not isinstance(node.kind, str) or node.kind not in eq.KINDS or not isinstance(node.value, str) \
                    or not node.value or len(node.value) > (1 << 20):
                raise UpmsError("plan_invalid", reason="structural_atom")
            return Literal(node, negated)
        if isinstance(node, lexical.Not):
            return compile_(node.operand, not negated)
        if isinstance(node, (lexical.And, lexical.Or)):
            if not node.operands:
                raise UpmsError("plan_invalid", reason="empty_boolean")
            return Formula(isinstance(node, lexical.And) != negated,
                           tuple(compile_(child, negated) for child in node.operands))
        return Literal(lexical.compile_plan(node, language, script), negated)
    return ExactPlan(compile_(predicate))


def evaluate(snapshot, plan, jobs, *, stop=None):
    """Combine only predicates on the same span, retaining the successful route facts."""
    catalog = _catalog(snapshot)
    queries = {}
    lexicals = []
    population = {span.ref: span for span in snapshot.spans}
    left_open = set()

    def references(node):
        if isinstance(node, Literal):
            if isinstance(node.atom, eq.Structural) and node.atom.kind not in ("declared", "referent", "tag", "key"):
                yield borders.spelling(node.atom.value, reference=True)
        else:
            for child in node.children:
                yield from references(child)

    reference_spellings = set(references(plan.root)) - {""}
    possible = snapshot.border_candidates(snapshot.spans, reference_spellings, index_key=jobs.index_key,
                                          clock=jobs.clock, stop=stop)
    if possible is None:
        return ExactExecution(snapshot.position, {}, set(population), [], {}, border_stopped=True)

    def collect(node):
        if isinstance(node, Literal):
            if isinstance(node.atom, eq.Structural):
                if node.atom not in queries:
                    queries[node.atom] = lookup(snapshot, node.atom, jobs, catalog=catalog, stop=stop)
                route = queries[node.atom]
                facts = route.routes
                spelling = borders.spelling(node.atom.value, reference=True)
                pending = {ref for ref, words in possible.items() if spelling in words} - route.satisfied
                left_open.update(pending)
                evaluated = route.evaluated - pending
            else:
                route = jobs.evaluate(snapshot, node.atom, stop=stop)
                lexicals.append(route)
                # A lexical leaf may present an empty-range rendering hit on its own.
                # The complete formula decides whether that rendering needs a fact.
                facts = {ref: witnesses for ref, witnesses in route.route_matches.items() if route.matches[ref]}
                evaluated = route.evaluated
            return ({ref: (ref in route.satisfied) != node.negated for ref in evaluated},
                    {} if node.negated else facts)
        children = [collect(child) for child in node.children]
        values, facts = {}, {}
        for ref in population:
            states = [values.get(ref) for values, _ in children]
            if node.conjunction:
                state = False if False in states else None if None in states else True
            else:
                state = True if True in states else None if None in states else False
            if state is not None:
                values[ref] = state
            if state:
                matches = [fact for (_, child), yes in zip(children, states, strict=True) if yes
                           for fact in child.get(ref, [])]
                if matches:
                    facts[ref] = matches
        return values, facts

    states, facts = collect(plan.root)
    matches = {ref: facts.get(ref, []) for ref, yes in states.items()
               if yes and (ref in facts or population[ref].original_revision is None)}
    unknown = set(population) - states.keys()
    for route in lexicals:
        route.settle(unknown)
    for ref, yes in states.items():
        span = population[ref]
        if yes and ref not in matches and span.citation not in matches:
            matches[ref] = [index.rendering_fact_without_ranges(span)]
    return ExactExecution(snapshot.position, matches, unknown, lexicals, queries,
                          border_spans=left_open & unknown)
