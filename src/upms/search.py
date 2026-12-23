"""Retrieval: ``search`` (D4 §§10.1–10.5) under retrieval configuration 1.

Eligibility comes first (core §10.1, annex R5). Each readable scope's population is fixed
under §7.1 by an ``index.Snapshot`` bound to the caller, then narrowed by the request's
filters, before any route, statistic, ordering key, count or excerpt sees a span. Every
number the answer shows is computed from that population alone.

The plan compiler is deterministic code (``COMPILER_VERSION``); no model runs in it. The
only model use is the similarity route's query embedding, which runs outside any snapshot,
before candidates are read, under the foreground lane and the disk reserve.
"""
from __future__ import annotations

import hashlib
from heapq import nsmallest
import bisect
from contextlib import contextmanager
import json
import math
import re
import time
from time import monotonic as accounting_clock
from dataclasses import dataclass, field, replace

import psycopg
from psycopg.types.json import Jsonb

from . import analyzer, authz, capture, checkpoint, coordination, embedding, eq, escalation, index, lexical, rendering, similarity, tokens
from . import restore_coverage
from .delivery import DATA_NOTICE, Content, render
from .errors import UpmsError
from .ids import is_id, new_id
from .release import Reassemble
from .reads import (CAPTURE_GAP, CAPTURE_ROUTES, SCOPE_NOTE, _n, fit_page, read_snapshot,
                    readable_scopes, served_layer)

COMPILER_VERSION = "3"
RRF_K0 = 60                              # reciprocal rank fusion constant (D2 §6 item 2)


@dataclass(frozen=True)
class Configuration:
    """A retrieval configuration (D4 §9.7 item 6, §10.3 item 6): what one build serves."""
    number: int
    embedding: int                           # embedding version of the similarity route
    ordering: int                            # ordering version
    guidance: bool                           # the tool description's search guidance (SRCH-1)


# D4 §9.7 item 6: configuration 1 serves embedding version 1 with ordering version 1 and no
# guidance; configuration 2 serves embedding version 2 with the guidance and, still, ordering
# version 1 (F-I11A-01). Ordering version 2 serves only for evaluation, when the instance names
# it explicitly (`retrieval_ordering`), until the bench adopts it (D-155); every plan records it.
CONFIGURATIONS = {1: Configuration(1, 1, 1, False), 2: Configuration(2, 2, 1, True)}


def served(configuration: int, ordering: int = 1) -> Configuration:
    from dataclasses import replace as _replace
    return _replace(CONFIGURATIONS[configuration], ordering=ordering)


def served_embedding(cfg) -> int:
    return CONFIGURATIONS[cfg.retrieval_configuration].embedding
K = 50                                   # similarity route depth (D4 §10.2 item 3, initial default)
PAGE_DEFAULT, PAGE_MAX, PROPOSALS_MAX = 20, 30, 5
CANDIDATE_CAP = 200                      # D4 §16
WORK_BUDGET = 2.0                        # seconds of engine time, D4 §16 and §10.6
ALTERNATIVES_MAX, ALTERNATIVE_TOKENS, SEMANTIC_TOKENS = 8, 256, 256
EXCERPT_TOKENS = 40
WAITING_NAMES = 10
BM25_K1, BM25_B = 1.2, 0.75              # delegated D4 values (reading R11-1); the bench may tune them

INTENTS = ("historical_recall", "current_state", "explanation", "task_continuation", "prior_discussion")
CLASSES = ("orientation", "recall", "explanation", "decision_basis")
# D2 §7.3's proposed class defaults: engine seconds, internal tokens, returned content.
CLASS_CAPS = {"orientation": (0.2, 2_000, 1_500), "recall": (1.0, 6_000, 4_000),
              "explanation": (2.0, 20_000, 8_000), "decision_basis": (2.0, 50_000, 8_000)}
# The structure part's per-response limit, in reference tokens: what a search answer holds besides
# its memory text (identities, counts, coverage, continuations; owner decision D-186, I-213).
# Proposed initial defaults until the owner sets them: a one-item answer's structure measures
# about 1,950, so orientation holds one item; recall about eight.
STRUCTURE_LIMITS = {"orientation": 2_500, "recall": 6_000, "explanation": 12_000, "decision_basis": 12_000}
# Each scope beyond the first adds its watermark tokens, identity and coverage entries, so a fixed
# limit could not hold an answer over many scopes (SC-D186R-A; core candidate 6.30 §14.2).
STRUCTURE_PER_SCOPE = 600
def reissue_margin(structure):
    """What a re-issued page's structure may add to the measured one: its opaque tokens (snapshot,
    watermarks, continuation, plan) are issued again, and their reference-token counts vary
    (F-I11AR5-01; D4 0.55 §10.10). Proposed initial default: 5% plus 32 reference tokens."""
    return structure // 20 + 32


def structure_limit(cls, scopes, session=True):
    """The structure limit of a ``cls`` answer over ``scopes`` (D-186, I-213); none at direct entry."""
    if not session:
        return 1 << 30
    return STRUCTURE_LIMITS[cls] + STRUCTURE_PER_SCOPE * max(0, len(scopes) - 1)
ARGUMENTS = {"query_text", "semantic_text", "alternatives", "intent", "consequence_class", "filters", "routes",
             "refines_plan",
             "min_position", "continuation_token", "page_size", "request_id", "task_ref", "max_content", "detail",
             "plan_ref"}
# A re-issue names a recorded plan and may change only its class and page size (I-212).
REISSUE_ARGUMENTS = {"plan_ref", "consequence_class", "page_size", "min_position", "request_id", "task_ref",
                     "max_content", "detail", "escalate"}
FILTERS = {"time", "kinds", "channels", "source_classes", "languages", "archive_included"}
ROUTE_KINDS = ("key", "path", "url", "issue", "tag", "declared")
EXTRACTED_KINDS = ("path", "url", "issue")
RECORD_KINDS = ("event", "rendering", "coordination")      # the record kinds that carry spans
FIRST_PERSON = ("i", "me", "my")
SOURCE_CLASSES = ("A", "R", "X", "C", "M")      # the canonical schema's classes (core §5.1)
SUPPRESSING_INTENTS = ("current_state", "task_continuation")   # D4 §12.4
SECOND_PERSON = ("you",)
TEXT_LIMIT = 1 << 16

ABSENCE = "No item of the population satisfies the plan at these versions."
NO_ESTIMATE = "no time estimate yet for this kind of plan"


def _invalid(reason, **fields):
    return UpmsError("plan_invalid", reason=reason, **fields)


# ------------------------------------------------------------------ request (§10.1)

@dataclass(frozen=True)
class Request:
    query_text: str
    semantic_text: str | None = None
    alternatives: tuple[str, ...] = ()
    intent: str = "prior_discussion"
    consequence_class: str = "recall"
    filters: dict = field(default_factory=dict)
    formula: str | None = None
    structural: tuple[str, ...] = ()
    page_size: int = PAGE_DEFAULT

    def fields(self) -> dict:
        """The request's non-textual fields, as the plan records them in the clear."""
        return {"intent": self.intent, "consequence_class": self.consequence_class,
                "filters": self.filters, "page_size": self.page_size}

    def text(self) -> dict:
        """The asker's text, sealed in the plan (D4 §5.2)."""
        return {"query_text": self.query_text, "semantic_text": self.semantic_text,
                "alternatives": list(self.alternatives), "formula": self.formula,
                "structural": list(self.structural)}

    @classmethod
    def restore(cls, fields: dict, text: dict) -> Request:
        return cls(text["query_text"], text["semantic_text"], tuple(text["alternatives"]), fields["intent"],
                   fields["consequence_class"], fields["filters"], text["formula"], tuple(text["structural"]),
                   fields["page_size"])


def _string(value, reason):
    if not isinstance(value, str) or not value.strip() or len(value.encode("utf-8")) > TEXT_LIMIT or "\x00" in value:
        raise _invalid(reason)
    return value


def _string_list(value, reason, allowed=None):
    if not isinstance(value, list) or not all(isinstance(v, str) and v for v in value) or len(value) > 64:
        raise _invalid(reason)
    if allowed is not None and not set(value) <= set(allowed):
        raise _invalid(reason)
    return sorted(set(value))


def _filters(value) -> dict:
    if value is None:
        return {}
    if not isinstance(value, dict) or set(value) - FILTERS:
        raise _invalid("filters")
    out = {}
    if value.get("archive_included", False) is not False:
        # No record is archived in this slice (D4 §10.1).
        raise _invalid("archive_included")
    if "time" in value:
        span = value["time"]
        if not isinstance(span, dict) or set(span) - {"axis", "from", "to"}:
            raise _invalid("filter_time")
        axis = span.get("axis", "commit")
        if axis != "commit":
            raise _invalid("valid_time_unavailable")
        bounds = {}
        for end in ("from", "to"):
            if span.get(end) is not None:
                try:
                    from datetime import datetime
                    bounds[end] = datetime.fromisoformat(_string(span[end], "filter_time")).isoformat()
                except ValueError:
                    raise _invalid("filter_time") from None
                if datetime.fromisoformat(bounds[end]).tzinfo is None:
                    raise _invalid("filter_time")
        out["time"] = {"axis": "commit", **bounds}
    for name, allowed in (("kinds", RECORD_KINDS), ("channels", None), ("source_classes", SOURCE_CLASSES),
                          ("languages", None)):
        if name in value:
            out[name] = _string_list(value[name], "filter_" + name, allowed)
    return out


def check(args: dict, sizer, embedding_count=None) -> Request:
    """Validate a ``search`` request; refusals are ``plan_invalid`` with a reason (§10.1)."""
    if set(args) - ARGUMENTS:
        raise _invalid("argument")
    query = _string(args.get("query_text"), "query_text")
    intent = args.get("intent", "prior_discussion")
    if intent not in INTENTS:
        raise _invalid("intent")
    cls = args.get("consequence_class", "recall")
    if cls == "mutating_command":
        # Used only by deletion and other changes (§12.6; reading R11-10).
        raise _invalid("consequence_class")
    if cls not in CLASSES:
        raise _invalid("consequence_class")
    routes = args.get("routes")
    formula, structural = None, ()
    if routes is not None:
        if not isinstance(routes, dict) or set(routes) - {"lexical", "structural"}:
            raise _invalid("routes")
        if routes.get("lexical") is not None:
            formula = _string(routes["lexical"], "routes")
        if routes.get("structural") is not None:
            atoms = routes["structural"]
            if not isinstance(atoms, list) or len(atoms) > 16:
                raise _invalid("routes")
            structural = tuple(_structural_atom(_string(a, "structural_atom"), None) and a for a in atoms)
    alternatives = args.get("alternatives")
    if alternatives is not None:
        if formula is not None:
            raise _invalid("alternatives_with_formula")
        if not isinstance(alternatives, list):
            raise _invalid("alternatives")
        if len(alternatives) > ALTERNATIVES_MAX:
            raise _invalid("too_many_alternatives")
        for alternative in alternatives:
            _string(alternative, "alternatives")
            if sizer.count(alternative) > ALTERNATIVE_TOKENS:
                raise _invalid("alternative_too_long")
    semantic = args.get("semantic_text")
    if semantic is not None:
        _string(semantic, "semantic_text")
        if embedding_count is not None and embedding_count(semantic) > SEMANTIC_TOKENS:
            raise _invalid("semantic_text_too_long")
    page = args.get("page_size", PAGE_DEFAULT)
    if type(page) is not int or not 1 <= page <= PAGE_MAX:
        raise _invalid("page_size")
    if formula is not None:
        parse_formula(formula)                       # an invalid formula is refused before any plan
    return Request(query, semantic, tuple(alternatives or ()), intent, cls, _filters(args.get("filters")),
                   formula, structural, page)


# ------------------------------------------------------------------ explicit formulas

_WORD = re.compile(r'[^\s()"]+')


def _structural_atom(word, position):
    kind, sep, value = word.partition(":")
    if sep and kind in ROUTE_KINDS:
        if not value:
            raise _invalid("structural_atom", **({} if position is None else {"position": position}))
        return eq.Structural(kind, value)
    if position is None:
        raise _invalid("structural_atom")
    return None


def parse_formula(text: str):
    """``AND``, ``OR``, ``NOT``, parentheses, "phrases", structural atoms and terms; adjacency is
    ``AND``. An invalid formula is refused with its character position; nothing is repaired."""
    items, i = [], 0
    while i < len(text):
        c = text[i]
        if c.isspace():
            i += 1
        elif c in "()":
            items.append((c, c, i))
            i += 1
        elif c == '"':
            end = text.find('"', i + 1)
            if end < 0:
                raise _invalid("unbalanced_quote", position=i)
            if not text[i + 1:end].strip():
                raise _invalid("empty_phrase", position=i)
            items.append(("phrase", text[i + 1:end], i))
            i = end + 1
        else:
            word = _WORD.match(text, i).group(0)
            if word in ("AND", "OR", "NOT"):
                items.append((word, word, i))
            else:
                atom = _structural_atom(word, i)
                items.append(("atom", atom, i) if atom is not None else ("term", word, i))
            i += len(word)
    pos = 0

    def peek():
        return items[pos][0] if pos < len(items) else None

    def where():
        return items[pos][2] if pos < len(items) else len(text)

    def disjunction():
        nonlocal pos
        operands = [conjunction()]
        while peek() == "OR":
            pos += 1
            operands.append(conjunction())
        return operands[0] if len(operands) == 1 else lexical.Or(tuple(operands))

    def conjunction():
        nonlocal pos
        operands = [unary()]
        while peek() not in (None, "OR", ")"):
            if peek() == "AND":
                pos += 1
            operands.append(unary())
        return operands[0] if len(operands) == 1 else lexical.And(tuple(operands))

    def unary():
        nonlocal pos
        kind = peek()
        if kind == "NOT":
            pos += 1
            return lexical.Not(unary())
        if kind == "(":
            pos += 1
            inner = disjunction()
            if peek() != ")":
                raise _invalid("unbalanced_parenthesis", position=where())
            pos += 1
            return inner
        if kind in ("term", "phrase", "atom"):
            _, value, at = items[pos]
            pos += 1
            if kind == "atom":
                return value
            leaf = lexical.Phrase(value) if kind == "phrase" else lexical.Term(value)
            try:
                lexical.compile_plan(leaf, "und")
            except UpmsError as error:
                # Refused where it stands, never repaired (§10.2 item 4).
                raise _invalid(error.fields.get("reason") or "lexical_predicate", position=at) from None
            return leaf
        raise _invalid("missing_operand", position=where())

    if not items:
        raise _invalid("empty_formula", position=0)
    tree = disjunction()
    if pos != len(items):
        raise _invalid("unbalanced_parenthesis" if peek() == ")" else "missing_operand", position=where())
    return tree


# ------------------------------------------------------------------ compiler (§10.2)

@dataclass(frozen=True)
class Member:
    name: str                       # "query_text", "alternative:1", "formula", "structural:1"
    group: str                      # "lexical" or "structural" (reciprocal rank fusion groups, §10.3)
    predicate: object


@dataclass
class Compiled:
    members: list[Member]
    identifiers: list[str]          # exact record or key identifiers named in the request
    resolved: list[dict]
    unresolved: list[str]


def _units(text):
    return [unit for unit in text.split() if unit]


def _conjunction(units):
    terms = tuple(lexical.Term(unit) for unit in units)
    return terms[0] if len(terms) == 1 else lexical.And(terms)


def _mention(word):
    return word.strip(".,;:!?").casefold()


class MetadataBudget(Exception):
    """Search could not finish the auxiliary eligibility work within its engine window."""


def _metadata_check(conn, deadline):
    if deadline is not None:
        left = int(1000 * (deadline - accounting_clock()))
        if left < 1:
            raise MetadataBudget()
        conn.execute("SELECT set_config('statement_timeout', %s, true)", (str(left),))


@contextmanager
def _metadata_window(conn, deadline):
    if deadline is None:
        yield
        return
    # Roll back a statement timeout without losing the enclosing retrieval snapshot.
    with conn.transaction():
        prior = conn.execute("SHOW statement_timeout").fetchone()[0]
        _metadata_check(conn, deadline)
        try:
            yield
        except psycopg.errors.QueryCanceled:
            raise MetadataBudget() from None
        conn.execute("SELECT set_config('statement_timeout', %s, true)", (prior,))


def _referent_deadline(start, cap):
    return start + min(0.050, cap / 10)


def _declared_referents(conn, committer, caller, request, scopes, deadline=None, *, mentions=None):
    if request.formula is not None:
        return {}
    key = committer.content_key()
    if mentions is None:
        phrases = [capture.mention_words(text) for text in (request.query_text, *request.alternatives)]
        mentions = set()
        for words in phrases:
            for first in range(len(words)):
                for end in range(first + 1, len(words) + 1):
                    if deadline is not None and accounting_clock() >= deadline:
                        raise MetadataBudget()
                    if not words[end - 1]:
                        break
                    mentions.add(words[first:end])
    if not mentions:
        return {}
    digests = {}
    for words in mentions:
        if deadline is not None and accounting_clock() >= deadline:
            raise MetadataBudget()
        digests[capture.mention_digest(key, words)] = words
    found = {}
    with _metadata_window(conn, deadline):
        with conn.cursor(name="retrieval_referents") as cursor:
            cursor.execute(
                "SELECT d.revision_id, d.referent_ref, d.mention_key"
                " FROM canonical.declaration d JOIN canonical.record r USING (tenant_id, revision_id)"
                " WHERE d.tenant_id = %s AND d.declaration_kind = 'referent' AND r.home_scope = ANY(%s)"
                " AND d.mention_key = ANY(%s)",
                (committer.tenant_id, scopes, list(digests)))
            for revision, target, digest in cursor:
                _metadata_check(conn, deadline)
                alias = digests[bytes(digest)]
                refs = found.get(alias, set())
                if len(refs) > 1 or target in refs:
                    continue
                if all(authz.readable(conn, caller, ref) for ref in (revision, target)):
                    found.setdefault(alias, set()).add(target)
        _metadata_check(conn, deadline)
    return {alias: next(iter(refs)) for alias, refs in found.items() if len(refs) == 1}


