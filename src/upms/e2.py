"""Exact lookup over recorded structural values (D2 §4, D4 §§9.1–9.6)."""
from __future__ import annotations

import hmac
from collections import defaultdict
from dataclasses import dataclass, field

from cryptography.exceptions import InvalidTag

from . import authz, canonical, eq, index, lexical, rendering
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
        "SELECT declaration_no, declaration_kind, referent_ref, sealed FROM canonical.declaration"
        " WHERE tenant_id = %s AND revision_id = %s"
        " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = %s"
        " AND t.logical_or_revision_id = canonical.declaration.referent_ref)"
        " ORDER BY declaration_no", (tenant, revision, tenant)))
    return tags, declarations


def sources(spans, raw, metadata):
    """Yield a value and its typed canonical locator. Called under the job's leases."""
    first = spans[0]
    end = 0
    for start, length in metadata["insertions"]:
        if start < end or length <= 0 or start + length > len(raw):
            raise ValueError("rendering locator")
        end = start + length
    for span in spans:
        for tag in metadata["tags"]:
            yield "tag", tag, span.ref, ()
        for hit in eq.extract(raw[span.start:span.end], span.ref, span.start):
            yield hit.kind, hit.value, hit.span, hit.byte_range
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

    def seal(self, tenant, key):
        values = (self.postings, sorted(self.postings),
                  {"spans": self.span_count, "identifiers": sum(map(len, self.postings.values()))})
        return tuple(index.encode(tenant, self.segment, part, key, value)
                     for part, value in zip((index.POSTINGS, index.SUMMARY, index.STATISTICS), values, strict=True))


@dataclass
class Lookup:
    routes: dict[tuple[str, int], list[dict]] = field(default_factory=dict)
    evaluated: set[tuple[str, int]] = field(default_factory=set)
    satisfied: set[tuple[str, int]] = field(default_factory=set)
    parts: dict[str, index.Part] = field(default_factory=dict)
    unavailable: str | None = None