def compile_request(request: Request, caller: authz.Caller, declared=None, *, legacy_aliases=False) -> Compiled:
    """Deterministic compilation (§10.2): mandatory filters stay with the population; mentions
    resolve only by rule; every other mention stays unresolved and is searched lexically."""
    members, identifiers, resolved, unresolved = [], [], [], []
    texts = [("query_text", request.query_text)] + [
        (f"alternative:{i + 1}", alt) for i, alt in enumerate(request.alternatives)]
    for name, text in texts:
        if request.formula is not None:
            break
        units = []
        words = _units(text)
        skip_until = 0
        names = tuple(map(_mention, words))
        aliases = sorted(declared or {}, key=lambda alias: (-len(alias), alias))
        for index, unit in enumerate(words):
            if index < skip_until:
                continue
            word = unit.strip(".,;:!?").lower()
            following = words[index + 1].strip(".,;:!?").lower() if index + 1 < len(words) else None
            if word == "this" and following == "session" and caller.session_id is not None:
                skip_until = index + 2
                resolved.append({"mention": f"{unit} {words[index + 1]}", "resolved_to": "calling_session",
                                 "basis": "this session", "member": name})
                continue
            if not set(analyzer.lexical_offsets(unit)) and not is_id(unit.strip(".,;:!?")):
                # A unit with no lexical character (punctuation alone) is no term to search.
                continue
            if is_id(unit.strip(".,;:!?")):
                identifiers.append(unit.strip(".,;:!?"))
                resolved.append({"mention": unit.strip(".,;:!?"), "resolved_to": "identifier",
                                 "basis": "exact identifier", "member": name})
            elif word in FIRST_PERSON:
                resolved.append({"mention": unit, "resolved_to": "owner", "basis": "first person", "member": name})
            elif word in SECOND_PERSON and caller.session_id is not None:
                resolved.append({"mention": unit, "resolved_to": "calling_session", "basis": "second person",
                                 "member": name})
            else:
                units.append(unit)
            if not legacy_aliases or (units and units[-1] == unit and word not in (*FIRST_PERSON, *SECOND_PERSON)):
                alias = next((a for a in aliases if names[index:index + len(a)] == a), None)
                if alias is not None:
                    stop = index + len(alias)
                    ref = declared[alias]
                    identifiers.append(ref)
                    resolved.append({"mention": " ".join(words[index:stop]), "resolved_to": ref,
                                     "basis": "declaration", "member": name})
                    if legacy_aliases:
                        skip_until = stop
                        units.pop()
        if units:
            members.append(Member(name, "lexical", _conjunction(units)))
            unresolved.append(" ".join(units))
        # Identifiers E2 can match in the text become structural routes.
        seen = set()
        for found in eq.extract(text.encode("utf-8"), ("request", 0)):
            if found.kind in EXTRACTED_KINDS and (found.kind, found.value) not in seen:
                seen.add((found.kind, found.value))
                members.append(Member(f"structural:{len(members) + 1}", "structural",
                                      eq.Structural(found.kind, found.value)))
    if request.formula is not None:
        tree = parse_formula(request.formula)
        group = "structural" if _has_structural(tree) else "lexical"
        members.append(Member("formula", group, tree))
    for atom in request.structural:
        members.append(Member(f"structural:{len(members) + 1}", "structural", _structural_atom(atom, None)))
    # Every exact predicate is compiled once here, so an invalid one is refused before any
    # plan is recorded or executed (§10.2 item 4).
    from . import e2
    for member in members:
        if _has_structural(member.predicate):
            e2.compile_plan(member.predicate, "und", None)
        else:
            lexical.compile_plan(member.predicate, "und")
    return Compiled(members, list(dict.fromkeys(identifiers)), resolved, unresolved)


def _has_structural(node):
    if isinstance(node, eq.Structural):
        return True
    if isinstance(node, lexical.Not):
        return _has_structural(node.operand)
    if isinstance(node, (lexical.And, lexical.Or)):
        return any(_has_structural(p) for p in node.operands)
    return False


def _lexical_tokens(plan) -> list:
    """The plan's query units for ranking (``index.positive_atoms``)."""
    if isinstance(plan, lexical.Plan):
        return index.positive_atoms(plan.root)
    from . import e2
    if isinstance(plan, e2.ExactPlan):
        def walk(node):
            if isinstance(node, e2.Literal):
                return [] if node.negated or not isinstance(node.atom, lexical.Plan) else _lexical_tokens(node.atom)
            return [group for child in node.children for group in walk(child)]
        return walk(plan.root)
    return []


# ------------------------------------------------------------------ execution (§10.3)

@dataclass
class Hit:
    revision: str
    scope: str
    spans: dict = field(default_factory=dict)          # span ref -> [facts]
    members: dict = field(default_factory=dict)        # member name -> best BM25 score over its spans
    similarity: list = field(default_factory=list)     # overlapping chunk hits (route matches only)
    similarity_scores: list = field(default_factory=list)   # their scores, for ordering only (never shown)
    identifier: bool = False


@dataclass
class Proposal:
    locator: similarity.Locator
    score: float
    scope: str

    @property
    def ref(self):
        return f"{self.locator.revision}:{self.locator.chunk}"


@dataclass
class Outcome:
    position: int
    scopes: list[str]
    population: int = 0
    hits: dict = field(default_factory=dict)             # revision -> Hit
    proposals: list = field(default_factory=list)
    skipped: list = field(default_factory=list)          # [{route, scope, part, spans, reason}]
    skipped_exact_spans: int = 0                         # distinct span refs in skipped exact parts
    unavailable_parts: int = 0
    events: list = field(default_factory=list)           # candidate_cap, work_budget, internal_tokens
    complete: bool = True                                 # every exact route evaluated everything
    similarity: dict = field(default_factory=lambda: {"status": "not_run", "reason": None, "k": K})
    waiting: dict = field(default_factory=dict)
    degraded: int = 0
    rendering_only: int = 0
    spans: dict = field(default_factory=dict)            # span ref -> lexical.Span, for the population
    internal_tokens: int = 0
    elapsed: float = 0.0
    segment_timing: dict = field(default_factory=lambda: {"segments_decrypted_on_demand": 0,
                                                          "segment_decryption_ms": 0.0})
    versions: dict = field(default_factory=dict)
    discovered: list = field(default_factory=list)       # revisions in discovery order
    cursor: tuple | None = None
    next_cursor: tuple | None = None
    answered: int = 0
    capped: bool = False
    resume: tuple | None = None
    carried_unknown: bool = False
    first_block: int | None = None   # this window's first block, when a continuation shrank it
    owed_in: bool = False            # a shrunk first-cursor window owed the proposals (R10-4)
    unserved_in: bool = False        # no earlier window of this search served proposals (R12-1)
    partial_in: bool = False         # the proposal window evaluated only part of similarity (F-I11AR3-01)
    replay: str | None = None        # why this window has no query vector, replayed on its pages (R13-2)
    never_served: bool = False       # this proposal window served none: similarity was not evaluated
    partial_first: bool = False      # this proposal window evaluated only part of the A population
    proposals_owed: bool = False     # the cap cut this window's proposals and it served none
    shrink: int | None = None        # the next window's smaller first block (F-I11AR2-05)
    terminal: bool = False           # a first group no budget decided: no continuation (D-187)
    withheld: int = 0
    unexplored: dict | None = None      # a narrowing's unexplored parts (R14 item 4), counted at release
    generation_stopped: bool = False
    keys: dict = field(default_factory=dict)
    records_complete: bool = True
    coordination: dict = field(default_factory=dict)     # revision -> Coordinated
    population_records: int = 0
    unavailable_records: int = 0
    watermarks: dict = field(default_factory=dict)
    reached: int | None = None
    und_share: float | None = None
    confidence_range: list | None = None
    capture_gaps: list[str] = field(default_factory=lambda: [CAPTURE_GAP])


def _complete(ex) -> bool:
    from . import e2
    if isinstance(ex, e2.ExactExecution):
        return (not ex.unevaluated_spans
                and all(r.unavailable is None and all(p.status in ("evaluated", "pruned") for p in r.parts.values())
                        for r in ex.e2.values())
                and all(_complete(e) for e in ex.e1))
    return (ex.unavailable is None and not ex.pruning_disabled and not ex.unevaluated_spans
            and ex.delta.status == "evaluated"
            and all(p.status in ("evaluated", "pruned") for p in ex.segments.values())
            and (ex.rendering is None or _complete(ex.rendering)))


def _skipped(ex, route, scope, spans):
    """Unevaluated parts with eligible span refs and reasons, for grouping across blocks."""
    from . import e2
    out = []

    def add(kind, name, part):
        row = {"route": route, "scope": scope, "part": kind, "reason": part.reason, "_refs": part.pending}
        if name != "delta":
            row["_ids"] = (name,)
        out.append(row)

    if isinstance(ex, e2.ExactExecution):
        for lookup in ex.e2.values():
            if lookup.unavailable is not None:
                out.append({"route": route, "scope": scope, "part": "E2",
                            "_refs": {s.ref for s in spans}, "reason": lookup.unavailable})
            for name, part in lookup.parts.items():
                if part.status not in ("evaluated", "pruned"):
                    add("E2 delta" if name == "delta" else "E2 segment", name, part)
        for e in ex.e1:
            out.extend(_skipped(e, route, scope, spans))
        return out
    if ex.unavailable is not None:
        whole = ex.rendering is None or ex.rendering.unavailable is not None
        out.append({"route": route, "scope": scope, "part": "E1", "reason": ex.unavailable,
                    "_refs": {s.ref for s in spans if whole or s.representation == analyzer.ORIGINAL}})
        if whole:
            return out
    else:
        for name, part in ex.segments.items():
            if part.status not in ("evaluated", "pruned"):
                add("E1 segment", name, part)
        if ex.delta.status != "evaluated":
            add("E1 delta", "delta", ex.delta)
    reasons = {}
    for ref, reason in ex.unevaluated_spans.items():
        reasons.setdefault(reason, set()).add(ref)
    for reason, pending in sorted(reasons.items()):
        out.append({"route": route, "scope": scope, "part": "spans", "_refs": pending, "reason": reason})
    if ex.pruning_disabled:
        out.append({"route": route, "scope": scope, "part": "E1 pruning", "_ids": (), "reason": "pruning_disabled"})
    if ex.rendering is not None:
        rendered = (s for s in spans if s.representation == analyzer.RENDERING)
        out.extend(_skipped(ex.rendering, route + " (rendering)", scope, rendered))
    return out


AVAILABILITY_REASONS = ("canonical_or_key_unavailable", "index_key", "segment_integrity", "postings_integrity",
                        "segment_key_or_integrity", "payload_unavailable", "body_missing", "rendering_input",
                        "missing", "key", "embedding_segment")


def _group_skipped(out):
    grouped, result, unavailable, unevaluated = {}, [], set(), set()
    for row in out.skipped:
        ids, refs = row.pop("_ids", None), row.pop("_refs", None)
        if row["reason"] in AVAILABILITY_REASONS:
            # With no physical identifier, the unavailable part is the scope's
            # named tier, delta or other logical component.
            unavailable.update((row["scope"], row["part"], identity) for identity in ids or (None,))
        if ids is None and refs is None:
            result.append(row)
            continue
        key = tuple(row[field] for field in ("route", "scope", "part", "reason"))
        if key not in grouped:
            grouped[key] = row, set(), set()
            result.append(row)
        entry, parts, spans = grouped[key]
        if ids:
            parts.update(ids)
            entry["parts"] = len(parts)
        if refs is not None:
            spans.update(refs)
            unevaluated.update(refs)
        entry["spans"] = len(spans) if refs is not None else None
    out.skipped = result
    out.skipped_exact_spans = len(unevaluated)
    out.unavailable_parts = len(unavailable)


def _matches(ex):
    """``(span ref, [facts])`` for every match of one execution."""
    from . import e2
    if isinstance(ex, e2.ExactExecution):
        return list(ex.matches.items())
    return [(ref, ex.route_matches.get(ref) or []) for ref in ex.matches]


def _record_rows(conn, tenant, revisions):
    rows = conn.execute(
        "SELECT r.revision_id, r.kind, r.home_scope, r.commit_position, r.source_classes, r.archive_state, r.owner,"
        " e.channel, e.witness_principal, c.coord_kind, c.status"
        " FROM canonical.record r LEFT JOIN canonical.event e USING (tenant_id, revision_id)"
        " LEFT JOIN canonical.coordination c USING (tenant_id, revision_id)"
        " WHERE r.tenant_id = %s AND r.revision_id = ANY(%s)", (tenant, list(revisions))).fetchall()
    return {row[0]: {"kind": row[1], "scope": row[2], "position": row[3], "classes": list(row[4]),
                     "archive_state": row[5], "owner": row[6], "channel": row[7], "witness": row[8],
                     "coord_kind": row[9], "status": row[10]} for row in rows}


def _population(conn, tenant, snapshot, filters):
    """The scope's eligible spans narrowed by the request's filters (§10.2 item 1)."""
    spans = snapshot.spans
    if not filters or not spans:
        return spans
    meta = _record_rows(conn, tenant, {s.revision for s in spans} | {s.original_revision for s in spans
                                                                     if s.original_revision})
    time_filter = filters.get("time")

    def keep(span):
        row = meta.get(span.revision)
        if row is None:
            return False
        if "kinds" in filters and row["kind"] not in filters["kinds"]:
            return False
        if "channels" in filters:
            channel = row["channel"] or (meta.get(span.original_revision) or {}).get("channel")
            if channel not in filters["channels"]:
                return False
        if "source_classes" in filters and not set(span.source_classes or ()) & set(filters["source_classes"]):
            return False
        if "languages" in filters and span.language.lower() not in {l.lower() for l in filters["languages"]}:
            return False
        if time_filter is not None:
            from datetime import datetime
            at = span.committed_at
            if at is None:
                return False
            if "from" in time_filter and at < datetime.fromisoformat(time_filter["from"]):
                return False
            if "to" in time_filter and at > datetime.fromisoformat(time_filter["to"]):
                return False
        return True

    return tuple(s for s in spans if keep(s))


def _waiting_stats(spans, evaluated_at):
    earliest = min((span.committed_at for span in spans), default=None)
    age = math.floor((evaluated_at - earliest).total_seconds()) if earliest is not None else None
    newest = nsmallest(WAITING_NAMES, ((-s.position, *s.ref) for s in spans))
    return len(spans), age, [(-position, revision, number) for position, revision, number in newest]


def _missing_chunks(conn, jobs, records, catalog, version, deadline):
    """Resolve ambiguous coverage against the locators in the usable parts."""
    from . import chunks

    model = getattr(jobs.committer, "label_model", None)
    if model is None:
        raise MetadataBudget()
    present = set()
    positions = sorted(spans[0].position for spans in records.values())
    for part in catalog:
        if part.version != version.identity:
            continue
        if part.span_ranges is None:
            start = bisect.bisect_left(positions, part.first)
            if start == len(positions) or positions[start] > part.last:
                continue
        elif not (any(ref in records for ref in part.span_ranges)
                  or part.continuation and part.continuation[0] in records):
            continue
        _metadata_check(conn, deadline)
        body = similarity.segment_body(conn, jobs.tenant, part)
        if body is None:
            raise MetadataBudget()
        lease = jobs.segment_key(conn, part)
        for i, (locator, _) in enumerate(similarity.vectors(jobs.tenant, part, body, lease, jobs.clock)):
            if i % 256 == 0 and deadline is not None and accounting_clock() >= deadline:
                raise MetadataBudget()
            revision = locator.rendering or locator.revision
            if revision in records and similarity.current_rendering(part, locator):
                present.add((revision, locator.chunk, locator.window))
    pending = set()
    for revision, spans in records.items():
        _metadata_check(conn, deadline)
        first = spans[0]
        if first.original_revision is not None:
            source = jobs.source_span(conn, first)
            origin = lexical.spans(conn, jobs.tenant, catalog[0].scope, 1, 2**63 - 1, revision=source.revision)
            raw = jobs.read(conn, source)
            ranges = [(s.number, s.start, s.end) for s in origin]
            edits = [(source.start + item["insert_at"], item["text"], source.end)
                     for item in jobs.read_edits(conn, first)]
            for locator, _, _ in similarity.vector_inputs(
                    model.get(), raw, source.revision, ranges, None, version, rendering=revision,
                    rendering_span=source.number, edits=edits):
                if deadline is not None and accounting_clock() >= deadline:
                    raise MetadataBudget()
                if (revision, locator.chunk, locator.window) not in present:
                    pending.add(first.ref)
                    break
            continue
        raw = jobs.read(conn, first)
        ranges = [(s.number, s.start, s.end) for s in spans]
        for chunk in chunks.split(model.get(), raw, ranges, version):
            if deadline is not None and accounting_clock() >= deadline:
                raise MetadataBudget()
            if (revision, chunk.number, 0) not in present:
                pending.update((revision, number) for number, _, _ in chunk.spans)
    if deadline is not None and accounting_clock() >= deadline:
        raise MetadataBudget()
    return pending


def _waiting_scope(conn, tenant, scope, population, version, evaluated_at, deadline, *, jobs,
                   unfiltered, indexing, embedding_delta, catalog, recheck=()):
    """Use the search's coverage deltas. Only ambiguous records need chunk locators."""
    counts = {"indexing": _waiting_stats(indexing, evaluated_at)}
    ineligible = embedding.policy(conn, tenant, scope) is None
    unprocessed = dict(conn.execute(
        "SELECT revision_id, reason FROM serving.a_unprocessed"
        " WHERE tenant_id = %s AND scope_id = %s AND embedding_version = %s",
        (tenant, scope, version.identity)))
    skipped = {revision for revision, reason in unprocessed.items() if reason == "embedding_input_too_long"}
    excluded = unprocessed.keys() - skipped
    if catalog:
        recheck = skipped.union(recheck)
    pending = {s.ref for s in embedding_delta}
    try:
        if recheck or version.renderings and (pending or population is not unfiltered):
            records = {}
            for span in population:
                if (span.original_revision is None or span.revision in recheck) and span.revision not in excluded:
                    records.setdefault(span.revision, []).append(span)
            if population is not unfiltered:
                selected = {s.ref for s in population}
                siblings = [s for s in unfiltered if s.ref not in selected and s.revision in records]
                if siblings:
                    _, delta = index.coverage(siblings, catalog, version.identity)
                    pending.update(s.ref for s in delta)
                    for span in siblings:
                        records[span.revision].append(span)
            mixed = {revision: sorted(spans, key=lambda s: s.number) for revision, spans in records.items()
                     if revision in recheck or 0 < sum(s.ref in pending for s in spans) < len(spans)}
            if mixed:
                with _metadata_window(conn, deadline):
                    exact = _missing_chunks(conn, jobs, mixed, catalog, version, deadline)
                pending = {ref for ref in pending if ref[0] not in mixed} | exact
        counts["embedding"] = _waiting_stats(
            [s for s in population if (version.renderings or s.original_revision is None)
             and (s.ref in pending or s.revision in excluded)] if pending or excluded else (), evaluated_at)
    except (MetadataBudget, UpmsError):
        counts["embedding"] = (None, None, [])
    return ineligible, counts


def _waiting(conn, jobs, tenant, scopes, snapshots, layouts, unfiltered, version, evaluated_at, deadline):
    by_scope, totals = [], {"indexing": [], "embedding": []}
    for scope in scopes:
        entry = {"scope": scope}
        snapshot = snapshots.get(scope)
        counts = None
        try:
            if snapshot is not None and snapshot.stopped is None:
                catalog, indexing, embedding_delta, recheck = layouts[scope]
                ineligible, counts = _waiting_scope(
                    conn, tenant, scope, snapshot.spans, version, evaluated_at, deadline, jobs=jobs,
                    unfiltered=unfiltered[scope], indexing=indexing, embedding_delta=embedding_delta, catalog=catalog,
                    recheck=recheck)
                if ineligible:
                    entry["reason"] = "processor_ineligible"
        except MetadataBudget:
            pass
        for kind in totals:
            count, age, names = (None, None, []) if counts is None else counts.get(kind, (0, None, []))
            entry[kind] = {"spans": count, "oldest_seconds": age, "status": "unknown" if count is None else "exact"}
            if count is not None:
                totals[kind].append((count, age, names))
        by_scope.append(entry)
    result = {"scopes": by_scope}
    for kind, known in totals.items():
        all_unknown = not known and bool(scopes)
        names = sorted(((-position, revision, number) for _, _, newest in known
                        for position, revision, number in newest))[:WAITING_NAMES]
        result[kind] = {
            "total": None if all_unknown else sum(count for count, _, _ in known),
            "status": "unknown" if all_unknown else "lower_bound" if len(known) < len(scopes) else "exact",
            "oldest_seconds": max((age for _, age, _ in known if age is not None), default=None),
            "named": len(names), "spans": [[revision, number] for _, revision, number in names],
        }
    return result


def _largest(values):
    return max(values, default=0.0)


def _bm25(units, tf, length, stats):
    """BM25 over query units. A unit (one query atom) counts once, by its best path: a word path
    sums the best-scoring form at each position, so a phrase counts each of its words but a word's
    folded form and stem never count twice; an n-gram path (bigram, trigram) counts its best
    n-gram, so no word counts once per n-gram (readings R11-1, R4-5, R5-4)."""
    if not stats.documents or not units:
        return 0.0
    average = stats.length_total / stats.documents or 1.0

    def term(token):
        n = tf.get(token, 0)
        if not n:
            return 0.0
        df = stats.df.get(token, 0)
        idf = math.log(1 + (stats.documents - df + 0.5) / (df + 0.5))
        return idf * n * (BM25_K1 + 1) / (n + BM25_K1 * (1 - BM25_B + BM25_B * length / average))

    def best(forms):
        return max((term(token) for token in forms), default=0.0)

    score = 0.0
    for paths in units:
        score += max(((sum if stream == "word" else _largest)(best(forms) for forms in positions)
                      for stream, positions in paths), default=0.0)
    return score


def _query_vector(committer, processing, text, cap_tokens, version=None, remaining=None):
    """The similarity route's query vector, or a reason it was not computed (request-local).

    It is computed inside the window's execution, after the exact routes, and is given only what
    they left of the engine cap (``remaining()`` seconds): the inference never runs beside the cap,
    and it never starves the exact routes. An inference the cap cuts is a work-budget stop
    (D2 §7.4, D4 §10.3 item 7; F-I11AR2-04, R10-1). ``remaining`` None leaves only the foreground
    limit: a page of a window whose vector was served recomputes it so (I-204). The
    internal-token count is reported only for an inference that ran (R11-4, R12-4)."""
    binding = getattr(committer, "label_model", None)
    if binding is None or processing is None:
        return None, "model_unbound", 0
    try:
        count = binding.get().count(text)
    except UpmsError as error:
        return None, error.fields.get("reason") or error.code, 0
    if count > cap_tokens:
        return None, "internal_tokens", 0     # refused before it ran: no tokens were used (F-I11AR5-02)
    try:
        if getattr(committer, "disk", None) is not None:
            committer.disk.require()
        left = None if remaining is None else remaining()
        if left is not None and left <= 0:
            return None, "work_budget", 0
        return embedding.request_vector(binding, processing, text, version, remaining=left), None, count
    except UpmsError as error:
        reason = error.fields.get("reason") or error.code
        # A wait the cap shortened ends at the deadline, give or take the clock's resolution. At
        # orientation and recall the wait is always the cap's remainder, so a hung model there is
        # reported as the cap's stop (a reading under SC-R10-B; R13-3).
        if reason == "embedding_timeout" and remaining is not None and remaining() <= CUT_SLACK:
            return None, "work_budget", count
        # Tokens are counted only for an inference that started (R13-3).
        return None, reason, count if reason in STARTED_REASONS else 0


CUT_SLACK = 0.005      # seconds: a timeout this close to the cap's deadline is the cap's stop (R11-4)
STARTED_REASONS = ("embedding_timeout", "embedding_inference", "embedding_input_too_long")
# What a window's missing query vector is replayed as on its pages (R11-3, R13-2): a closed set.
REPLAY_REASONS = ("work_budget", "model_unbound", "internal_tokens", "capture_priority", "worker_saturated",
                  "embedding_timeout", "embedding_inference", "embedding_model", "embedding_input_too_long",
                  "embedding_digest", "disk_reserve", "measurement_unavailable", "query_vector_unavailable")


@dataclass
class Coordinated:
    """A coordination record as search sees it: no event or span, its own identity (F-I11A-06)."""
    revision: str
    scope: str
    kind: str
    status: str
    key_id: str
    text: str
    position: int
    committed_at: object
    classes: list


def _coordination_population(conn, committer, caller, scopes, filters, bound, out, stop, note=lambda reason: None):
    """The caller's readable coordination records, narrowed by the filters. Their key labels,
    identifier and value are searched canonically (no index), so they are always fully checked
    unless a payload cannot be opened or the search stops."""
    tenant = committer.tenant_id
    kinds = filters.get("kinds")
    if (kinds is not None and "coordination" not in kinds) or "channels" in filters or "languages" in filters:
        return []
    rows = conn.execute(
        "SELECT c.revision_id, c.scope, c.coord_kind, c.status, c.key_ref, c.sealed, c.commit_position,"
        " c.committed_at, r.source_classes FROM canonical.coordination c JOIN canonical.record r USING (tenant_id, revision_id)"
        " WHERE c.tenant_id = %s AND c.scope = ANY(%s) AND r.archive_state = 'active'"
        " AND (%s::bigint IS NULL OR c.commit_position <= %s) ORDER BY c.commit_position, c.revision_id",
        (tenant, list(scopes), bound, bound)).fetchall()
    found, keyless = [], 0
    time_filter = filters.get("time")

    def stopped(halt):
        # Named the same whatever hidden rows exist: no scope, no count, and the check runs once
        # before the rows and then only at rows the reader may read (R6-1, R7-1; F-46 item 2).
        out.skipped.append({"route": "coordination", "scope": None, "part": "coordination records",
                            "spans": None, "records": None, "reason": halt})
        out.complete = False
        out.records_complete = False
        note(halt)

    halt = stop()
    if halt is not None:
        stopped(halt)
        return found
    for number, (revision, scope, kind, status, key_id, sealed, position, at, classes) in enumerate(rows):
        if number and number % 256 == 0:
            # Counted over every row, hidden ones too, so hidden rows never run past the cap; where
            # the deadline falls is a resource outcome, and the part still names nothing (R8-1, T167).
            halt = stop()
            if halt is not None:
                stopped(halt)
                break
        if not authz.readable(conn, caller, revision) or rendering.inactive(conn, tenant, [revision]):
            continue
        halt = stop()
        if halt is not None:
            stopped(halt)
            break
        if "source_classes" in filters and not set(classes) & set(filters["source_classes"]):
            continue
        if time_filter is not None:
            from datetime import datetime
            if "from" in time_filter and at < datetime.fromisoformat(time_filter["from"]):
                continue
            if "to" in time_filter and at > datetime.fromisoformat(time_filter["to"]):
                continue
        try:
            key = coordination.load_key(conn, committer, caller, key_id)
            if key is None:
                keyless += 1
                continue
            value = coordination._open(conn, committer, revision, "coordination", sealed)["value"]
        except (UpmsError, KeyError, TypeError):
            out.skipped.append({"route": "coordination", "scope": scope, "part": "coordination record",
                                "spans": None, "reason": "payload_unavailable"})
            out.complete = False
            out.unavailable_records += 1
            continue
        text = "\n".join([*key.labels.values(), key.identifier, value])
        found.append(Coordinated(revision, scope, kind, status, key_id, text, position, at, list(classes)))
    else:
        # The scan's last check, at its end, whatever rows came last: a deadline the readable work
        # passed is reported the same whether or not hidden rows followed it to a 256th-row check,
        # so the completion state never depends on them (F-I11AR2-01).
        halt = stop()
        if halt is not None:
            stopped(halt)
    if keyless:
        # Readable records whose key the reader cannot read are not searched: one part with their
        # count, without scope or any hidden detail, and the search is never complete (F-I11AR2-02,
        # R10-5). Each one is a readable record, so the count shows nothing hidden.
        out.skipped.append({"route": "coordination", "scope": None, "part": "coordination records",
                            "spans": None, "records": keyless, "reason": "key_unavailable"})
        out.complete = False
        out.records_complete = False
    return found


def _coordination_match(record, plan):
    """Whether one lexical plan matches a coordination record's text under any analyzer."""
    for rule, tokens in zip(("en", "zh", "fallback"), analyzer.query_analyses(record.text, "und"), strict=True):
        if index._span_exact(plan.root, index._canonical_entries(tokens, 0), rule) is not None:
            return True
    return False


BLOCK_ITEMS = 20_000    # candidate generation runs in key-ordered blocks of about this size (I-207)


def _span_key(span, spans):
    """A span's candidate key: ``(position, group, revision)``. A rendering is grouped with its
    source when the source is in the population, so they are generated together (R3-3)."""
    if span.original_revision is not None:
        source = spans.get((span.original_revision, span.original_span))
        if source is not None:
            return (source.position, source.revision, span.revision)
    return (span.position, span.revision, span.revision)


FIRST_BLOCK_ITEMS = 256  # a window's first block; each next block doubles, up to BLOCK_ITEMS (I-207)


def _blocks(items, first=None):
    """Cut the ordered stream into blocks, never inside one group. A window's first block holds
    about ``FIRST_BLOCK_ITEMS`` items and each next block twice as many, up to ``BLOCK_ITEMS``, so
    a budget stop usually finds a complete earlier block to keep (R5-1); a continuation may start
    with a smaller first block, ``first`` items (F-I11AR2-05). Each block repeats every
    member's fixed work over the segments it touches (a connection, the key check, a segment
    decode), so a window over N items has about log2(N / FIRST_BLOCK_ITEMS) + 1 blocks of that
    work up to about 32,500 items, and one more per ``BLOCK_ITEMS`` beyond (R3-4, R6-3, R7-3)."""
    block, allowed = [], max(1, min(FIRST_BLOCK_ITEMS if first is None else first, BLOCK_ITEMS))
    for item in items:
        if block and item[1] != block[-1][1] and len(block) >= allowed:
            yield block
            block, allowed = [], min(allowed * 2, max(BLOCK_ITEMS, 1))
        block.append(item)
    if block:
        yield block