def _canonical_match(snapshot, span, atom, locator, jobs):
    conn, tenant = snapshot.conn, snapshot.tenant
    lease = jobs.unit_key(conn, span.revision)
    with lexical.statement_deadline(conn, lease.deadline, jobs.clock):
        payload = lexical.payload(jobs.store, tenant, span.payload_ref, lease, jobs.clock)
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
            matched = tuple(locator)
            value = payload[matched[0]:matched[1]].decode()
        if value != atom.value:
            return False, None
        text = payload[lo:hi].decode()
        lease.use(jobs.clock)
    extra = {}
    via = {"tag": "tag", "declared": "declaration", "referent": "declaration"}.get(atom.kind, "extraction")
    if span.original_revision is not None:
        inserted, original, source = jobs.render_input(conn, span)
        if matched is not None:
            projected = rendering.project(matched, inserted, source.start)
            if not rendering.intersects(matched, inserted) and any(
                    (hit.kind, hit.value, hit.byte_range) == (atom.kind, value, projected)
                    for hit in eq.extract(original.encode(), source.ref, source.start)):
                return True, None
            via = "rendering_insertion"
        extra = {"rendered_text": text, "insertion_ranges": inserted,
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
    if atom.kind == "key":
        # The scope registry is the E2 store for coordination keys. Ordinary spans have
        # no key field, even when their text contains the spelling of a key.
        result.evaluated.update(s.ref for s in snapshot.spans)
        return result
    if ready is None or not segments:
        result.unavailable = "e2_unbuilt"
        return result
    try:
        current = _checked_key(jobs, conn, tenant, scope, ready)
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
            result.parts[segment.identity] = index.Part("unevaluated", len(spans), halt)
            continue
        try:
            if segment.version != eq.VERSION:
                raise UpmsError("payload_unavailable", reason="extractor_version")
            if jobs.clock() >= current.deadline:
                current = _checked_key(jobs, conn, tenant, scope, ready)
            lease = current if segment.key_version == ready[0] else jobs.index_key(conn, scope, segment.key_version)
            bindings = (tenant, scope, segment.identity)
            with lexical.statement_deadline(conn, min(lease.deadline, current.deadline), jobs.clock):
                row = conn.execute(
                    "SELECT b.postings, b.summary, b.statistics FROM serving.e2_body b"
                    " WHERE b.tenant_id = %s AND b.scope_id = %s AND b.segment_id = %s", bindings).fetchone()
            if row is None:
                raise UpmsError("payload_unavailable", reason="body_missing")
            # Each posting is authorized by the eligible canonical span in this snapshot.
            postings, summary, stats = row
            key = lease.use(jobs.clock)
            if summary is None or stats is None or (index.digest(summary), index.digest(stats)) != (
                    segment.summary_ref, segment.stats_ref):
                raise ValueError("E2 metadata integrity")
            index.decode(tenant, segment, index.SUMMARY, key, summary)
            index.decode(tenant, segment, index.STATISTICS, key, stats)
            locators = index.decode(tenant, segment, index.POSTINGS, key, postings)
            selected = locators.get(term_hash(key, atom.kind, atom.value), ())
            del key, locators
            lease.use(jobs.clock)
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
                    confirmed, hit = _canonical_match(snapshot, spans[ref], atom, locator, jobs)
                except (UpmsError, ValueError, InvalidTag, KeyError, TypeError):
                    eligible.discard(ref)
                    pending.pop(ref, None)
                    matched.discard(ref)
                    status, reason = "unevaluated", "canonical_or_key_unavailable"
                else:
                    if confirmed:
                        matched.add(ref)
                    if hit:
                        pending.setdefault(ref, []).append(hit)
            lease.use(jobs.clock)
            current.use(jobs.clock)
            result.evaluated.update(eligible)
            result.satisfied.update(matched)
            result.routes.update(pending)
        except UpmsError as exc:
            status, reason = "unevaluated", exc.fields.get("reason", "index_key")
        except InvalidTag:
            status, reason = "unevaluated", "segment_key_or_integrity"
        except (ValueError, TypeError, KeyError, AttributeError):
            status, reason = "unevaluated", "segment_integrity"
        result.parts[segment.identity] = index.Part(status, len(spans), reason)
    pending = delta - result.evaluated
    result.parts["delta"] = index.Part("unevaluated" if pending else "evaluated", len(delta),
                                       "rule_extraction_pending_or_unavailable" if pending else None)
    return result


def _checked_key(jobs, conn, tenant, scope, ready):
    version, check = ready
    lease = jobs.index_key(conn, scope, version)
    if not hmac.compare_digest(index.key_check(lease.use(jobs.clock), tenant, scope, version, "E2"), check):
        raise UpmsError("payload_unavailable", reason="index_key")
    return lease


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


def structural_kinds(node):
    if isinstance(node, eq.Structural):
        return {node.kind}
    if isinstance(node, lexical.Not):
        return structural_kinds(node.operand)
    if isinstance(node, (lexical.And, lexical.Or)):
        return set().union(*(structural_kinds(p) for p in node.operands))
    return set()


def coordination_key(conn, jobs, key, value):
    """Exact E2 lookup in a readable registry entry, with canonical collision checking."""
    from .coordination import _identifier_digest

    identifier = key.identifier if value == key.key_id else value
    lease = jobs.index_key(conn, key.scope, key.index_key_version)
    digest = _identifier_digest(lease.use(jobs.clock), key.scope, key.system, identifier)
    if key.identifier_hmac is None:
        raise UpmsError("payload_unavailable", reason="index_key")
    return hmac.compare_digest(digest, key.identifier_hmac) and identifier == key.identifier


def coordination_formula(node, lexical_match, key_match):
    """Evaluate a coordination formula, preserving unknowns and its positive key facts."""
    if isinstance(node, Literal):
        if isinstance(node.atom, eq.Structural):
            if node.atom.kind != "key":
                return None, ()
            matched = key_match(node.atom.value)
            facts = (node.atom.value,) if matched and not node.negated else ()
        else:
            matched, facts = lexical_match(node.atom), ()
        return (None if matched is None else matched != node.negated), facts
    children = [coordination_formula(child, lexical_match, key_match) for child in node.children]
    states = [state for state, _ in children]
    decisive = not node.conjunction
    state = decisive if decisive in states else None if None in states else node.conjunction
    return state, tuple(fact for yes, facts in children if yes for fact in facts) if state else ()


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

    def collect(node):
        if isinstance(node, Literal):
            if isinstance(node.atom, eq.Structural):
                if node.atom not in queries:
                    queries[node.atom] = lookup(snapshot, node.atom, jobs, catalog=catalog, stop=stop)
                route = queries[node.atom]
                facts = route.routes
            else:
                route = jobs.evaluate(snapshot, node.atom, stop=stop)
                lexicals.append(route)
                # A lexical leaf may present an empty-range rendering hit on its own.
                # The complete formula decides whether that rendering needs a fact.
                facts = {ref: witnesses for ref, witnesses in route.route_matches.items() if route.matches[ref]}
            return ({ref: (ref in route.satisfied) != node.negated for ref in route.evaluated},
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
    for ref, yes in states.items():
        span = population[ref]
        if yes and ref not in matches and span.citation not in matches:
            matches[ref] = [index.rendering_fact_without_ranges(span)]
    return ExactExecution(snapshot.position, matches, unknown, lexicals, queries)