def execute(conn, committer, jobs, caller, request: Request, compiled: Compiled, query, *,
            conf: Configuration = CONFIGURATIONS[1], clock=None, budget: float | None = None,
            bound: int | None = None, cursor=None, answered: int = 0, unknown: bool = False,
            first_block: int | None = None, proposals_owed: bool = False, unserved: bool = False,
            partial: bool = False, replay: str | None = None, within=None,
            metadata_deadline=None, excluded=frozenset(), waiting_coverage=False) -> Outcome:
    """Run the plan over every readable scope, eligibility first (§10.3). With ``within``, only
    over the readable scopes in it: those the held release right covers (F-11B-R3-06).

    Candidates are ordered by their key, ``(commit position, revision)``, across every scope.
    Generation runs over the population after ``cursor`` in blocks of that order and stops
    after the first block that brings the candidates to the cap (D4 §16); the window keeps the
    first ``CANDIDATE_CAP`` by key and its continuation resumes after the last one kept, so no
    earlier window is ever evaluated again and no layout or scan order can move a candidate
    between windows (F-I11A-02). ``bound`` pins the population to the plan's original snapshot
    position (F-I11A-08); ``answered`` is how many candidates earlier windows released.
    ``first_block`` is a continuation's smaller first block: a window that a budget stop left with
    its first group undecided resumes at the same place with half its first block's groups, so
    each such continuation strictly progresses (F-I11AR2-05). ``query`` is the query vector, or a
    function of the remaining-time function that computes it. ``proposals_owed`` makes a shrunk
    window at the first cursor the proposal window when the budget kept the first from serving
    any; past the first cursor no window serves proposals, and ``unserved`` makes it say that none
    was served (R10-4, R12-1); ``partial`` makes it say that the proposal window evaluated only part
    of the similarity population (F-I11AR3-01). ``replay`` is a page of a window that had no query vector: the
    same reason, without a new inference, so paging reproduces it (R11-3, R13-2). A page of a
    window whose vector was served recomputes it under the cap, as the window did, and reproduces
    the window only when the exact routes and the inference fit the cap again (R13-1)."""
    tenant = committer.tenant_id
    clock = clock or time.monotonic
    engine_cap = min(CLASS_CAPS[request.consequence_class][0], WORK_BUDGET) if budget is None else budget
    started = clock()
    if metadata_deadline is not None:
        engine_cap = max(0.0, min(engine_cap, metadata_deadline - accounting_clock()))
    deadline = started + engine_cap
    # Intents that leave suppressed records out run on the proactive route (D4 §12.4, F-I11A-05).
    if request.intent in SUPPRESSING_INTENTS:
        from dataclasses import replace as _replace
        caller = _replace(caller, route="proactive")
    scopes = readable_scopes(conn, tenant, caller)
    if within is not None:
        # A scope readable only since the right was held is not counted: no barrier of it fences
        # the right, so nothing of it may be sent (§13.2; F-11B-R3-06).
        scopes = [s for s in scopes if s in within]
    current, evaluated_at = conn.execute("SELECT last_position, statement_timestamp()"
                                        " FROM upms_meta.tenant WHERE tenant_id = %s", (tenant,)).fetchone()
    out = Outcome(current if bound is None else bound, scopes, versions=_versions(conf))
    out.cursor, out.answered, out.carried_unknown = (tuple(cursor) if cursor is not None else None), answered, unknown
    out.first_block, out.owed_in, out.unserved_in, out.partial_in = first_block, proposals_owed, unserved, partial
    after = out.cursor
    # A window after the first: proposals and the query vector belong to the first window only.
    # A shrunk window still at the first cursor, after a first window whose proposals the budget
    # cut, serves them: nothing has been released before it (R10-4). Past the first cursor no
    # window does, since an exact item released earlier could then be proposed (R11-1, R12-1).
    later = (after is not None or first_block is not None) and not (proposals_owed and after is None)

    def budget_only(_refs=()):
        return "work_budget" if clock() >= deadline else None

    def note(reason):
        if reason in ("work_budget", "candidate_cap") and reason not in out.events:
            out.events.append(reason)

    snapshots, unfiltered = {}, {}
    for scope in scopes:
        if budget_only() is not None:
            # The population itself was not fixed for this scope: nothing of it is evaluated.
            out.complete = False
            out.skipped.append({"route": "population", "scope": scope, "part": "scope", "spans": None,
                                "reason": "work_budget"})
            note("work_budget")
            continue
        snapshot = index.Snapshot(conn, tenant, scope, caller=caller, stop=budget_only)
        if snapshot.stopped is not None:
            # Fixing eligibility itself ran out of budget (N-4): what it did not check is unevaluated.
            out.complete = False
            out.skipped.append({"route": "population", "scope": scope, "part": "eligibility", "spans": None,
                                "reason": snapshot.stopped})
            note(snapshot.stopped)
        if waiting_coverage:
            unfiltered[scope] = snapshot.spans
        population = _population(conn, tenant, snapshot, request.filters)
        if bound is not None:
            population = tuple(s for s in population if s.position <= bound)
        snapshot.spans = tuple(s for s in population if s.revision not in excluded and s.citation[0] not in excluded) if excluded else population
        snapshots[scope] = snapshot
        out.population += len(snapshot.spans)
        out.spans.update((s.ref, s) for s in snapshot.spans)
        out.degraded += sum(analyzer.rule(s.language, s.script) == "fallback" for s in snapshot.spans)
        out.watermarks[scope] = {}
    full = {scope: snapshot.spans for scope, snapshot in snapshots.items()}
    if out.population:
        out.und_share = sum(s.language.lower() == "und" for s in out.spans.values()) / out.population
    confidence = [float(s.confidence) for s in out.spans.values() if s.confidence is not None]
    if confidence:
        out.confidence_range = [min(confidence), max(confidence)]

    # Coordination records: their own population, searched canonically (F-I11A-06).
    records = _coordination_population(conn, committer, caller, scopes, request.filters, bound, out, budget_only,
                                       note)
    out.coordination = {r.revision: r for r in records}
    out.population_records = len(records)
    if records and any(_has_structural(m.predicate) for m in compiled.members):
        # Structural atoms do not reach coordination records (I-208): their outcome there is
        # unknown, so no absence is stated over them (N-5).
        out.complete = False
        out.skipped.append({"route": "structural", "scope": None, "part": "coordination records",
                            "spans": None, "reason": "structural_atom_not_evaluated"})

    keys = {}

    def found(revision, scope, key):
        hit = out.hits.get(revision)
        if hit is None:
            hit = out.hits[revision] = Hit(revision, scope)
            keys[revision] = key
        return hit

    # The ordered stream after the cursor: spans and coordination records by key. A rendering
    # takes its source's position and group, so it is always generated with its source (R3-3).
    def keyed(span):
        return _span_key(span, out.spans)

    items = []
    for scope, spans in full.items():
        for s in spans:
            key = keyed(s)
            if after is None or key > after:
                items.append((*key, s.number, "span", scope, s))
    for r in records:
        key = (r.position, r.revision, r.revision)
        if after is None or key > after:
            items.append((*key, -1, "coordination", r.scope, r))
    items.sort(key=lambda item: item[:4])
    blocks = list(_blocks(items) if first_block is None else _blocks(items, first_block))
    plans, stopped_early, budget_block = {}, False, None
    lexical_plans = {m.name: lexical.compile_plan(m.predicate, "und") for m in compiled.members
                     if m.group == "lexical" and not _has_structural(m.predicate)}

    def remaining(start):
        rest = [item for blk in blocks[start:] for item in blk]
        return sum(1 for item in rest if item[4] == "span"), sum(1 for item in rest if item[4] == "coordination")

    def skip_blocks(start, reason, part):
        spans, records = remaining(start)
        if spans or records:
            out.skipped.append({"route": "candidate generation", "scope": None, "part": part,
                                "spans": spans, "records": records, "reason": reason})

    # Identifiers first, bounded by the query's units: their hits are clamped like any other,
    # so a target keyed past where this window stops is found again by the next (R4-2).
    _identifiers(conn, committer, caller, compiled.identifiers, snapshots, out,
                 lambda revision, scope, key: found(revision, scope, key) if after is None or key > after else None,
                 budget_only, note)

    def unevaluated(execution, spans):
        """The refs of ``spans`` the execution left undecided (R4-1)."""
        from . import e2
        if isinstance(execution, e2.ExactExecution):
            return set(execution.unevaluated_spans)
        return {s.ref for s in spans} - execution.evaluated - set(execution.matches)

    frontier, lowest = None, []      # the last key generation covered; undecided keys of the stop block
    before_first = False             # the budget ran out before the first block was evaluated
    for index_of_block, block in enumerate(blocks):
        if budget_only() is not None:
            budget_block = index_of_block
            before_first = index_of_block == 0
            lowest.append(block[0][:3])
            out.complete = False
            note("work_budget")
            skip_blocks(index_of_block, "work_budget", "population blocks")
            stopped_early = True
            break
        by_scope = {}
        for item in block:
            if item[4] == "span":
                by_scope.setdefault(item[5], []).append(item[6])
        coordinated = [item[6] for item in block if item[4] == "coordination"]
        undecided = set()
        for member in compiled.members:
            for scope, spans in by_scope.items():
                snapshot = snapshots[scope]
                snapshot.spans = tuple(spans)
                try:
                    plan = snapshot.compile(member.predicate, "und")
                    plans.setdefault(member.name, plan)
                    # Leaves stop for the work budget only; the cap applies to combined results (N-2).
                    execution = jobs.evaluate(snapshot, plan, stop=budget_only)
                finally:
                    snapshot.spans = full[scope]
                if not _complete(execution):
                    out.complete = False
                    parts = _skipped(execution, member.name, scope, spans)
                    if any(part["reason"] == "work_budget" for part in parts):
                        # Only what the stop left undecided clamps the window; a part no window can
                        # decide (an unbuilt tier, an unrepresentable atom) is reported, not waited on (R5-2).
                        undecided |= unevaluated(execution, spans)
                    out.skipped.extend(parts)
                    for part in parts:
                        note(part["reason"])
                        if part["reason"] == "work_budget" and budget_block is None:
                            budget_block = index_of_block
                for ref, facts in _matches(execution):
                    span = out.spans.get(ref)
                    if span is None:
                        continue
                    hit = found(ref[0], scope, keyed(span))
                    hit.spans.setdefault(ref, [])
                    for fact in facts:
                        hit.spans[ref].append({**fact, "route": member.group, "member": member.name})
                    hit.members.setdefault(member.name, 0.0)
            if member.name in lexical_plans:
                for number, record in enumerate(coordinated):
                    if number % 256 == 0 and budget_only() is not None:
                        # Checked like the routes' spans (R3-8): the rest of the block is unsearched.
                        out.complete = False
                        note("work_budget")
                        out.skipped.append({"route": member.name, "scope": None, "part": "coordination records",
                                            "spans": None, "records": len(coordinated) - number,
                                            "reason": "work_budget"})
                        lowest.append((record.position, record.revision, record.revision))
                        if budget_block is None:
                            budget_block = index_of_block
                        break
                    if _coordination_match(record, lexical_plans[member.name]):
                        hit = found(record.revision, record.scope, (record.position, record.revision, record.revision))
                        hit.spans.setdefault((record.revision, 0), []).append(
                            {"route": "lexical", "member": member.name, "via": "original",
                             "representation": "coordination", "revision": record.revision, "span": None,
                             "match_ranges": (), "assessments": []})
                        hit.members.setdefault(member.name, 0.0)
        if budget_block is not None:
            lowest += [keyed(out.spans[ref]) for ref in undecided if ref in out.spans]
            skip_blocks(index_of_block + 1, "work_budget", "population blocks")
            stopped_early = True
            break
        frontier = block[-1][:3]
        # Only candidates generation has reached count toward the cap: identifier hits keyed past
        # this block wait for their own block (R6-2).
        if (sum(1 for revision in out.hits if keys[revision] <= frontier) >= CANDIDATE_CAP
                and index_of_block + 1 < len(blocks)):
            # Generation stops after the block that reached the cap (D4 §16); what it did not
            # reach is named, and the continuation resumes there.
            stopped_early = True
            out.capped = True
            skip_blocks(index_of_block + 1, "candidate_cap", "population after the cap")
            break

    # Every window cut falls at a group's end, so a rendering is always decided with its source
    # (R4-3); ``group_end`` maps a group to its last key in the stream.
    group_end = {}
    for item in items:
        group_end[item[:2]] = item[:3]
    starts = {}
    for number, item in enumerate(items):
        starts.setdefault(item[:2], number)

    # A budget stop leaves part of its block undecided, in no key order. The window keeps the
    # groups before the smallest undecided key and resumes there (R3-1, R4-1). When even the
    # first group is undecided, nothing can be kept in key order. If the first block holds more
    # than one group, the window releases nothing and continues at the same place with a first
    # block of half its groups, so the chain strictly progresses (F-I11AR2-05). Only when one
    # group alone cannot be decided within the budget does the window keep what it checked,
    # report itself budget-limited and offer no continuation (D2 §7.4; a stated limit, I-207).
    unordered = False
    if budget_block is not None:
        first = starts[min(lowest)[:2]] if lowest else None
        if first is None:
            frontier = blocks[budget_block][-1][:3]
        elif first > 0:
            frontier = items[first - 1][:3]
        else:
            groups = list(dict.fromkeys(item[:2] for item in blocks[0]))
            # The window's fixed work (eligibility, the coordination population, identifiers) is
            # the same at any block size: a stop before the first block is not halved (R10-2).
            if len(groups) > 1 and not before_first:
                kept_groups = set(groups[:len(groups) // 2])
                out.shrink = sum(1 for item in blocks[0] if item[:2] in kept_groups)
                frontier = None          # nothing is released: the next window finds it all again
            else:
                frontier, unordered = None, True
                out.terminal = True      # offered a re-issue at a larger class, where one exists (D-187)
    if not blocks and "work_budget" in out.events:
        # The fixed work ran out of budget and nothing was ordered: no smaller block can help, and no
        # cursor exists to continue from (D187R-1; D4 0.53 §16).
        out.terminal = True
    if stopped_early and not unordered:
        # Nothing keyed past what generation covered is released: it is found again later.
        out.hits = {revision: hit for revision, hit in out.hits.items()
                    if frontier is not None and keys[revision] <= frontier}
        if budget_block is not None and frontier is not None and (after is None or frontier > after):
            out.resume = frontier
    # The window: the first CANDIDATE_CAP candidates by key, never cut inside a group; the rest
    # wait for the continuation.
    ordered_keys = sorted(keys[revision] for revision in out.hits)
    # The cap holds in every window. An unordered window has no later window, so what it trims is
    # named in coverage (a stated limit, I-207; R5-1, R6-5).
    trimmed = len(ordered_keys) > CANDIDATE_CAP
    checked = len(ordered_keys)
    inside = False
    if trimmed:
        out.capped = True
        cut = CANDIDATE_CAP
        while cut > 0 and ordered_keys[cut][:2] == ordered_keys[cut - 1][:2]:
            cut -= 1
        inside = cut == 0          # one group alone over the cap: cut inside it, and resume inside it (R5-5)
        ordered_keys = ordered_keys[:cut or CANDIDATE_CAP]
        if unordered:
            # Counted after the cut, which may end before the cap at a group's end (R7-2).
            out.skipped.append({"route": "candidate generation", "scope": None,
                                "part": "checked candidates after the cap", "spans": None, "records": None,
                                "candidates": checked - len(ordered_keys), "reason": "candidate_cap"})
    if out.capped:
        note("candidate_cap")
        out.complete = False
        last = ordered_keys[-1] if ordered_keys else None
        if not trimmed and frontier is not None:
            out.next_cursor = frontier       # everything up to the frontier was decided and kept
        elif inside:
            out.next_cursor = last
        else:
            out.next_cursor = group_end.get(last[:2], last) if last is not None else after
        kept = set(ordered_keys)
        out.hits = {revision: hit for revision, hit in out.hits.items() if keys[revision] in kept}
    elif out.resume is not None:
        out.next_cursor = out.resume
    if unordered:
        out.next_cursor, out.resume = None, None
    out.keys = {revision: keys[revision] for revision in out.hits}
    out.discovered = sorted(out.hits, key=lambda revision: keys[revision])
    out.generation_stopped = stopped_early
    if "work_budget" in out.events and (
            not out.records_complete or len(snapshots) != len(scopes) or any(s.stopped for s in snapshots.values())):
        out.reached = max(0, after[0] - 1) if after else 0
    elif budget_block is not None or out.capped:
        first_unchecked = next((key for key in items if frontier is None or key[:3] > frontier), None)
        if first_unchecked is not None:
            out.reached = max(0, first_unchecked[0] - 1)

    # BM25 over the eligible population only (reading R11-1).
    lexical_tokens = {name: _lexical_tokens(plan) for name, plan in plans.items()
                      if any(m.name == name and m.group == "lexical" for m in compiled.members)}
    union = {token for units in lexical_tokens.values() for paths in units for _, positions in paths
             for forms in positions for token in forms}
    if union and out.hits:
        wanted = {ref for hit in out.hits.values() for ref in hit.spans if ref in out.spans}
        by_representation = {}
        for scope, snapshot in snapshots.items():
            for representation in (analyzer.ORIGINAL, analyzer.RENDERING):
                stats = snapshot.term_statistics(union, representation, wanted, index_key=jobs.index_key,
                                                 read=jobs.read, clock=jobs.clock, stop=budget_only)
                by_representation.setdefault(representation, index.TermStatistics()).merge(stats)
        stopped = [stats for stats in by_representation.values() if stats.stopped or stats.uncounted]
        for stats in stopped:
            out.skipped.append({"route": "ranking statistics", "scope": None, "part": "BM25 statistics",
                                "spans": stats.uncounted, "reason": stats.stopped or "statistics_unavailable"})
            if stats.stopped:
                note(stats.stopped)
                out.complete = False
        for hit in out.hits.values():
            for ref, facts in hit.spans.items():
                span = out.spans.get(ref)
                if span is None:
                    continue
                stats = by_representation[span.representation]
                for name in {f["member"] for f in facts}:
                    if name in lexical_tokens:
                        score = _bm25(lexical_tokens[name], stats.tf.get(ref, {}), span.end - span.start, stats)
                        hit.members[name] = max(hit.members.get(name, 0.0), score)
    out.rendering_only = sum(all(f.get("via") == "rendering_insertion" for fs in hit.spans.values() for f in fs)
                             and bool(hit.spans) for hit in out.hits.values())

    # Published layouts for watermarks and the similarity route.
    a_layout, waiting_layout = {}, {}
    version = embedding.VERSIONS[conf.embedding]
    for scope, snapshot in snapshots.items():
        covered = index.published(conn, tenant, scope, tier="A")
        assigned, embedding_delta = index.coverage(snapshot.spans, covered, version.identity,
                                                   include_incompatible=True, first_owner=False)
        unbacked = similarity.unbacked_parts(conn, tenant, [part for part in covered
                                                           if part.version == version.identity])
        a_layout[scope] = covered, assigned, unbacked
        e1_assigned, indexing = index.coverage(snapshot.spans, snapshot.segments, analyzer.VERSION)
        if waiting_coverage:
            backed = [part for part in covered if part.identity not in unbacked]
            lost = similarity.stream_closure(covered, unbacked)
            recheck = set()
            if lost:
                _, embedding_delta = index.coverage(
                    snapshot.spans, [part for part in backed if part.identity not in lost], version.identity)
                affected, _ = index.coverage(unfiltered[scope], [part for part in backed if part.identity in lost],
                                             version.identity)
                recheck = {span.revision for rows in affected.values() for span in rows}
            waiting_layout[scope] = backed, indexing, embedding_delta, recheck
        e2_assigned, _ = index.coverage(snapshot.spans, index.published(conn, tenant, scope, tier="E2"), eq.VERSION)
        for tier, entries in (("E1", e1_assigned), ("E2", e2_assigned), ("A", assigned)):
            out.watermarks[scope][tier] = max((s.position for rows in entries.values() for s in rows), default=None)

    # The similarity route (§10.3 item 4): every eligible chunk vector, grouped by chunk before top k.
    # The query vector is computed here, after the exact routes, with what they left of the cap.
    if later:
        vector, reason, used = None, "first_window_only", 0
    elif replay is not None:
        vector, reason, used = None, replay, 0                 # a page replays its window's reason
    elif not callable(query):
        vector, reason, used = query
    else:
        vector, reason, used = query(lambda: deadline - clock())
    if not later and vector is None:
        out.replay = reason if reason in REPLAY_REASONS else "query_vector_unavailable"
    out.internal_tokens = used
    if reason == "internal_tokens":
        out.events.append("internal_tokens")
    reached_any = False
    if later and unserved:
        # No window of this search served proposals: similarity was not evaluated in the window
        # that serves them, whatever the cause (R12-1, R13-2).
        out.similarity = {"status": "unevaluated", "reason": "first_window_unevaluated", "k": K}
        out.skipped.append({"route": "similarity", "scope": None, "part": "A", "spans": None,
                            "reason": "first_window_unevaluated"})
    elif later and partial:
        # The proposal window evaluated only part of the A population (an unbuilt tier, an
        # ineligible processor, a failed segment, a budget stop): every later window says so, so
        # the search's last window never reads as fully evaluated (F-I11AR3-01).
        out.similarity = {"status": "partial", "reason": "first_window_partial", "k": K}
        out.skipped.append({"route": "similarity", "scope": None, "part": "A", "spans": None,
                            "reason": "first_window_partial"})
    elif later:
        # Proposals are served with the first candidate window only (R-17).
        out.similarity = {"status": "first_window_only", "reason": None, "k": K}
    elif vector is None:
        out.similarity = {"status": "unevaluated", "reason": reason, "k": K}
        if reason == "work_budget":
            # The deadline cut the query's embedding: a budget stop like any other (F-I11AR2-04).
            out.complete = False
            note("work_budget")
        # A tier that did not run is named in the skipped parts and the text, never silent.
        out.skipped.append({"route": "similarity", "scope": None, "part": "A", "spans": None, "reason": reason})
    else:
        scopes_of, problems = {}, []
        ready = similarity.ready_scopes(conn, tenant, version, allow_damaged=True)
        reached = set()

        def problem(scope, reason, parts=()):
            row = {"route": "similarity", "scope": scope, "part": "A", "spans": None, "reason": reason}
            if parts:
                row.update(part="A segment", _ids=parts)
            problems.append(row)
            note(reason)

        def rows():
            seen = 0
            for scope, snapshot in snapshots.items():
                stopped = budget_only()
                if scope not in ready:
                    if stopped:
                        problem(scope, stopped)
                    elif embedding.policy(conn, tenant, scope) is None:
                        problem(scope, "processor_ineligible")
                    else:
                        problem(scope, "a_unbuilt")
                    continue
                population = {s.ref for s in snapshot.spans}
                renderings = {s.revision for s in snapshot.spans if s.original_revision is not None}
                catalog, assigned, unbacked = a_layout[scope]
                parts = [segment for segment in catalog if assigned.get(segment.identity) or (
                    segment.continuation is not None and tuple(segment.continuation[:2]) in population)]
                if stopped:
                    problem(scope, stopped, [segment.identity for segment in parts])
                    continue

                def eligible(locator):
                    return (bool(locator.spans)
                            and all((locator.revision, no) in population for no, *_ in locator.spans)
                            and (locator.rendering is None or locator.rendering in renderings))

                streams = similarity.published_vectors(
                    conn, jobs, scope, version, eligible, catalog=parts, timing=out.segment_timing,
                    stop=budget_only, population=snapshot.spans, query=vector)
                for position, (segment, unavailable, segment_rows) in enumerate(streams):
                    failure = unavailable or ("key" if segment.identity in unbacked else None)
                    if budget_only() is not None:
                        failure = "work_budget"
                    if failure is None:
                        try:
                            for locator, score in segment_rows:
                                # An unreadable part has no vector and never counts as reached.
                                reached.add(scope)
                                seen += 1
                                if seen % 256 == 0 and budget_only() is not None:
                                    raise UpmsError("payload_unavailable", reason="work_budget")
                                scopes_of[locator.revision, locator.chunk] = scope
                                yield locator, score
                            reached.add(scope)  # Read to the end, even if no vector survived.
                        except UpmsError as error:
                            failure = error.fields.get("reason") or error.code
                    if failure == "work_budget":
                        problem(scope, failure, [part.identity for part in parts[position:]])
                        break
                    if failure is not None:
                        problem(scope, failure, (segment.identity,))

        best = similarity.best(None, rows(), K)
        reached_any = bool(reached)
        for scope in scopes:
            if scope not in snapshots:
                problem(scope, "work_budget")
        out.similarity = {"status": "evaluated" if not problems else "partial", "reason": None, "k": K,
                          "withheld_as_exact_elsewhere": 0}
        out.skipped.extend(problems)
        unconfirmed = []
        for score, locator in best:
            target = _overlapping(out.hits, locator)
            if target is not None:
                target.similarity.append({"route": "similarity", "representation": locator.representation,
                                          "match": "matched", "chunk": locator.chunk})
                target.similarity_scores.append(score)
            elif locator.revision in keys or (locator.rendering and locator.rendering in keys):
                continue      # an exact candidate cut from this window, never a proposal (R-17)
            else:
                unconfirmed.append((score, locator))
        # While generation was cut short, a proposal's record may be an exact item of a later
        # window: it is confirmed against the exact plan before it is proposed (N-3).
        exact_later, uncertain, reasons = _exact_elsewhere(
            snapshots, full, jobs, compiled, plans, unconfirmed, out, budget_only) \
            if out.capped or stopped_early else (set(), set(), set())
        unconfirmed_withheld = 0
        for score, locator in unconfirmed:
            revisions = {locator.revision} | ({locator.rendering} if locator.rendering else set())
            if revisions & exact_later:
                out.withheld += 1      # an exact item elsewhere, never a proposal (R3-6)
                continue
            if revisions & uncertain:
                unconfirmed_withheld += 1      # exactness unknown: withheld, and named (R3-6)
                continue
            out.proposals.append(Proposal(locator, score, scopes_of.get((locator.revision, locator.chunk))))
        out.similarity["withheld_as_exact_elsewhere"] = out.withheld
        if unconfirmed_withheld:
            out.similarity["status"] = "partial"
            reason = "work_budget" if "work_budget" in reasons else "exact_status_unknown"
            out.skipped.append({"route": "similarity", "scope": None, "part": "proposals", "spans": None,
                                "chunks": unconfirmed_withheld, "reason": reason})
            note(reason)
    # Proposals the budget kept from the proposal window: owed to a shrunk window at the first
    # cursor, otherwise stated as never served by every later window (R10-4, R12-1).
    out.proposals_owed = not later and not out.proposals and (
        (vector is None and reason == "work_budget")
        or any(p["route"] == "similarity" and p["reason"] == "work_budget" for p in out.skipped))
    # The proposal window evaluated no similarity when it had no vector, or when no A segment was
    # read to a vector or to its end (each scope's tier was unbuilt, ineligible, failed or cut
    # before it, R16-1): a status of ``partial`` with nothing
    # compared is unevaluated for every later window (F-I11AR3-01). One that read some of it but
    # not all is partial for them, whether or not it served proposals; an evaluated window, with
    # or without proposals, is neither.
    status = out.similarity.get("status") if out.similarity else None
    evaluated_nothing = status == "unevaluated" or (status == "partial" and not reached_any)
    out.never_served = not later and not out.proposals and evaluated_nothing
    out.partial_first = not later and status == "partial" and not out.never_served
    _group_skipped(out)
    # Every field present, null where it does not apply (D4 §10.5, R4-6).
    for part in out.skipped:
        part.setdefault("parts", None)
        part.setdefault("records", None)
        part.setdefault("chunks", None)
        part.setdefault("candidates", None)
    if out.similarity is not None:
        out.similarity.setdefault("withheld_as_exact_elsewhere", None)
    if waiting_coverage:
        out.waiting = _waiting(conn, jobs, tenant, scopes, snapshots, waiting_layout, unfiltered,
                               version, evaluated_at, metadata_deadline)
    out.elapsed = clock() - started
    return out


def _exact_elsewhere(snapshots, full, jobs, compiled, plans, unconfirmed, out, stop):
    """The revisions among the would-be proposals that the exact plan matches (N-3)."""
    wanted = {locator.revision for _, locator in unconfirmed} | {
        locator.rendering for _, locator in unconfirmed if locator.rendering}
    matched, unknown, reasons = set(), set(), set()
    for scope, spans in full.items():
        subset = tuple(s for s in spans if s.revision in wanted or s.original_revision in wanted)
        if not subset:
            continue
        snapshot = snapshots[scope]
        snapshot.spans = subset
        try:
            for member in compiled.members:
                plan = plans.get(member.name) or snapshot.compile(member.predicate, "und")
                execution = jobs.evaluate(snapshot, plan, stop=stop)
                matched.update(ref[0] for ref, _ in _matches(execution))
                if not _complete(execution):
                    # Unknown whether it is exact: never proposed as similarity-only (R3-6: named).
                    unknown.update(s.revision for s in subset)
                    reasons.update(part["reason"] for part in _skipped(execution, member.name, scope, subset))
        finally:
            snapshot.spans = spans
    return matched, unknown - matched, reasons


def _overlapping(hits, locator):
    """An exact item one of whose matched spans the chunk covers (§10.3 item 5, reading R-17)."""
    for revision in (locator.revision, locator.rendering):
        hit = hits.get(revision) if revision else None
        if hit is None:
            continue
        chunk_spans = {no for no, *_ in locator.spans}
        for ref in hit.spans:
            span_no = ref[1]
            if revision == locator.revision and span_no in chunk_spans:
                return hit
            if revision == locator.rendering:
                return hit
    return None


def _identifiers(conn, committer, caller, identifiers, snapshots, out, found, stop=lambda: None,
                 note=lambda reason: None):
    """Exact identifiers: a readable record of the population, a coordination record, or a
    coordination key's records (§10.2 item 2, F-I11A-06)."""
    if not identifiers:
        return
    population = {}
    for scope, snapshot in snapshots.items():
        for span in snapshot.spans:
            population.setdefault(span.revision, (scope, span))
    for identifier in identifiers:
        halt = stop()
        if halt is not None:
            out.skipped.append({"route": "identifier", "scope": None, "part": "identifiers", "spans": None,
                                "reason": halt})
            out.complete = False
            note(halt)
            break
        revisions = [identifier]
        key = conn.execute("SELECT revision_id FROM canonical.key_registry_entry WHERE tenant_id = %s AND key_id = %s",
                           (committer.tenant_id, identifier)).fetchone()
        if key is not None and authz.readable(conn, caller, key[0]):
            revisions = [row[0] for row in conn.execute(
                "SELECT revision_id FROM canonical.coordination WHERE tenant_id = %s AND key_ref = %s"
                " ORDER BY commit_position", (committer.tenant_id, identifier))]
        for revision in revisions:
            fact = {"route": "identifier", "member": "identifier", "via": "original", "assessments": [],
                    "revision": revision, "match_ranges": ()}
            if revision in population:
                scope, span = population[revision]
                hit = found(revision, scope, _span_key(span, out.spans))
                if hit is not None:
                    hit.identifier = True
                    hit.spans.setdefault(span.ref, []).append({**fact, "representation": "original", "span": span.ref})
            elif revision in out.coordination:
                record = out.coordination[revision]
                hit = found(revision, record.scope, (record.position, record.revision, record.revision))
                if hit is not None:
                    hit.identifier = True
                    hit.spans.setdefault((revision, 0), []).append(
                        {**fact, "representation": "coordination", "span": None})


# ------------------------------------------------------------------ ordering (§10.3 item 6)

def order_exact(hits, meta, home_scope, ordering=1, task_matches=frozenset()):
    """Ordering version 1: task association, home scope, explicit priority (none in this slice),
    current state with open obligations first, lexical rank, then newest and the revision id.
    Version 2: reciprocal rank fusion over the lexical, structural and similarity route groups,
    ``key(x) = sum_g 1 / (60 + rank_g(x))``, ties broken by version 1's order (D4 §10.3 item 6).
    Ordering never excludes; its keys are neither stored nor shown."""
    def state(row):
        if row.get("coord_kind") is not None:
            return 0 if row.get("status") == "open" else 2
        return 1

    def key(hit):
        row = meta.get(hit.revision, {})
        lexical_rank = max(hit.members.values(), default=0.0)
        return (hit.revision not in task_matches, hit.scope != home_scope, state(row),
                -lexical_rank, -(row.get("position") or 0), hit.revision)
    first = sorted(hits.values(), key=key)
    if ordering == 1:
        return first
    return fuse(first)


def _routes(hit):
    return {f.get("route") for facts in hit.spans.values() for f in facts}


def fuse(first):
    """Ordering version 2 over the version-1 order ``first``."""
    position = {hit.revision: i for i, hit in enumerate(first)}

    def lexical_rank(hit):
        best = max((hit.members.get(f["member"], 0.0) for facts in hit.spans.values() for f in facts
                    if f.get("route") == "lexical"), default=0.0)
        return -best, position[hit.revision]
    groups = [
        sorted((h for h in first if "lexical" in _routes(h)), key=lexical_rank),
        [h for h in first if _routes(h) & {"structural", "identifier"}],
        sorted((h for h in first if h.similarity_scores),
               key=lambda h: (-max(h.similarity_scores), position[h.revision])),
    ]
    score = {}
    for group in groups:
        for rank, hit in enumerate(group, start=1):
            score[hit.revision] = score.get(hit.revision, 0.0) + 1.0 / (RRF_K0 + rank)
    return sorted(first, key=lambda h: (-score.get(h.revision, 0.0), position[h.revision]))


def order_proposals(proposals, meta=None, home_scope=None, task_matches=frozenset()):
    return sorted(proposals, key=lambda p: (p.locator.revision not in task_matches,
                                           home_scope is not None and p.scope != home_scope, -p.score,
                                           -(meta or {}).get(p.locator.revision, {}).get("position", 0),
                                           p.locator.revision, p.locator.chunk))


def _task_matches(conn, committer, revisions, task_ref):
    """Task frames are protected fields. Read only already eligible candidates' frames."""
    if task_ref is None or not revisions:
        return frozenset()
    matches = set()
    for revision, sealed, scope, key in conn.execute(
            "SELECT f.revision_id, f.sealed, f.frame_scope, e.checkpoint_task_key"
            " FROM canonical.context_frame f JOIN canonical.event e USING (tenant_id, revision_id)"
            " WHERE f.tenant_id = %s AND f.revision_id = ANY(%s)", (committer.tenant_id, list(revisions))):
        if key is not None and key == checkpoint.task_key(committer, scope, task_ref):
            matches.add(revision)
        elif task_ref != "unknown":
            try:
                frame = coordination._open(conn, committer, revision, "context_frame", sealed)
            except UpmsError:
                continue
            if frame.get("task_ref") == task_ref:
                matches.add(revision)
    return matches


def _ordering(conn, committer, outcome, home_scope, ordering, task_ref):
    revisions = set(outcome.hits) | {p.locator.revision for p in outcome.proposals}
    origins = {span.revision: span.original_revision for span in outcome.spans.values()
               if span.revision in revisions and span.original_revision is not None}
    meta = _record_rows(conn, committer.tenant_id, revisions)
    associated = _task_matches(conn, committer, revisions | set(origins.values()), task_ref)
    associated = associated | {rev for rev, original in origins.items() if original in associated}
    return (meta, order_exact(outcome.hits, meta, home_scope, ordering, associated),
            order_proposals(outcome.proposals, meta, home_scope, associated))


# ------------------------------------------------------------------ the operation

@dataclass
class Plan:
    plan_id: str
    request: Request
    compiled: Compiled
    fields: dict


def record_plan(committer, caller, request: Request, compiled: Compiled, home_scope: str, scopes,
                conf: Configuration = CONFIGURATIONS[1], extra: dict | None = None) -> Plan:
    plan_id = new_id()
    fields = {
        "compiler_version": COMPILER_VERSION, "configuration": conf.number, "ordering_version": conf.ordering,
        "embedding_version": embedding.VERSIONS[conf.embedding].identity, "analyzer_version": analyzer.VERSION,
        "extractor_version": eq.VERSION, "request": request.fields(), "k": K,
        "members": [{"name": m.name, "group": m.group} for m in compiled.members],
        "identifiers": compiled.identifiers, "resolved": [{k: v for k, v in r.items() if k != "mention"}
                                                          for r in compiled.resolved],
        "scopes": sorted(scopes), "principal": caller.principal, "session": caller.session_id,
        "admission": {"estimate": None, "note": NO_ESTIMATE},
        "caps": {"candidate_cap": CANDIDATE_CAP, "work_budget": WORK_BUDGET,
                 "class": dict(zip(("engine_seconds", "internal_tokens", "content"),
                                   CLASS_CAPS[request.consequence_class]))},
        "escalation": None, "home_scope": home_scope,
        # An ordering the configuration does not bind serves only for evaluation (N-8).
        "evaluation_ordering": conf.ordering != CONFIGURATIONS[conf.number].ordering,
        **(extra or {}),
    }
    sealed_doc = {**request.text(), "resolved": compiled.resolved, "unresolved": compiled.unresolved}

    def write(txn):
        txn.insert("plan", {"plan_id": plan_id, "fields": fields, "compiler_version": COMPILER_VERSION,
                            "sealed": txn.seal(plan_id, home_scope, "plan", sealed_doc)})
    committer.internal(write)
    return Plan(plan_id, request, compiled, fields)


def _refined(conn, tenant, caller, plan_id):
    """The fields of a plan this caller's session recorded, which a new search refines (R14 item 3).
    Any other plan, or none, is refused alike."""
    if plan_id is None:
        return None
    if not is_id(plan_id):
        raise _invalid("refines_plan")
    row = conn.execute("SELECT fields FROM canonical.plan WHERE tenant_id = %s AND plan_id = %s",
                       (tenant, plan_id)).fetchone()
    if row is None or (row[0].get("principal"), row[0].get("session")) != (caller.principal, caller.session_id):
        raise _invalid("refines_plan")
    return row[0]


def load_plan(conn, committer, caller, plan_id) -> Plan:
    row = conn.execute("SELECT fields, sealed FROM canonical.plan WHERE tenant_id = %s AND plan_id = %s",
                       (committer.tenant_id, plan_id)).fetchone()
    if row is None or row[0].get("principal") != caller.principal or row[0].get("session") != caller.session_id:
        raise UpmsError("position_unsatisfied", reason="token")
    fields, sealed = row
    text = coordination._open(conn, committer, plan_id, "plan", sealed)
    request = Request.restore(fields["request"], text)
    declared = {tuple(map(_mention, _units(r["mention"]))): r["resolved_to"]
                for r in text.get("resolved", []) if r["basis"] == "declaration"
                and authz.readable(conn, caller, r["resolved_to"])}
    return Plan(plan_id, request, compile_request(request, caller, declared, legacy_aliases=fields["compiler_version"] == "2"), fields)


def search(delivery, jobs, server_key, *, caller, connection_id, process_id, args, home_scope, processing,
           configuration: int = 1, ordering: int = 1):
    """``search`` (§10.1): compile, record the plan, execute eligibility first and release."""
    committer = delivery.committer
    tenant = committer.tenant_id
    conf = served(configuration, ordering)
    binding = getattr(committer, "label_model", None)
    count = None
    if binding is not None:
        try:
            count = binding.get().count
        except UpmsError:
            count = None
    detail = served_layer(args.get("detail"), ("index",), "index")
    max_content, task_ref = args.get("max_content"), args.get("task_ref")
    continuation = args.get("continuation_token")
    if continuation is not None and "plan_ref" in args:
        raise _invalid("plan_ref")
    if "escalate" in args and (args["escalate"] is not True or args.get("plan_ref") is None or continuation is not None):
        raise _invalid("escalate")
    minimum = args.get("min_position")
    start, cursor, answered, expected, bound, unknown = (0, 0), None, 0, None, None, False
    floor, first_block, owed, unserved, partial, replay = None, None, False, False, False, None
    approved = escalation.grant.get()
    reserve_failed = False
    compile_seconds, compile_cut = 0.0, False
    if minimum is not None:
        floor = tokens.verify(server_key, minimum, kind="snapshot", tenant=tenant, principal=caller.principal)
    if continuation is not None:
        token = tokens.verify(server_key, continuation, kind="continuation", tenant=tenant,
                              principal=caller.principal, bind=caller.session_id)
        page = token.extra or {}
        mark = page.get("c")
        if (page.get("op") != "search" or not all(type(page.get(k)) is int and page[k] >= 0 for k in ("e", "s", "n"))
                or not (mark is None or (isinstance(mark, list) and len(mark) == 3 and type(mark[0]) is int
                                         and is_id(mark[1]) and is_id(mark[2])))
                or type(page.get("u", False)) is not bool or type(page.get("l", False)) is not bool
                or not (page.get("b") is None or (type(page["b"]) is int and page["b"] >= 1))
                or any(page.get(k, 1) != 1 for k in ("q", "x", "y")) or sum(k in page for k in ("q", "x", "y")) > 1
                or page.get("v", "work_budget") not in REPLAY_REASONS):
            raise UpmsError("position_unsatisfied", reason="token")
        with read_snapshot(committer.conninfo) as conn:
            plan = load_plan(conn, committer, caller, page.get("p"))
        if (plan.fields.get("configuration"), plan.fields.get("ordering_version")) != (conf.number, conf.ordering):
            # The build now serves another configuration; the plan's answer cannot continue.
            raise UpmsError("position_unsatisfied", reason="configuration_changed")
        # A continuation answers from the plan's original snapshot (F-I11A-08). A floor beyond it
        # cannot be met by continuing: the caller restarts the search.
        bound = token.position
        if floor is not None and floor.position > bound:
            raise UpmsError("position_unsatisfied", reason="restart_required", reached=tokens.issue(
                server_key, kind="snapshot", tenant=tenant, principal=caller.principal,
                scopes=list(token.scopes), position=bound, compact=True))
        start, answered, expected, unknown = (page["e"], page["s"]), page["n"], page.get("f"), page.get("u", False)
        cursor = tuple(page["c"]) if page.get("c") is not None else None
        first_block, owed, unserved, partial = page.get("b"), "q" in page, "x" in page, "y" in page
        replay = page.get("v")
        request, compiled = plan.request, plan.compiled
        compile_cut = bool(page.get("l"))
        if compile_cut:
            plan = replace(plan, compiled=compile_request(request, caller))
        if approved is not None:
            plan = replace(plan, fields={**plan.fields, "escalation": {
                "request": approved["ref"], "estimate": approved["budget"], "answer": "approved"}})
    else:
        reissue = args.get("plan_ref")
        if reissue is None:
            request, inherited = check(args, delivery.sizer, count), None
        else:
            request, inherited = _reissued(committer, caller, args)
        if args.get("escalate") is True:
            if set(args) - {"plan_ref", "task_ref", "escalate", "request_id"}:
                raise _invalid("escalate")
            approved = escalation.consume(delivery, caller, "search", task_ref, reissue, self_service=True)
            reserve_failed = approved is None
        with read_snapshot(committer.conninfo) as conn:
            scopes = readable_scopes(conn, tenant, caller)
            authz.require_record_scope(conn, caller, home_scope)
            compile_start = accounting_clock()
            compile_cap = (approved["budget"]["engine_ms"] / 1000 if approved is not None
                           else min(CLASS_CAPS[request.consequence_class][0], WORK_BUDGET))
            try:
                aliases = _declared_referents(conn, committer, caller, request, scopes,
                                              _referent_deadline(compile_start, compile_cap))
            except MetadataBudget:
                aliases, compile_cut = {}, True
            compiled = compile_request(request, caller, aliases)
            compile_seconds = accounting_clock() - compile_start
            if floor is not None:
                reached = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                                       (tenant,)).fetchone()[0]
                if floor.position > reached:
                    raise UpmsError("position_unsatisfied", reached=tokens.issue(
                        server_key, kind="snapshot", tenant=tenant, principal=caller.principal,
                        scopes=sorted(scopes), position=reached, compact=True))
            refined = _refined(conn, tenant, caller, args.get("refines_plan"))
            extra = dict(inherited or {})
            if refined is not None:
                # Narrowing records the plan it refines and its root discover plan; what it leaves
                # unexplored is counted on every page, at the release (R14 items 3, 4; F-11B-R2-02).
                root = refined.get("root_plan") if refined.get("operation") != "discover" else args["refines_plan"]
                extra.update({"refines_plan": args["refines_plan"], "root_plan": root})
            if reissue is not None:
                # A re-issue keeps the plan it re-issues and that plan's narrowing (I-212).
                extra["reissue_of"] = reissue
            if approved is not None:
                extra["escalation"] = {"request": approved["ref"], "estimate": approved["budget"],
                                       "answer": "task" if approved["self_service"] else "approved"}
        plan = record_plan(committer, caller, request, compiled, home_scope, scopes, conf, extra)
    caps = CLASS_CAPS[request.consequence_class]
    class_limit = caps[2] if caller.session_id else 1 << 30
    allowance = delivery.allowance(caller, task_ref)
    engine_cap = int(1000 * min(caps[0], WORK_BUDGET))
    estimated_t = count(request.semantic_text or request.query_text) if count is not None else 0
    build_budget = approved["budget"]["engine_ms"] if approved is not None else engine_cap
    internal_limit = approved["budget"]["internal_tokens"] if approved is not None else caps[1]
    reserved_once = False
    fresh_budget = None
    fresh_reserved = 0
    metadata_seconds = compile_seconds
    # The query embedding is request-local. ``execute`` computes it after the exact routes, within
    # the same engine cap, and only in the window that serves proposals (N-9; F-I11AR2-04, R10-1).
    def query(remaining):
        limit = fresh_budget["internal_tokens"] if fresh_budget is not None else internal_limit
        return _query_vector(committer, processing, request.semantic_text or request.query_text, limit,
                             embedding.VERSIONS[conf.embedding], remaining=remaining)

    def build(bound_tokens, release_id, readable):
        nonlocal reserved_once, reserve_failed, metadata_seconds, fresh_reserved
        spent_compiling, metadata_seconds = metadata_seconds, 0.0
        charge = approved is not None and not reserve_failed
        reserved = 0
        if charge and not reserved_once:
            reserved = escalation.reserve_engine(delivery, caller, allowance, build_budget,
                                                 approved=not approved["self_service"])
            reserved_once = True
            if reserved < build_budget:
                escalation.settle_engine(delivery, caller, allowance, reserved, 0.0)
                reserve_failed = True
                charge = False
        started = accounting_clock()
        try:
            return assemble(bound_tokens, release_id, build_budget / 1000, spent_compiling, readable)
        finally:
            if fresh_budget is not None:
                elapsed = spent_compiling + accounting_clock() - started
                escalation.settle_engine(delivery, caller, allowance, fresh_reserved,
                                         min(fresh_budget["engine_ms"] / 1000, elapsed))
                fresh_reserved = 0
            elif charge:
                elapsed = spent_compiling + accounting_clock() - started
                escalation.settle_engine(delivery, caller, allowance, reserved, min(build_budget / 1000, elapsed))

    def assemble(bound_tokens, release_id, budget, spent_compiling, readable):
        nonlocal fresh_budget, fresh_reserved
        build_start = accounting_clock()
        with read_snapshot(committer.conninfo) as conn:
            access = _release_access(conn, tenant, caller, readable)
            if list(access) != readable:
                raise Reassemble()
            limit = structure_limit(request.consequence_class, readable, caller.session_id is not None)

            def envelope(*, error=None, reason=None):
                return Content(None, [], "refused" if error else "budget_limited", None, {}, error=error,
                               structure_limit=limit, plan_ref=plan.plan_id, recovery_unavailable=reason)

            def checked(content, effective_plan, epochs=None, prepare=None):
                def validate(txn):
                    if _release_access(txn.conn, tenant, caller, readable) != access:
                        raise Reassemble()
                    if epochs is not None and _release_epochs(txn.conn, tenant, readable) != epochs:
                        raise Reassemble()

                def finalize(txn):
                    if continuation is None:
                        fields = effective_plan.fields
                        if effective_plan.compiled != plan.compiled:
                            compiled = effective_plan.compiled
                            fields = {**fields, "identifiers": compiled.identifiers,
                                      "resolved": [{k: v for k, v in r.items() if k != "mention"}
                                                   for r in compiled.resolved]}
                            sealed = txn.seal(plan.plan_id, home_scope, "plan", {
                                **request.text(), "resolved": compiled.resolved, "unresolved": compiled.unresolved})
                            txn.conn.execute("UPDATE canonical.plan SET fields = %s, sealed = %s"
                                             " WHERE tenant_id = %s AND plan_id = %s",
                                             (Jsonb(fields), sealed, tenant, plan.plan_id))
                        elif fields != plan.fields:
                            txn.conn.execute("UPDATE canonical.plan SET fields = %s"
                                             " WHERE tenant_id = %s AND plan_id = %s",
                                             (Jsonb(fields), tenant, plan.plan_id))
                    if prepare is not None:
                        prepare(txn)

                content.validate = validate
                content.prepare = finalize if continuation is None or prepare is not None else None
                return content

            def attach_offer(content, deep_budget, arguments, *, fits=False, ref=None):
                def prepare(txn):
                    approval = escalation.offer(delivery, caller, home_scope, "search", task_ref, deep_budget,
                                                arguments, self_service=fits, ref=ref, txn=txn)
                    if fits:
                        context = {"task_ref": task_ref} if task_ref is not None else {}
                        content.next_calls.insert(0, {"tool": "upms_search", "args": {
                            "plan_ref": plan.plan_id, "escalate": True, **context}})
                    else:
                        content.error = UpmsError("escalation_required", estimate=deep_budget,
                                                  approval_ref=approval).to_dict()
                return prepare

            deadline = accounting_clock() + max(0.0, budget - spent_compiling)
            declared = {capture.mention_words(r["mention"]): r["resolved_to"]
                        for r in plan.compiled.resolved if r["basis"] == "declaration"}
            effective_plan = plan
            alias_cut = compile_cut
            if declared:
                try:
                    current_aliases = _declared_referents(
                        conn, committer, caller, request, readable,
                        min(deadline, _referent_deadline(accounting_clock(), budget)), mentions=declared)
                except MetadataBudget:
                    current_aliases, alias_cut = {}, True
                if alias_cut and continuation is None:
                    effective_plan = replace(plan, compiled=compile_request(request, caller))
                elif any(current_aliases.get(alias) != ref for alias, ref in declared.items()):
                    if continuation is not None:
                        error = UpmsError("position_unsatisfied", reason="declared_referents_changed")
                        return checked(envelope(error=error.to_dict()), effective_plan)
                    effective_plan = replace(plan, compiled=compile_request(request, caller, current_aliases))
            estimate = None
            if continuation is None and allowance is not None:
                estimate = escalation.estimate(conn, tenant, caller, readable, request,
                                               effective_plan.compiled, delivery.sizer)
                effective_plan = replace(effective_plan, fields={**effective_plan.fields, "scopes": readable,
                    "admission": {"estimate": estimate, "interval": "unknown",
                                  "note": NO_ESTIMATE if estimate is None else "fitted predictor"}})
            needs_deep = continuation is None and approved is None and not reserve_failed and allowance is not None and (
                estimated_t > caps[1] or estimate is not None and (
                    estimate["engine_ms"] > engine_cap or estimate["internal_tokens"] > caps[1]
                    or estimate["content_ref"] > min(class_limit, bound_tokens.whole)))
            deep_budget = None
            reserved = 0
            if reserve_failed and fresh_budget is None:
                if estimate is None:
                    content = envelope()
                    context = {"task_ref": task_ref} if task_ref is not None else {}
                    content.next_calls.append({"tool": "upms_search", "args": {"plan_ref": reissue, **context}})
                    return checked(content, effective_plan, _release_epochs(conn, tenant, readable))
                if estimate["content_ref"] <= bound_tokens.whole:
                    ms = estimate["engine_ms"]
                    if approved is None:
                        # The original offer is still live. Consume it and reserve the
                        # fresh budget in one transaction, or leave it live on refusal.
                        fresh = escalation.consume(delivery, caller, "search", task_ref, reissue,
                                                   self_service=True, reserve_budget=estimate)
                        if fresh is not None:
                            fresh_budget, fresh_reserved = estimate, ms
                    else:
                        reserved = escalation.reserve_engine(delivery, caller, allowance, ms)
                        if reserved == ms:
                            fresh_budget, fresh_reserved = estimate, reserved
                        else:
                            escalation.settle_engine(delivery, caller, allowance, reserved, 0.0)
                if fresh_budget is None:
                    content = envelope()
                    content.status = "refused"
                    return checked(content, effective_plan, _release_epochs(conn, tenant, readable), prepare=attach_offer(
                        content, estimate, {"plan_ref": reissue}))
            if fresh_budget is not None:
                budget = fresh_budget["engine_ms"] / 1000
                deadline = build_start + max(0.0, budget - spent_compiling)
                effective_plan = replace(effective_plan, fields={**effective_plan.fields, "escalation": {
                    "request": reissue, "estimate": fresh_budget, "answer": "task"}})
            if needs_deep and request.consequence_class == "decision_basis":
                deep_budget = estimate or {"engine_ms": engine_cap, "internal_tokens": estimated_t, "content_ref": 0}
                engine_left = escalation.engine_remaining(delivery, caller, allowance)
                if deep_budget["engine_ms"] > engine_left or deep_budget["content_ref"] > bound_tokens.whole:
                    content = envelope()
                    content.status = "refused"
                    return checked(content, effective_plan, _release_epochs(conn, tenant, readable), prepare=attach_offer(
                        content, deep_budget, {"plan_ref": plan.plan_id}, ref=plan.plan_id))
            outcome = execute(conn, committer, jobs, caller, request, effective_plan.compiled, query, conf=conf,
                              bound=bound, cursor=cursor, answered=answered, unknown=unknown,
                              first_block=first_block, proposals_owed=owed, unserved=unserved,
                              partial=partial, replay=replay, within=frozenset(readable),
                              budget=budget, metadata_deadline=deadline, waiting_coverage=True)
            if alias_cut:
                _metadata_cut(outcome, "declared_referents")
            outcome.versions["compiler"] = plan.fields["compiler_version"]
            reached = outcome.position if outcome.reached is None else outcome.reached
            if floor is not None and floor.position > reached:
                error = UpmsError("position_unsatisfied", reached=tokens.issue(
                    server_key, kind="snapshot", tenant=tenant, principal=caller.principal,
                    scopes=sorted(outcome.scopes), position=reached, compact=True))
                return checked(envelope(error=error.to_dict()), effective_plan)
            try:
                outcome.capture_gaps = _capture_gaps(conn, tenant, caller, outcome, deadline)
            except MetadataBudget:
                outcome.capture_gaps = [CAPTURE_GAP, "session capture gaps not evaluated within the engine cap"]
                _metadata_cut(outcome, "capture")
            if plan.fields.get("root_plan") is not None:
                from . import discover
                # On execute's snapshot, after the right is held, within the plan's remaining engine
                # time; a stop is named, never silent (F-11B-R2-02 to -04).
                deadline = time.monotonic() + max(0.0, budget - outcome.elapsed)
                outcome.unexplored = discover.unexplored(
                    conn, committer, caller, plan.fields["root_plan"], request.filters,
                    stop=lambda _refs=(): "work_budget" if time.monotonic() >= deadline else None,
                    bound=outcome.position, within=frozenset(readable),
                    context={} if task_ref is None else {"task_ref": task_ref}, sizer=delivery.sizer)
                outcome.skipped.extend(outcome.unexplored["skipped"])
            meta, ordered, proposals = _ordering(conn, committer, outcome, home_scope, conf.ordering, task_ref)
            fingerprint = hashlib.sha256(render({
                "cursor": list(cursor) if cursor else None, "first_block": first_block, "owed": owed,
                "unserved": unserved, "partial": partial,
                "exact": [h.revision for h in ordered],
                "proposals": [p.ref for p in proposals],
                # The similarity projection too: its state and each exact item's route matches, so
                # a page whose recomputed vector failed, or matched otherwise, is refused even when
                # no proposal was served (F-I11AR3-02).
                # A window without a vector is bound by the reason its pages replay (R16-4).
                "similarity": [(outcome.similarity or {}).get("status"),
                               outcome.replay if outcome.replay is not None else (outcome.similarity or {}).get("reason")],
                "matches": [sorted(str(m["chunk"]) for m in h.similarity) for h in ordered],
                "events": outcome.events}).encode("utf-8")).hexdigest()
            if expected is not None and fingerprint != expected:
                error = UpmsError("position_unsatisfied", reason="search_projection_changed")
                return checked(envelope(error=error.to_dict()), effective_plan)
            page_exact = ordered[start[0]:start[0] + request.page_size]
            texts, shown = _page_texts(conn, jobs, outcome, page_exact,
                                proposals[start[1]:start[1] + min(request.page_size, PROPOSALS_MAX)], delivery.sizer)
            for hit in page_exact:
                if meta[hit.revision]["coord_kind"] is not None:
                    meta[hit.revision].update(_coordination_details(
                        conn, committer, caller, hit.revision, readable, outcome.position, request.intent))
            suppressed = {h.revision for h in page_exact if _suppressed(conn, tenant, h.revision)}
            watermarks = {scope: {tier: None if pos is None else tokens.issue(
                server_key, kind="watermark", tenant=tenant, principal=caller.principal, scopes=[scope], position=pos)
                for tier, pos in tiers.items()} for scope, tiers in outcome.watermarks.items()}
            try:
                restore_lines = restore_coverage.required(restore_coverage.gap_lines, conn, tenant)
            except restore_coverage.CoverageUnavailable:
                return checked(envelope(reason="coverage_unavailable"), effective_plan)
            sensitive = declared or any("conflicts" in row for row in meta.values())
            epochs = _release_epochs(conn, tenant, readable) if sensitive else None
        snapshot = tokens.issue(server_key, kind="snapshot", tenant=tenant, principal=caller.principal,
                                scopes=sorted(outcome.scopes), position=outcome.position)
        content = _content(delivery, server_key, caller, effective_plan, request, outcome, ordered, proposals, meta, texts, shown,
                        suppressed, start, cursor, fingerprint, snapshot, watermarks, release_id, bound_tokens,
                        detail, max_content, task_ref, restore_lines)
        if needs_deep and approved is None:
            content.status = "budget_limited"
        prepare = content.prepare
        if deep_budget is not None and content.text is not None:
            prepare = attach_offer(content, deep_budget, {"plan_ref": plan.plan_id}, fits=True, ref=plan.plan_id)
        return checked(content, effective_plan, epochs, prepare)

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id, operation="search",
                         class_limit=class_limit, max_content=max_content, task_ref=task_ref,
                         scopes=lambda: _scopes_of(committer, caller), home_scope=home_scope, build=build,
                         proactive=request.intent in SUPPRESSING_INTENTS,
                         structure_limit=structure_limit(request.consequence_class, (), caller.session_id is not None))


def _reissued(committer, caller, args) -> Request:
    """A re-issue of a recorded plan of this session: its request, with only its class and page
    size changed if given (I-212), and the narrowing fields it inherits. A plan this caller cannot
    load is refused as invalid."""
    if set(args) - REISSUE_ARGUMENTS or not is_id(args["plan_ref"]):
        raise _invalid("plan_ref")
    with read_snapshot(committer.conninfo) as conn:
        try:
            old = load_plan(conn, committer, caller, args["plan_ref"])
        except UpmsError:
            raise _invalid("plan_ref") from None
    cls = args.get("consequence_class", old.request.consequence_class)
    if cls not in CLASSES:
        raise _invalid("consequence_class")
    page = args.get("page_size", old.request.page_size)
    if type(page) is not int or not 1 <= page <= PAGE_MAX:
        raise _invalid("page_size")
    from dataclasses import replace as _replace
    # A re-issued narrowing keeps its root, so what it leaves unexplored is still counted (R14).
    inherited = {k: old.fields[k] for k in ("refines_plan", "root_plan") if old.fields.get(k) is not None}
    return _replace(old.request, consequence_class=cls, page_size=page), inherited


def _scopes_of(committer, caller):
    with read_snapshot(committer.conninfo) as conn:
        return readable_scopes(conn, committer.tenant_id, caller)


def _release_epochs(conn, tenant, scopes):
    return conn.execute(
        "SELECT scope_id, evidence_epoch, barrier_epoch FROM canonical.epoch"
        " WHERE tenant_id = %s AND scope_id = ANY(%s) ORDER BY scope_id", (tenant, scopes)).fetchall()


def _release_access(conn, tenant, caller, scopes):
    # A scope can remain effective via the reader's own records after its broad read was removed.
    return {scope: ("r" in (authz.scope_rights(conn, caller.principal, scope) or ()),
                    authz.session_grant(conn, caller.session_id, scope, caller.principal)
                    if caller.session_id is not None else None)
            for scope in readable_scopes(conn, tenant, caller) if scope in scopes}


def _metadata_cut(outcome, route):
    outcome.complete = False
    if "work_budget" not in outcome.events:
        outcome.events.append("work_budget")
    outcome.skipped.append({"route": route, "scope": None, "part": route,
                            "spans": None, "parts": None, "reason": "work_budget"})


def _capture_gaps(conn, tenant, caller, outcome, deadline=None):
    if caller.session_id is None:
        return [CAPTURE_GAP]
    gaps = []
    with _metadata_window(conn, deadline):
        checks = (
            ("", "e.declarations_state = 'missing'", "captured session records are missing declarations"),
            (" JOIN canonical.context_frame f USING (tenant_id, revision_id)",
             """e.channel = 'captured_turn' AND f.preceding_turn_refs = '"unknown"'::jsonb""",
             "captured session turns have unknown preceding-turn references"),
        )
        for join, predicate, message in checks:
            _metadata_check(conn, deadline)
            with conn.cursor(name="retrieval_capture_gaps") as cursor:
                cursor.execute(
                    "SELECT e.revision_id FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
                    + join + " WHERE e.tenant_id = %s AND e.session_id = %s AND e.commit_position <= %s"
                    " AND r.home_scope = ANY(%s) AND " + predicate,
                    (tenant, caller.session_id, outcome.position, outcome.scopes))
                for revision, in cursor:
                    _metadata_check(conn, deadline)
                    if authz.readable(conn, caller, revision):
                        gaps.append(message)
                        break
    return [CAPTURE_GAP, *(gaps or ["no additional session capture gaps recorded"])]


def _suppressed(conn, tenant, revision):
    from . import lifecycle
    return lifecycle.suppressed(conn, tenant, revision)


def _cut(text, sizer, limit):
    """At most ``limit`` reference tokens, cut back to a word boundary."""
    if sizer.count(text) <= limit:
        return text
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if sizer.count(text[:mid]) <= limit:
            lo = mid
        else:
            hi = mid - 1
    piece = text[:lo]
    boundary = max(piece.rfind(" "), piece.rfind("\n"))
    return piece[:boundary] if boundary > 0 else piece


def context_hits(conn, delivery, jobs, caller, query_text, processing, conf, scopes, position, home_scope, cursor,
                 budget, checkpoint_ref=None, task_ref=None, *, checkpoint_query=True):
    """Get context candidates through the same eligible exact and similarity routes as search."""
    if jobs is None or not query_text:
        return [], {"status": "not_evaluated", "reason": "no_task_query" if not query_text else "retrieval_unavailable"}, None
    committer = delivery.committer
    request = Request(query_text, intent="task_continuation", page_size=PAGE_MAX)
    proactive = replace(caller, route="proactive")
    deadline = accounting_clock() + budget
    compile_cut, aliases, excluded = False, {}, frozenset()
    processor_allowed = checkpoint_ref is None or not checkpoint_query
    try:
        with _metadata_window(conn, deadline):
            keys = []
            if task_ref is not None:
                keys = [checkpoint.task_key(committer, scope, task_ref) for scope in scopes]
            if checkpoint_ref is not None:
                row = conn.execute("SELECT r.home_scope, r.restriction_tags, e.checkpoint_task_key"
                                   " FROM canonical.record r JOIN canonical.event e USING (tenant_id, revision_id)"
                                   " WHERE r.tenant_id = %s AND r.revision_id = %s",
                                   (committer.tenant_id, checkpoint_ref)).fetchone()
                if checkpoint_query:
                    processor_allowed = (row is not None and set(row[1]) <= embedding.SATISFIED_TAGS
                                         and embedding.policy(conn, committer.tenant_id, row[0]) is not None)
                if task_ref is None and row is not None and row[2] is not None:
                    keys.append(bytes(row[2]))
            if keys:
                excluded = frozenset(rev for rev, in conn.execute(
                    "SELECT revision_id FROM canonical.event WHERE tenant_id = %s"
                    " AND checkpoint_task_key = ANY(%s) AND commit_position <= %s",
                    (committer.tenant_id, keys, position)))
        aliases = _declared_referents(conn, committer, proactive, request, scopes,
                                      min(deadline, _referent_deadline(accounting_clock(), budget)))
    except MetadataBudget:
        compile_cut = True
    compiled = compile_request(request, proactive, aliases)
    # This is a task-derived query, not the author's exact phrase. Match the lexical
    # terms independently so an independent record can contribute to the task.
    compiled.members[:] = [
        replace(member, predicate=lexical.Or(member.predicate.operands))
        if member.group == "lexical" and isinstance(member.predicate, lexical.And) else member
        for member in compiled.members
    ]

    def query(remaining):
        if not processor_allowed:
            return None, "processor_ineligible", 0
        if processing is None:
            return None, "embedding_model", 0
        return _query_vector(committer, processing, query_text, CLASS_CAPS["recall"][1],
                             embedding.VERSIONS[conf.embedding], remaining=remaining)

    outcome = execute(conn, committer, jobs, proactive, request, compiled, query, conf=conf,
                      bound=position, cursor=cursor, within=frozenset(scopes), budget=budget,
                      metadata_deadline=deadline, excluded=excluded)
    if compile_cut:
        _metadata_cut(outcome, "context_compiler")
    meta, exact, proposals = _ordering(conn, committer, outcome, home_scope, conf.ordering, task_ref)
    texts, shown = _page_texts(conn, jobs, outcome, exact, proposals, delivery.sizer)
    rows = []
    for hit in exact:
        if meta[hit.revision]["coord_kind"] is not None:
            meta[hit.revision].update(_coordination_details(
                conn, committer, proactive, hit.revision, scopes, outcome.position, request.intent))
        item = _exact_item(hit, meta, position, outcome, texts.get(hit.revision), (),
                           texts.get((hit.revision, "original")))
        span = outcome.spans[_selected(hit)] if hit.revision not in outcome.coordination else None
        rows.append((item, span, hit.revision, None))
    for proposal in proposals:
        locator = proposal.locator
        item = _proposal_item(proposal, meta, texts.get(proposal.ref), outcome.versions, position,
                              texts.get((proposal.ref, "original")))
        span = outcome.spans.get((locator.revision, locator.spans[0][0])) if locator.spans else None
        rows.append((item, span, locator.revision, locator.rendering))
    hits = []
    for item, span, revision, rendering_ref in rows:
        excerpt = item["excerpt"]
        key = item.get("proposal_ref", revision)
        index_ranges = [shown[k] for k in (key, (key, "original"), (key, "prefix"), (key, "suffix")) if k in shown]
        excerpt_ranges = index_ranges
        if (span is not None and span.original_revision is None and excerpt is not None
                and item.get("proposal_ref") is None):
            try:
                from .reads import _section
                payload = jobs.read(conn, span)
                lo, hi = span.start, span.end
                extent = _section(payload, lo, hi) or (max(0, lo - 160), min(len(payload), hi + 160))
                facts = outcome.hits[revision].spans.get(_selected(outcome.hits[revision]), ())
                matches = [start for fact in facts for start, _ in (fact.get("match_ranges") or ())]
                anchor = min(matches, default=lo)
                before = payload[max(extent[0], anchor - 64):anchor].decode("utf-8", errors="ignore")
                while delivery.sizer.count(before) > 8:
                    before = before[len(before) // 2:]
                combined = before + payload[anchor:extent[1]].decode("utf-8", errors="ignore")
                around = combined.lstrip()
                excerpt = _cut(around, delivery.sizer, 240)
                item["excerpt"] = _cut(around, delivery.sizer, EXCERPT_TOKENS)
                start = anchor - len(before.encode("utf-8")) + len(combined[:len(combined) - len(around)].encode("utf-8"))
                index_ranges = [(revision, start, start + len(item["excerpt"].encode("utf-8")))]
                excerpt_ranges = [(revision, start, start + len(excerpt.encode("utf-8")))]
            except UpmsError:
                pass
        cite = item["selected_span"]
        ref = cite["span"][0] if cite is not None and cite["span"] else revision
        refs = list(dict.fromkeys(r for r in (revision, ref, rendering_ref, *item.get("source_refs", ()),
                                                   *meta[revision].get("conflict_sources", ()))
                                  if r is not None))
        fields = ("revision_ref", "selected_span", "source_classes", "attribution", "modality", "act_state",
                  "correction_or_deletion_status", "via", "interpretation", "excerpt", "original_excerpt",
                  "decision", "conflicts", "conflicts_omitted", "proposal_ref", "label", "chunk", "representation", "rendering_ref")
        projected = {key: item[key] for key in fields if item.get(key) is not None}
        facts = item["exact_facts"]
        projected["exact_facts"] = {
            "source_integrity": facts["source_integrity"],
            "route_matches": [{key: value for key, value in zip(("route", "representation", "match"), match)}
                              for match in dict.fromkeys((fact["route"], fact["representation"], fact["match"])
                                                         for fact in facts["route_matches"])]}
        projected["support"] = "unassessed"
        hits.append((projected, {**projected, "excerpt": excerpt}, refs, (index_ranges, excerpt_ranges)))
    total = _total(outcome)
    # Context carries these alongside the hub in one content bound. Unset dimensions
    # contribute no information, and the scope statement is already in its envelope.
    skipped = [{key: value for key, value in part.items() if value is not None or key == "parts"}
               for part in outcome.skipped]
    versions = {**outcome.versions, "embedding": conf.embedding}
    return hits, {"status": "complete" if outcome.complete else "partial", "exact": total, "versions": versions,
                  "similarity": outcome.similarity, "skipped": skipped, "events": outcome.events}, outcome.next_cursor


def _coordination_details(conn, committer, caller, revision, scopes, position, intent):
    from datetime import datetime, timezone

    proactive = intent in SUPPRESSING_INTENTS
    selected = replace(caller, route="proactive") if proactive else caller

    def eligible(ref):
        return authz.readable(conn, selected, ref) and not rendering.inactive(conn, committer.tenant_id, [ref])

    rows = coordination.projection_rows(conn, committer, scopes, position, datetime.now(timezone.utc),
                                       eligible, revision, check=lambda: None, same_key_only=True)
    relation = next((fields for _, fields, _, _ in rows), {})
    conflicts = relation.get("conflicts", [])
    result = {"conflicts": conflicts, "conflicts_omitted": relation.get("conflicts_omitted", 0),
              "conflict_sources": [row["revision_id"] for row in conflicts]}
    if "decision" in relation:
        result.update(_decision_item(conn, committer.tenant_id, caller, revision, scopes))
    return result


def _decision_item(conn, tenant, caller, revision, scopes):
    status, kind, decider, authority, interval, basis = conn.execute(
        "SELECT decision_status, decision_kind, decider, authority_basis_ref, effective_interval, basis_records"
        " FROM canonical.coordination WHERE tenant_id = %s AND revision_id = %s",
        (tenant, revision)).fetchone()
    inspection = replace(caller, route="inspection")

    def supported(ref):
        row = conn.execute("SELECT home_scope FROM canonical.record WHERE tenant_id = %s AND revision_id = %s",
                           (tenant, ref)).fetchone()
        return row is not None and row[0] in scopes and authz.readable(conn, inspection, ref)

    fields, support = coordination.decision_projection(
        conn, tenant, None, supported, kind=kind, status=status, decider=decider, authority=authority,
        interval=interval, basis=basis, deleted=lambda ref: authz.deleted_link(conn, inspection, ref))
    return {"decision": {"status": fields["status"], "kind": fields["kind"], "labels": fields["labels"]},
            "decision_sources": support}


def _page_texts(conn, jobs, outcome, exact, proposals, sizer):
    """Index-layer excerpts for the items on this page only (§10.8 Layers)."""
    texts, shown = {}, {}

    def excerpt(key, rev, start, body, limit):
        text = _cut(body, sizer, limit)
        texts[key] = text
        shown[key] = (rev, start, start + len(text.encode("utf-8")))
        return text

    for hit in exact:
        record = outcome.coordination.get(hit.revision)
        if record is not None:
            texts[hit.revision] = _cut(record.text.split("\n")[-1], sizer, EXCERPT_TOKENS)
            continue
        ref = _selected(hit)
        span = outcome.spans[ref]
        try:
            payload = jobs.read(conn, span)
        except UpmsError:
            texts[hit.revision] = None
            continue
        body = payload[span.start:span.end].decode("utf-8", errors="replace")
        ranges = [interval for fact in hit.spans[ref]
                  for interval in (fact.get("match_ranges") or (fact.get("match_range"),))
                  if interval is not None]
        start = span.start
        if ranges:
            lo = max(0, ranges[0][0] - span.start)
            before = payload[span.start:span.start + lo].decode("utf-8", errors="ignore")
            cut = max(before.rfind(" ", 0, max(0, len(before) - 40)), 0)
            tail = before[cut:]
            leading = tail.lstrip()
            start += len(before[:cut + len(tail) - len(leading)].encode("utf-8"))
            body = leading + payload[span.start + lo:span.end].decode("utf-8", errors="replace")
        excerpt(hit.revision, span.revision, start, body,
                EXCERPT_TOKENS if span.original_revision is None else EXCERPT_TOKENS // 2)
        if span.original_revision is not None:
            try:
                source = jobs.source_span(conn, span)
                payload = jobs.read(conn, source)
                original = payload[source.start:source.end].decode("utf-8", errors="replace")
                key = (hit.revision, "original")
                original_text = excerpt(key, source.revision, source.start, original, EXCERPT_TOKENS // 2)
                texts[key] = (original_text, [source.start, source.end])
            except UpmsError:
                texts[(hit.revision, "original")] = (None, None)
    for proposal in proposals:
        locator = proposal.locator
        span = outcome.spans.get((locator.revision, locator.spans[0][0])) if locator.spans else None
        try:
            payload = jobs.read(conn, span) if span is not None else None
        except UpmsError:
            payload = None
        if payload is None:
            texts[proposal.ref] = None
            continue
        raw = payload[locator.start:locator.end].decode("utf-8", errors="replace")
        if locator.rendering is None:
            excerpt(proposal.ref, locator.revision, locator.start, raw, EXCERPT_TOKENS)
        else:
            excerpt((proposal.ref, "original"), locator.revision, locator.start, raw, EXCERPT_TOKENS // 2)
            rendered_span = next((s for ref, s in outcome.spans.items() if ref[0] == locator.rendering), None)
            if rendered_span is None:
                texts[proposal.ref] = None
                continue
            try:
                source = jobs.source_span(conn, rendered_span)
                edits = [(source.start + edit["insert_at"], edit["text"], source.end)
                         for edit in jobs.read_edits(conn, rendered_span)]
                rendered = similarity.render_chunk(payload, locator.start, locator.end, edits).decode("utf-8")
                # A rendered chunk composition can contain bytes outside this replacement span.
                # Those original bytes are recorded separately when shown in the paired excerpt.
                start = max(locator.start, source.start)
                prefix = max(0, start - locator.start)
                local_start = start - source.start + sum(len(text.encode("utf-8")) for at, text, _ in edits if at < start)
                shown_text = _cut(rendered, sizer, EXCERPT_TOKENS // 2)
                texts[proposal.ref] = shown_text
                n = len(shown_text.encode("utf-8"))
                if prefix:
                    shown[(proposal.ref, "prefix")] = (locator.revision, locator.start, locator.start + min(prefix, n))
                local_size = min(max(0, n - prefix), rendered_span.end - local_start)
                if local_size:
                    shown[proposal.ref] = (locator.rendering, local_start, local_start + local_size)
                suffix = max(0, n - prefix - local_size)
                if suffix:
                    shown[(proposal.ref, "suffix")] = (locator.revision, source.end, source.end + suffix)
            except UpmsError:
                texts[proposal.ref] = None
    return texts, shown


def _selected(hit):
    def rank(ref):
        facts = hit.spans[ref]
        return (-max((hit.members.get(f["member"], 0.0) for f in facts), default=0.0), ref[1])
    return min(hit.spans, key=rank)


def _versions(conf: Configuration = CONFIGURATIONS[1]):
    return {"analyzer": analyzer.VERSION, "extractor": eq.VERSION, "embedding": embedding.VERSIONS[conf.embedding].identity,
            "ordering": conf.ordering, "compiler": COMPILER_VERSION, "configuration": conf.number}


def _common(row, *, source_integrity, snapshot, route_matches, selected_span, modality, act_state, status=None):
    """The fields every item carries, exact or proposed (D4 §10.5, X24)."""
    return {
        "selected_span": selected_span,
        "source_refs": [], "judgment_refs": [], "statement_refs": [], "flag_refs": [],
        "source_classes": row.get("classes", []),
        "attribution": {"channel": row.get("channel") or ("coordination" if row.get("coord_kind") else None),
                        "witness": row.get("witness") or row.get("owner")},
        "modality": modality, "act_state": act_state,
        "conditions": None, "synthesis": None, "standing_ref": None,
        "applicable_objection_refs": [], "review_obligation_refs": [], "freshness": None,
        "qualifications": [], "restriction_tags": [], "correction_or_deletion_status": status,
        "archive_state": row.get("archive_state"),
        "exact_facts": {"source_integrity": source_integrity, "eligible_at": snapshot, "population_member": True,
                        "route_matches": route_matches},
        "assessments": [],
    }


def _exact_item(hit, meta, snapshot, outcome, text, suppressed, original=None):
    row = meta.get(hit.revision, {})
    facts = [f for fs in hit.spans.values() for f in fs]
    record = outcome.coordination.get(hit.revision)
    if record is not None:
        selected, span_classes = None, []
    else:
        ref = _selected(hit)
        span = outcome.spans[ref]
        extent = original[1] if original is not None else [span.start, span.end]
        selected = {"span": list(span.citation), "bytes": extent}
        span_classes = list(span.source_classes or ())
    witnesses = {f.get("via") for f in facts}
    via = next((kind for kind in ("original", "declaration", "tag", "extraction", "rendering_insertion")
                if kind in witnesses), "original")
    coordination_row = row.get("coord_kind") is not None
    rendering_row = row.get("kind") == "rendering"
    matches = []
    for f in facts:
        entry = {"route": f.get("route"), "member": f.get("member"), "representation": f.get("representation"),
                 "match": "matched", "span": None if f.get("span") is None else list(f["span"]),
                 "versions": outcome.versions}
        if f.get("kind") is not None:
            entry["via"] = f["via"]
            entry["structural"] = {"kind": f["kind"]}
        matches.append(entry)
    for s in hit.similarity:
        matches.append({**s, "member": "similarity", "versions": outcome.versions})
    item = {"revision_ref": hit.revision, **_common(
        row, source_integrity="verified" if text is not None else "unavailable", snapshot=snapshot,
        route_matches=matches, selected_span=selected,
        modality=row.get("coord_kind") if coordination_row else ("interpretation" if rendering_row else None),
        act_state=row.get("status") if coordination_row else ("unconfirmed" if rendering_row else None),
        status="suppressed" if hit.revision in suppressed else None)}
    item.update({"matched_spans": sorted(list(r) for r in hit.spans if r in outcome.spans),
                 "span_classes": span_classes, "via": via,
                 "interpretation": "interpretation, unconfirmed" if rendering_row else None,
                 "excerpt": text, "home_scope": hit.scope})
    if original is not None:
        item["original_excerpt"] = original[0]
    if coordination_row:
        item["conflicts"] = row.get("conflicts", [])
        if row.get("conflicts_omitted"):
            item["conflicts_omitted"] = row["conflicts_omitted"]
    if row.get("decision") is not None:
        item["decision"] = row["decision"]
        item["source_refs"] = row["decision_sources"]
    return item


def _proposal_item(proposal, meta, text, versions, snapshot, original=None):
    locator = proposal.locator
    row = meta.get(locator.revision, {})
    item = {"revision_ref": locator.revision, **_common(
        row, source_integrity="verified" if text is not None else "unavailable", snapshot=snapshot,
        route_matches=[{"route": "similarity", "member": "similarity", "representation": locator.representation,
                        "match": "similarity_only", "versions": versions}],
        selected_span={"span": [locator.revision, locator.spans[0][0]] if locator.spans else None,
                       "bytes": [locator.start, locator.end]},
        modality="interpretation" if locator.representation == "rendering" else None,
        act_state="unconfirmed" if locator.representation == "rendering" else None)}
    item.update({"proposal_ref": proposal.ref, "label": "similarity proposal", "chunk": locator.chunk,
                 "spans": [list(s) for s in locator.spans], "representation": locator.representation,
                 "rendering_ref": locator.rendering, "via": None,
                 "interpretation": "interpretation, unconfirmed" if locator.representation == "rendering" else None,
                 "excerpt": text})
    if locator.rendering is not None:
        item["original_excerpt"] = original
    return item


CAP_EVENTS = ("candidate_cap", "work_budget")
LIMITING_EVENTS = ("candidate_cap", "work_budget", "internal_tokens")


def _unknown_so_far(outcome):
    """Whether any window so far left an exact part unevaluated for a reason other than a cap:
    the final total can then be no better than ``unknown`` (R3-2)."""
    return outcome.carried_unknown or any(
        s["reason"] not in ("work_budget", "candidate_cap") for s in outcome.skipped
        if s["route"] not in ("similarity", "ranking statistics"))


def _total(outcome):
    """Exact counting stops at a cap (lower bound); a part left unevaluated without one leaves the
    count unknown. The internal-token cap stops only the similarity route, never exact counting."""
    status = "lower_bound" if outcome.capped or any(e in outcome.events for e in CAP_EVENTS) else (
        "exact" if outcome.complete and not outcome.carried_unknown else "unknown")
    return {"value": outcome.answered + len(outcome.hits), "unit": "item", "status": status}


def _content(delivery, server_key, caller, plan, request, outcome, ordered, proposals, meta, texts, ranges, suppressed,
             start, cursor, fingerprint, snapshot, watermarks, release_id, bound, detail, max_content, task_ref=None,
             restore_lines=()):
    """One page of a window, under ``bound`` (``delivery.Bounds``: memory text, structure and the
    whole apart, D-186). Every next call it offers carries the caller's ``task_ref``, so following it
    draws on the same task allowance (F-I11AR4-01)."""
    context = {} if task_ref is None else {"task_ref": task_ref}
    sizer = delivery.sizer
    tenant = delivery.committer.tenant_id
    e0, s0 = start
    if not 0 <= e0 <= len(ordered) or not 0 <= s0 <= len(proposals):
        raise UpmsError("position_unsatisfied", reason="token")
    # At most min(page_size, 5) places go to proposals; the rest, never negative, to exact items.
    page_props = proposals[s0:s0 + min(request.page_size, PROPOSALS_MAX)]
    page_exact = ordered[e0:e0 + max(0, request.page_size - len(page_props))]
    entries = [("exact", h) for h in page_exact] + [("proposal", p) for p in page_props]
    # Pending document embeddings are reported separately from similarity tier availability (§10.4).
    exact_routes = bool(plan.compiled.members or plan.compiled.identifiers)
    absent = (exact_routes and not ordered and cursor is None and outcome.complete and not outcome.events
              and outcome.similarity.get("status") == "evaluated")
    total = _total(outcome)
    # A stop in the unexplored counts makes the answer budget-limited; its events and hit total
    # stay the search's own (I-211; F-11B-R3-04).
    limited = (any(e in outcome.events for e in LIMITING_EVENTS)
               or (outcome.unexplored or {}).get("status") == "budget_limited")
    capped = outcome.capped

    def issue(extra):
        if outcome.first_block is not None and "b" not in extra:
            extra = {**extra, "b": outcome.first_block}     # the same window, paged (F-I11AR2-05)
        same = "f" in extra          # a page of this same window
        if same:
            # A page keeps its window's roles, and replays its query vector (R11-3).
            marks = {"q": outcome.owed_in, "x": outcome.unserved_in, "y": outcome.partial_in}
            if outcome.replay is not None:
                extra = {**extra, "v": outcome.replay}
        else:
            # The next window: a shrunk one at the first cursor owes the cut proposals; any window
            # past it says none was served (R10-4, R12-1).
            unserved_next = outcome.unserved_in or outcome.proposals_owed or outcome.never_served
            partial_next = (outcome.partial_in or outcome.partial_first) and not unserved_next
            owe = outcome.proposals_owed and extra.get("c") is None
            marks = {"q": owe, "x": unserved_next and not owe, "y": partial_next and not owe}
        extra = {**extra, **{k: 1 for k, on in marks.items() if on}}
        return tokens.issue(server_key, kind="continuation", tenant=tenant, principal=caller.principal,
                            scopes=sorted(outcome.scopes), position=outcome.position, bind=caller.session_id,
                            extra={k: v for k, v in extra.items() if v is not None or k == "c"})

    def page(n):
        shown = entries[:n]
        exact = [h for kind, h in shown if kind == "exact"]
        props = [p for kind, p in shown if kind == "proposal"]
        next_e, next_s = e0 + len(exact), s0 + len(props)
        cont = None
        if next_e < len(ordered) or next_s < len(proposals):
            extra = {"op": "search", "p": plan.plan_id, "c": list(cursor) if cursor else None,
                     "n": outcome.answered, "e": next_e, "s": next_s, "f": fingerprint, "u": outcome.carried_unknown}
        elif (capped or outcome.resume is not None) and outcome.next_cursor is not None and (
                cursor is None or tuple(outcome.next_cursor) > tuple(cursor)):
            # This window's candidates are all released; the search itself continues (F-I11A-02).
            # The next window starts after the last candidate this one released; proposals were
            # all served with the first window.
            extra = {"op": "search", "p": plan.plan_id, "c": list(outcome.next_cursor), "e": 0, "s": 0,
                     "n": outcome.answered + len(ordered), "u": _unknown_so_far(outcome),
                     # After a budget stop the next window starts with this window's first block, not
                     # the default again, so a shrunk chain is not re-halved (F-I11AR2-05).
                     "b": None if capped else outcome.first_block}
        elif outcome.shrink is not None:
            # A budget stop left this window's first group undecided: the search continues at the
            # same place with a smaller first block, releasing nothing twice (F-I11AR2-05).
            extra = {"op": "search", "p": plan.plan_id, "c": list(cursor) if cursor else None, "e": 0, "s": 0,
                     # It released nothing, and the next window evaluates the same items again: only
                     # what earlier windows left unknown is carried (R13-4).
                     "n": outcome.answered + len(ordered), "u": outcome.carried_unknown, "b": outcome.shrink}
        else:
            extra = None
        if extra is not None:
            if any(part["route"] == "declared_referents" for part in outcome.skipped):
                extra["l"] = True
            cont = issue(extra)
        cut = n < len(entries)
        more = next_e < len(ordered) or next_s < len(proposals)
        events = list(outcome.events) + (["page_limit"] if more and not cut else []) + (["content_cut"] if cut else [])
        items = [_exact_item(h, meta, snapshot, outcome, texts.get(h.revision), suppressed,
                             texts.get((h.revision, "original"))) for h in exact]
        items += [_proposal_item(p, meta, texts.get(p.ref), outcome.versions, snapshot,
                                 texts.get((p.ref, "original"))) for p in props]
        result = _memory_result(plan, request, outcome, snapshot, watermarks, release_id, detail, exact, props,
                                items, total, events, cont, absent, max_content, outcome.answered,
                                len(ordered) + len(proposals))
        text = _rendering(plan, request, outcome, exact, props, items, total, events, absent)
        if restore_lines:
            result["coverage"]["restore"] = restore_lines
            text += "\n" + "\n".join(restore_lines)
        # The memory text is each item's excerpt, once in the JSON and once in the rendering (D-186).
        memory = sum(sizer.count(text) + sizer.count(json.dumps(text, ensure_ascii=False))
                     for item in items for text in (item["excerpt"], item.get("original_excerpt"))
                     if text is not None)
        # Core §10.3's selected tokens: this page's memory text, D2 §2's C_ref (X24).
        result["budget"]["selected_tokens"] = _n(memory, sizer.identity)
        return render(result), text, cont, events, len(exact), len(props), memory

    # The structure limit of this window's own scopes (SC-D186R-A).
    limit = structure_limit(request.consequence_class, outcome.scopes, caller.session_id is not None)

    def accept(parts):
        # The memory text under the class's limit and ``max_content``, the structure under its own
        # limit, and the whole under the task allowance (D-186, I-213).
        result, text, *_, memory = parts
        whole = sizer.count(result) + sizer.count(text)
        return (memory <= bound.content and whole - memory <= limit
                and (bound.whole is None or whole <= bound.whole))

    fit = None if max_content == 0 else fit_page(sizer, None, 0, len(entries), page, accept=accept)
    if fit is None:
        calls = _recovery(sizer, page, plan, request, max_content, limit, caller.session_id is not None,
                          bound.whole, context)
        content = Content(None, [], "budget_limited", None, {"returned": 0, "total": len(ordered)}, calls,
                          plan_ref=plan.plan_id, structure_limit=limit,
                          recovery_unavailable=None if calls else "page_over_limits")
        if calls and calls[0].get("call") == "escalate":
            higher = _recovery(sizer, page, plan, request, 0, limit, True, None, context)
            current = escalation.arguments.get() or {}
            args = (current if "continuation_token" in current else
                    higher[0]["args"] if higher else {"plan_ref": plan.plan_id, "page_size": 1})
            replay = {key: value for key, value in args.items()
                      if key in escalation.REPLAY_FIELDS and key != "max_content"}
            if "continuation_token" in replay:
                replay.pop("plan_ref", None)

            def prepare(txn):
                estimate = calls[0]["estimated_content_ref"] + calls[0]["estimated_structure_ref"]
                approval = escalation.offer(delivery, caller, plan.fields["home_scope"], "search", task_ref, {
                    "content_ref": estimate + estimate // 20 + 64, "engine_ms": 4_000,
                    "internal_tokens": 50_000}, replay, txn=txn)
                calls[0] = {**calls[0], "approval_ref": approval, **context}

            content.prepare = prepare
        return content
    n, (result, text, cont, events, n_exact, n_props, memory) = fit
    status = "budget_limited" if limited else ("cut" if "content_cut" in events else "complete")
    counts = {"returned": n_exact, "total": total["value"], "total_status": total["status"],
              "proposals": n_props, "remaining": len(ordered) - e0 - n_exact}
    next_calls = [{"tool": "upms_search", "args": {"continuation_token": cont, **context},
                   "estimated_content_ref": None}] if cont else []
    larger = _escalation(request.consequence_class)
    if cont is None and outcome.terminal and larger is not None:
        # A first group no budget decided ends the search; it is re-issued once at the class with
        # the next larger engine cap, from its first window (D-187, I-207, I-212).
        next_calls = [{"tool": "upms_search", "args": {"plan_ref": plan.plan_id, "consequence_class": larger,
                                                        **context},
                       "estimated_content_ref": None}]
    shown, support, spans = [], set(), []

    def cite(ref, start, end):
        # A partial excerpt already records this span at the range actually sent.
        if not any(rev == ref and lo < end and start < hi for rev, lo, hi in spans):
            spans.append((ref, start, end))

    for kind, hit in entries[:n]:
        key = hit.revision if kind == "exact" else hit.ref
        spans.extend(ranges[k] for k in (key, (key, "original"), (key, "prefix"), (key, "suffix")) if k in ranges)
        if kind == "exact":
            shown.extend([hit.revision, *meta[hit.revision].get("conflict_sources", ())])
            support.update(meta[hit.revision].get("decision_sources", ()))
            if hit.revision not in outcome.coordination:
                shown.append(outcome.spans[_selected(hit)].citation[0])
                citations = set(hit.spans)
                citations.update(tuple(fact["span"]) for facts in hit.spans.values()
                                 for fact in facts if fact.get("span") is not None)
                for ref in sorted(citations):
                    if (span := outcome.spans.get(ref)) is not None:
                        shown.append(span.revision)
                        cite(span.revision, span.start, span.end)
        else:
            shown.append(hit.locator.revision)
            for _, lo, hi in hit.locator.spans:
                cite(hit.locator.revision, lo, hi)
            if hit.locator.rendering is not None:
                shown.append(hit.locator.rendering)
    for kind in ("indexing", "embedding"):
        for ref, number in outcome.waiting[kind]["spans"]:
            span = outcome.spans[ref, number]
            shown.append(ref)
            cite(ref, span.start, span.end)
    inspection_only = support.difference(shown)
    return Content(text, list(dict.fromkeys([*shown, *sorted(inspection_only)])), status, detail, counts, next_calls,
                   result=result, plan_ref=plan.plan_id, memory_ref=memory, structure_limit=limit,
                   inspection_items=frozenset(inspection_only), spans=spans)


def _escalation(cls):
    """The class with the next larger engine cap, or None (D-187; D4 §10.6)."""
    cap = CLASS_CAPS[cls][0]
    larger = [name for name in CLASSES if CLASS_CAPS[name][0] > cap]
    return min(larger, key=lambda name: (CLASS_CAPS[name][0], CLASSES.index(name))) if larger else None


def _recovery(sizer, page, plan, request, max_content, limit, session, remaining=None, context=None):
    """The executable call that obtains a page none of whose items fits (D4 §10.10; F-I11AR2-03).

    It re-issues the recorded plan by reference, one item per page, with the one-item page's
    measured memory text: a continuation token does not fit the 256-token envelope beside its
    fixed fields, a plan reference does. When the page's memory text and structure fit the
    class's limits but not ``max_content``, the re-issue alone serves (``max_content`` is delivery
    context); when either does not fit the class's limit, the re-issue names the smallest class
    whose limits hold both, and nothing is offered when none does; otherwise the task allowance
    bound it, and the call is the owner's escalation (§10.6). A re-issue starts the plan again at
    its first window (I-212). Memory text and structure are counted apart, and each call states
    both; the allowance a page needs is their sum (D-186, I-213, D186R-2). The bounds are judged
    together: a page the remaining task allowance cannot hold is the owner's escalation whatever
    else keeps it out, and a re-issue carries the caller's task (F-I11AR4-01)."""
    result, text, *_, memory = page(1)
    structure = sizer.count(text) + sizer.count(result) - memory
    cls = request.consequence_class
    content_limit = CLASS_CAPS[cls][2] if session else 1 << 30
    sizes = {"estimated_content_ref": memory, "estimated_structure_ref": structure}
    args = {"plan_ref": plan.plan_id, "page_size": 1, **(context or {})}
    # The re-issued page is assembled again; its structure may differ by the margin (F-I11AR5-01).
    expected = structure + reissue_margin(structure)
    if remaining is not None and memory + expected > remaining:
        return [{"call": "escalate", "by": "owner_direct_entry", **sizes}]
    if memory > content_limit or expected > limit:
        extra = limit - STRUCTURE_LIMITS[cls]            # the per-scope part, the same at every class
        larger = [name for name in CLASSES
                  if CLASS_CAPS[name][2] >= memory and STRUCTURE_LIMITS[name] + extra >= expected]
        if not larger:
            return []
        args["consequence_class"] = min(larger, key=lambda name: (CLASS_CAPS[name][2], STRUCTURE_LIMITS[name]))
        return [{"tool": "upms_search", "args": args, **sizes}]
    if max_content == 0 or max_content is not None and max_content < memory:
        return [{"tool": "upms_search", "args": args, **sizes}]
    return []


def _memory_result(plan, request, outcome, snapshot, watermarks, release_id, detail, exact, props, items, total,
                   events, cont, absent, requested, answered, window_items):
    skipped_spans = outcome.skipped_exact_spans + sum(
        s["spans"] or 0 for s in outcome.skipped
        if s["route"] not in ("ranking statistics", "similarity")
        and s["part"] not in ("E1", "E2", "E1 segment", "E2 segment", "E1 delta", "E2 delta", "spans"))
    own = [s for s in outcome.skipped if s["route"] != "unexplored"]      # the search's own parts
    # The exact-total mark also covers non-span gaps such as coordination records.
    evaluated = ({"value": None, "unit": "span", "status": "unknown"} if outcome.carried_unknown else
                 _n(max(0, outcome.population - skipped_spans), "span", "exact" if not own else "lower_bound"))
    # A payload can become unavailable while assembling excerpts after exact matching.
    unavailable_sources = {item["revision_ref"] for item in items
                           if item["exact_facts"]["source_integrity"] == "unavailable"}
    partial_availability = (
        outcome.cursor is not None or outcome.generation_stopped or "work_budget" in events
        or outcome.similarity.get("status") == "unevaluated"
        or len(items) < window_items
        or any(s["reason"] == "atom_not_representable" for s in outcome.skipped)
    )
    not_evaluated = {"value": None, "unit": None, "status": "not_evaluated"}
    return {
        "operation": "search", "query_id": plan.plan_id, "intent": request.intent,
        "consequence_class": request.consequence_class, "plan_ref": plan.plan_id,
        "effective_scope": sorted(outcome.scopes), "time_constraints": request.filters.get("time"),
        "snapshot_position": snapshot, "index_watermarks": watermarks, "projection_versions": outcome.versions,
        "barrier_epoch": None, "vocabulary_version": None, "lineage_exclusions_applied": [],
        "release_record_ref": release_id, "detail": detail,
        "plan": {"semantic_text": request.semantic_text, "alternatives": list(request.alternatives),
                 "resolved": plan.compiled.resolved, "unresolved": plan.compiled.unresolved,
                 "interpretation": "every unresolved word of a phrasing must occur in one span",
                 "routes": [{"member": m.name, "group": m.group} for m in plan.compiled.members]
                 + [{"member": "similarity", "group": "similarity", "k": K}],
                 "admission": plan.fields.get("admission"), "escalation": plan.fields.get("escalation"),
                 "answered_before": answered,
                 **({"timing": {**outcome.segment_timing,
                                "segment_decryption_ms": round(outcome.segment_timing["segment_decryption_ms"], 3)}}
                    if outcome.segment_timing["segments_decrypted_on_demand"] else {})},
        "groups": {"exact": [h.revision for h in exact], "similarity_only": [p.ref for p in props]},
        "items": items,
        "absence": ABSENCE if absent else None,
        "coverage": {
            "capture": {"capture_extent": {"routes": CAPTURE_ROUTES}, "known_gaps": outcome.capture_gaps},
            "execution": {"population": _n(outcome.population, "span"),
                          "coordination_records": _n(outcome.population_records, "record",
                                                     "exact" if outcome.records_complete else "lower_bound"),
                          "evaluated": evaluated,
                          "skipped": outcome.skipped, "reason": events[0] if events else None, "events": events,
                          "refines_plan": plan.fields.get("refines_plan"),
                          "unexplored": ({k: v for k, v in outcome.unexplored.items() if k != "skipped"}
                                         if outcome.unexplored is not None else None),
                          "total": total, "returned": _n(len(exact), "item"), "continuation": cont is not None,
                          "similarity": {**outcome.similarity, "proposals": len(props)}},
            "processing": {"by_version": [{"kind": k, "version": v} for k, v in outcome.versions.items()],
                           "unprocessed": {**outcome.waiting, "n_gram_only_spans": outcome.degraded},
                           "und_share": outcome.und_share,
                           "confidence_range": outcome.confidence_range,
                           "cross_language_note": _cross_language_note(plan, items)},
            # Quantities this execution did not establish are reported as not evaluated, never as zero.
            "availability": {"unavailable_bytes": not_evaluated, "deletion_markers": not_evaluated,
                             "private_source_endpoints": not_evaluated,
                             "unavailable_parts": _n(outcome.unavailable_parts + len(unavailable_sources), "part",
                                                     "lower_bound" if partial_availability else "exact"),
                             "unavailable_coordination_records": _n(outcome.unavailable_records, "record")},
            "interpretation": {"interpretation_only_matches": _n(outcome.rendering_only, "item"),
                               "ambiguous_sources": not_evaluated},
            "answer_support": {"assessed": 0, "unassessed": len(exact)},
            "archive_included": False,
            "impact_pending": {"status": "not_evaluated"},
            "objection_coverage": None,
            "scope_note": SCOPE_NOTE,
        },
        "authorized_conflict_or_pending_correction_refs": sorted(
            {conflict["revision_id"] for item in items for conflict in item.get("conflicts", ())}),
        "budget": {"requested_tokens": requested, "internal_tokens": _n(outcome.internal_tokens, "embedding_token"),
                   "omissions": [e for e in events if e in ("content_cut", "candidate_cap", "work_budget")]},
        "continuation_token": cont,
    }


CROSS_LANGUAGE_NOTE = "Across languages: shared terms or alternatives are exact; similarity gives proposals."


def _cross_language_note(plan, items):
    if items and (plan.compiled.members or any("proposal_ref" in item for item in items)):
        return CROSS_LANGUAGE_NOTE
    return None


def _waiting_line(waiting, absent):
    parts = []
    for kind in ("indexing", "embedding"):
        summary = waiting[kind]
        total, age, status = summary["total"], summary["oldest_seconds"], summary["status"]
        amount = "unknown" if total is None else f"{total} spans"
        if status == "lower_bound":
            amount = "at least " + amount
        parts.append(f"{kind}: {amount}" + (f", oldest {age} s" if age is not None else ""))
    if all(waiting[kind]["total"] == 0 and waiting[kind]["status"] == "exact"
           for kind in ("indexing", "embedding")) and not any("reason" in s for s in waiting["scopes"]):
        return None
    if any(waiting[kind]["status"] != "exact" for kind in ("indexing", "embedding")):
        parts.append("age and names omit scopes with unknown counts")
    parts.extend(f"{s['scope']}: {s['reason']}" for s in waiting["scopes"] if "reason" in s)
    embedded = waiting["embedding"]
    if absent and embedded["spans"]:
        names = ", ".join(f"{ref} span {number}" for ref, number in embedded["spans"])
        lower = "at least " if embedded["status"] == "lower_bound" else ""
        parts.append(f"embedding names ({embedded['named']} of {lower}{embedded['total']}): {names}")
    return "Waiting spans — " + "; ".join(parts) + "."


def _rendering(plan, request, outcome, exact, props, items, total, events, absent):
    lines = [DATA_NOTICE,
             f"[search plan {plan.plan_id}; class {request.consequence_class}; {len(exact)} exact items of "
             f"{total['value']} ({total['status']}); {len(props)} similarity proposals, not exact matches;"
             f" every unresolved word of a phrasing must occur in one span]"]
    if request.semantic_text is not None or request.alternatives:
        lines.append(f"[searched also: semantic_text {request.semantic_text!r}; alternatives "
                     f"{list(request.alternatives)!r}]")
    by_ref = {item.get("revision_ref"): item for item in items if "proposal_ref" not in item}
    for hit in exact:
        item = by_ref[hit.revision]
        routes = sorted({m["route"] for m in item["exact_facts"]["route_matches"]})
        where = (f"span {item['selected_span']['span'][1]}" if item["selected_span"] is not None
                 else f"{item['modality']} {item['act_state']}")
        origin = item["selected_span"]["span"][0] if item["selected_span"] is not None else hit.revision
        lines.append(f"[record {origin} {where}; source classes {','.join(item['source_classes'])};"
                     f" {item['attribution']['channel']} by {item['attribution']['witness']}; via {item['via']};"
                     f" matched {','.join(routes)}; support unassessed"
                     + (f"; {item['modality']} {item['act_state']}" if item["modality"] and item["selected_span"] else "")
                     + (f"; status {item['correction_or_deletion_status']}" if item["correction_or_deletion_status"]
                        else "") + "]")
        for conflict in item.get("conflicts", ()):
            lines.append(f"Conflict ({conflict['reason']}): {conflict['revision_id']} by {conflict['author']}.")
        if item.get("conflicts_omitted"):
            lines.append(f"Additional conflicts: {item['conflicts_omitted']}.")
        if "decision" in item:
            decision = item["decision"]
            lines.append(f"Decision status: {decision['status']}."
                         + (" " + "; ".join(decision["labels"]) if decision["labels"] else ""))
        if "original_excerpt" in item:
            lines.append("Original: " + (item["original_excerpt"] or "(source unavailable)"))
            lines.append("Rendering: " + (item["excerpt"] or "(source unavailable)"))
        else:
            lines.append(item["excerpt"] if item["excerpt"] is not None else "(source unavailable)")
    for proposal, item in zip(props, [i for i in items if "proposal_ref" in i]):
        spans = ",".join(str(s[0]) for s in item["spans"])
        lines.append(f"[similarity proposal {proposal.ref}: record {item['revision_ref']} chunk {item['chunk']}"
                     f" spans {spans}; source classes {','.join(item['source_classes'])};"
                     f" {item['attribution']['channel']} by {item['attribution']['witness']};"
                     " not an exact match; support unassessed"
                     + ("; interpretation, unconfirmed" if item["interpretation"] else "") + "]")
        if "original_excerpt" in item:
            lines.append("Original: " + (item["original_excerpt"] or "(source unavailable)"))
            lines.append("Rendering: " + (item["excerpt"] or "(source unavailable)"))
        else:
            lines.append(item["excerpt"] if item["excerpt"] is not None else "(source unavailable)")
    if absent:
        lines.append(ABSENCE)
    language_note = _cross_language_note(plan, items)
    if language_note is not None:
        lines.append(language_note)
    if (waiting := _waiting_line(outcome.waiting, absent)) is not None:
        lines.append(waiting)
    def skipped_text(row):
        scope = f" in {row['scope']}" if row["scope"] else ""
        count = row.get("parts")
        amounts = []
        if count is not None:
            amounts.append(f"{count} {'part' if count == 1 else 'parts'}")
            if row["spans"] is not None:
                spans = row["spans"]
                amounts.append(f"{spans} {'span' if spans == 1 else 'spans'}")
        suffix = f" ({', '.join(amounts)})" if amounts else ""
        return f"{row['route']} {row['part']}{scope}: {row['reason']}{suffix}"

    skipped = "; ".join(map(skipped_text, outcome.skipped)) or "none"
    lines.append(f"[execution: {total['status']}; events: {','.join(events) or 'none'}; skipped: {skipped};"
                 f" capture gaps: {'; '.join(outcome.capture_gaps)}; {SCOPE_NOTE}]")
    left = outcome.unexplored
    if left is not None and (left["cells_total"] or left["status"] != "complete"):
        # What the narrowing did not pursue is a limitation the agent reads in text (F-49, F-54), with
        # its sizes by scope and kind, bounded whatever the number of cells (F-11B-R2-01).
        parts = "; ".join(f"{u['scope']} {u['kind'] or 'unknown kind'} {u['size']['value']} ({u['size']['status']})"
                          for u in left["by_scope_kind"])
        lines.append(f"[unexplored after narrowing plan {plan.fields.get('refines_plan')}: {left['cells_total']}"
                     f" cell(s), counts {left['status']}; by scope and kind: {parts or 'none'}]")
    return "\n".join(lines)
