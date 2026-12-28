"""Exact joint reachability (§6.4, D2 §10.1)."""
from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import combinations, product
from math import isfinite
from typing import Protocol

from .records import digest, stratified, unique_index

SIZE_COMPONENTS = ("returned_context", "internal_tokens", "structure")


@dataclass(frozen=True)
class Cost:
    returned_context: int = 0
    internal_tokens: int = 0
    structure: int = 0

    def __post_init__(self):
        if any(type(getattr(self, name)) is not int or getattr(self, name) < 0
               for name in SIZE_COMPONENTS):
            raise ValueError("cost components must be nonnegative integers")

    def __add__(self, other):
        return Cost(*(getattr(self, key) + getattr(other, key) for key in SIZE_COMPONENTS))

    def exceeds(self, limit):
        return [key for key in SIZE_COMPONENTS if getattr(self, key) > getattr(limit, key)]


@dataclass(frozen=True)
class Part:
    name: str
    bundles: tuple[frozenset[str], ...]
    answer_cost_floor: Cost = Cost()

    def __post_init__(self):
        if self.answer_cost_floor.returned_context or self.answer_cost_floor.structure:
            raise ValueError("answer prose does not consume returned context or structure")


@dataclass(frozen=True)
class Budget:
    size: Cost
    engine_seconds: float
    task_context: int | None = None

    def __post_init__(self):
        if not isfinite(self.engine_seconds) or self.engine_seconds < 0:
            raise ValueError("invalid engine budget")
        if self.task_context is not None and (type(self.task_context) is not int or self.task_context < 0):
            raise ValueError("invalid task context budget")


class WitnessRunner(Protocol):
    identity: str

    def alternatives(self, parts, bundles):
        """Yield other named constructions after the exact-identifier construction."""

    def run(self, construction, parts, bundles, budget):
        """Execute the product and return the adjudicated neutral witness record.

        Required fields: outcome (completed or a failure code), settled (list of
        independently checked grounded part names), released_spans, engine_seconds,
        size (Cost fields), and execution_digest. Supply one record per construction.
        """


def _bundle_identities(bundles):
    if len(set(map(frozenset, bundles))) != len(bundles):
        raise ValueError("duplicate evidence bundle")


def inventory(parts, eligible_spans, *, planted_bundles, judge):
    """Derive a retained bundle inventory from planted references or exhaustive eligible spans.

    planted_bundles maps part names to their sufficient alternatives. An explicit
    empty list denotes absence. The caller resolves generated coordinates against
    the eligible corpus and supplies any additional eligible evidence for that key.
    For a nonplanted part, judge(part, fragments) returns a record with qualified
    human judgment and a boolean sufficient. Examine every nonempty bundle.
    """
    if len(set(parts)) != len(parts) or not set(planted_bundles) <= set(parts):
        raise ValueError("invalid reference part inventory")
    result, checked = {}, []
    for part in parts:
        if part in planted_bundles:
            bundles = planted_bundles[part]
            _bundle_identities(bundles)
            if any(not set(bundle) <= eligible_spans.keys() for bundle in bundles):
                raise ValueError("a planted bundle uses ineligible evidence")
            result[part] = [sorted(set(bundle)) for bundle in bundles]
            continue
        sufficient = []
        for size in range(1, len(eligible_spans) + 1):
            for names in combinations(sorted(eligible_spans), size):
                assessment = judge(part, {name: eligible_spans[name] for name in names})
                if not assessment.get("adjudicator") or type(assessment.get("sufficient")) is not bool:
                    raise ValueError("bundle review is incomplete")
                checked.append({"part": part, "bundle": names, "assessment": assessment})
                if assessment["sufficient"]:
                    sufficient.append(list(names))
        result[part] = sufficient
    return {"bundles": result, "assessments": checked,
            "eligible_digest": digest(eligible_spans), "planted_digest": digest(planted_bundles)}


def bound_span_costs(span_text, *, tokenizer_path, internal_floors, structure_floors,
                     returned_context_floors=None):
    """Default to zero context floor unless a certified union model is bound."""
    from upms.refsize import ReferenceTokens

    tokenizer = ReferenceTokens(tokenizer_path)
    costs = {}
    if returned_context_floors is not None and any(returned_context_floors.values()):
        raise ValueError("use a certified union of record ranges for a nonzero context floor")
    for name in span_text:
        costs[name] = Cost(0, internal_floors[name], structure_floors[name])
    return costs, tokenizer.identity


class ContextFloor:
    """Certified union floor including cheaper full-record and bridged renderings.

    The whole-record clamp covers that particular alternative. The certificate
    must justify the remaining margin for every admissible rendering, including
    partial bridges, surrounding text, and concatenation across record boundaries.
    Without that proof callers must use the default zero context floor.
    """

    def __init__(self, span_text, *, tokenizer_path, records, ranges, margin, certificate):
        from upms.refsize import ReferenceTokens

        if (type(margin) is not int or margin < 0 or set(ranges) != set(span_text)
                or not isinstance(certificate, dict) or certificate.get("covers_all_releases") is not True
                or not isinstance(certificate.get("evidence"), str) or not certificate["evidence"].strip()):
            raise ValueError("missing context floor certification")
        self.tokenizer = ReferenceTokens(tokenizer_path)
        self.records = {name: text.encode() for name, text in records.items()}
        self.full_record_tokens = {name: self.tokenizer.count(text) for name, text in records.items()}
        self.ranges = ranges
        self.margin = margin
        self.certificate = certificate
        self.max_floor = sum(map(len, self.records.values()))
        for name, (record, start, end) in ranges.items():
            original = self.records[record]
            if not 0 <= start < end <= len(original) or original[start:end].decode() != span_text[name]:
                raise ValueError("span does not match its certified record range")

    def __call__(self, spans):
        grouped = {}
        for name in spans:
            record, start, end = self.ranges[name]
            grouped.setdefault(record, []).append((start, end))
        total = 0
        for record, ranges in grouped.items():
            merged = []
            for start, end in sorted(ranges):
                if merged and start <= merged[-1][1]:
                    merged[-1][1] = max(end, merged[-1][1])
                else:
                    merged.append([start, end])
            separate = sum(self.tokenizer.count(self.records[record][start:end].decode()) for start, end in merged)
            total += min(separate, self.full_record_tokens[record])
        return max(0, total - self.margin)


def _cost(parts, choices, span_costs, context_floor=None):
    union = frozenset().union(*choices)
    assessment = sum(part.answer_cost_floor.internal_tokens for part in parts)
    cost = Cost(internal_tokens=assessment) + sum((span_costs[span] for span in union), Cost())
    return replace(cost, returned_context=context_floor(union)) if context_floor is not None else cost


def _fits(cost, limit, task_context):
    return (not cost.exceeds(limit) and
            (task_context is None or cost.returned_context + cost.structure <= task_context))


def _exhaustive(parts, span_costs, limit, target, task_context=None, context_floor=None):
    for selected in combinations(parts, target):
        for choices in product(*(part.bundles for part in selected)):
            if _fits(_cost(selected, choices, span_costs, context_floor), limit, task_context):
                yield selected, choices


def integer_candidates(parts, span_costs, limit, target, task_context=None, context_floor=None):
    """Exact binary program by branch and bound, conditioned on objective >= target.

    x[i,b] chooses bundle b for part i, with sum_b x[i,b] <= 1.
    y[s] is 1 iff some selected bundle contains span s. The constraints are
    x[i,b] <= y[s] for s in b and y[s] <= sum_{i,b containing s} x[i,b].
    Additive budgets use sum_s cost[s] y[s] plus certified assessment tokens.
    With a certified joint context model, C is a function of the selected y.
    The objective is sum x. Descending exact cardinalities yield its optimum first.
    At a branch, y is forced by the union. Nonnegative costs and the remaining
    selectable parts give valid bounds on extensions without a solver dependency.
    """
    remaining = [0] * (len(parts) + 1)
    for index in range(len(parts) - 1, -1, -1):
        remaining[index] = remaining[index + 1] + bool(parts[index].bundles)

    def visit(index, selected, choices, active_spans, cost):
        if not _fits(cost, limit, task_context) or len(selected) + remaining[index] < target:
            return
        if len(selected) == target:
            # BPE merges may reduce counts on extensions. Joint context is
            # therefore checked on complete assignments, never at partial nodes.
            resolved = replace(cost, returned_context=context_floor(active_spans)) if context_floor else cost
            if _fits(resolved, limit, task_context):
                yield selected, choices
            return
        part = parts[index]
        for bundle in part.bundles:
            added = sum((span_costs[span] for span in bundle - active_spans), Cost())
            yield from visit(index + 1, (*selected, part), (*choices, bundle),
                             active_spans | bundle, cost + part.answer_cost_floor + added)
        yield from visit(index + 1, selected, choices, active_spans, cost)

    yield from visit(0, (), (), frozenset(), Cost())


def _verified(observed, names, spans, budget):
    if not isinstance(observed["execution_digest"], str) or not observed["execution_digest"]:
        raise ValueError("a witness attempt needs a product execution record")
    if observed["outcome"] != "completed":
        return False
    time = observed["engine_seconds"]
    task_fits = budget.task_context is None or (
        type(observed["task_context"]) is int and 0 <= observed["task_context"] <= budget.task_context)
    return (task_fits and isfinite(time) and 0 <= time <= budget.engine_seconds
            and len(observed["settled"]) == len(names)
            and set(observed["settled"]) == set(names)
            and set(observed["released_spans"]).issuperset(spans)
            and not Cost(**observed["size"]).exceeds(budget.size))


def adjudicate(parts, span_costs, budget, runner: WitnessRunner, *,
               bundle_inventory_complete, floor_provenance, tokenizer_identity,
               context_floor=None, attempt_sink=None):
    """Require a product witness and a proof excluding larger subsets.

    Floors must hold for every construction. Use zero when a lower bound is
    unavailable, especially for internal tokens or structure. Engine time and
    measured overages disqualify a construction but never prove infeasibility.
    """
    if not floor_provenance or not tokenizer_identity or type(bundle_inventory_complete) is not bool:
        raise ValueError("missing reference evidence")
    if len({part.name for part in parts}) != len(parts):
        raise ValueError("duplicate part name")
    for part in parts:
        _bundle_identities(part.bundles)
    if any(span not in span_costs for part in parts for bundle in part.bundles for span in bundle):
        raise ValueError("bundle contains an uncosted span")
    if context_floor is not None and any(cost.returned_context for cost in span_costs.values()):
        raise ValueError("a joint context model requires zero additive context floors")
    if any(part.answer_cost_floor.internal_tokens for part in parts) and not floor_provenance.get("assessment"):
        raise ValueError("an internal per-part floor needs certified assessment provenance")
    method = _exhaustive if len(parts) <= 6 else integer_candidates
    attempt_rows, search = [], []
    best_witness = None
    unresolved_larger = False
    for target in range(len(parts), -1, -1):
        row = {"cardinality": target, "candidates_tried": 0, "status": "no_candidate"}
        search.append(row)
        for selected, bundles in method(parts, span_costs, budget.size, target, budget.task_context, context_floor):
            row["candidates_tried"] += 1
            names = tuple(part.name for part in selected)
            union = frozenset().union(*bundles)
            bundle_ids = tuple(tuple(sorted(bundle)) for bundle in bundles)

            floor = vars(_cost(selected, bundles, span_costs, context_floor))
            for attempt in _witnesses(runner, names, bundle_ids, union, budget, floor, attempt_rows, attempt_sink):
                if attempt["witness"]:
                    best_witness = len(attempt_rows) - 1
                    row["status"] = "witness"
                    break
            if best_witness is not None:
                break
            row["status"] = "constructions_failed"
        if row["status"] == "witness":
            break
        if row["candidates_tried"]:
            unresolved_larger = True
        else:
            available = sum(bool(part.bundles) for part in parts)
            if target > available:
                row["status"] = "eligible_answer_missing" if bundle_inventory_complete else "inventory_incomplete"
                row["parts_without_bundles"] = [part.name for part in parts if not part.bundles]
            else:
                # Can be jointly infeasible even when relaxing any single cap is insufficient.
                row["status"] = "joint_size_infeasible" if bundle_inventory_complete else "inventory_incomplete"
                row["limits"] = vars(budget.size)
                uncapped = {key: sum(getattr(cost, key) for cost in span_costs.values())
                            + sum(getattr(part.answer_cost_floor, key) for part in parts)
                            for key in SIZE_COMPONENTS}
                if context_floor is not None:
                    uncapped["returned_context"] = context_floor.max_floor
                single_limits = {name: (Cost(**{**uncapped, name: getattr(budget.size, name)}), None)
                                 for name in SIZE_COMPONENTS}
                if budget.task_context is not None:
                    single_limits["task_context_C_plus_G"] = (Cost(**uncapped), budget.task_context)
                row["individually_infeasible"] = [
                    name for name, (cap, task) in single_limits.items()
                    if next(method(parts, span_costs, cap, target, task, context_floor), None) is None]
    lower = len(attempt_rows[best_witness]["parts"]) if best_witness is not None else 0
    known = best_witness is not None and (lower == len(parts) or
                                         bundle_inventory_complete and not unresolved_larger)
    return {"kstar": lower if known else "unknown", "lower_bound": lower,
            "lower_bound_basis": "product_witness" if best_witness is not None else "nonnegative_cardinality",
            "witness_attempt": best_witness, "search": search, "attempts": attempt_rows,
            "method": "exhaustive" if method is _exhaustive else "integer_branch_and_bound",
            "budget": {"engine_seconds": budget.engine_seconds, "size": vars(budget.size),
                       "task_context": budget.task_context},
            "parts": [{"name": part.name, "bundles": [sorted(bundle) for bundle in part.bundles],
                       "answer_cost_floor": vars(part.answer_cost_floor)} for part in parts],
            "span_costs": {key: vars(value) for key, value in span_costs.items()},
            "bundle_inventory_complete": bundle_inventory_complete,
            "floor_provenance": floor_provenance, "tokenizer": tokenizer_identity,
            "context_certificate": context_floor.certificate if context_floor is not None else None,
            "product_adapter": runner.identity}


def _witnesses(runner, names, bundle_ids, union, budget, floor, attempts, sink):
    def constructions():
        yield {"kind": "exact_identifiers", "identifiers": sorted(union)}
        yield from runner.alternatives(names, bundle_ids)

    iterator = iter(constructions())
    seen = set()
    while True:
        actual = None
        iteration_error = None
        try:
            construction = next(iterator)
            identity = digest(construction)
        except StopIteration:
            return
        except Exception as error:
            construction = {"kind": "alternatives_error"}
            iteration_error = error
        started = {"parts": names, "bundles": bundle_ids, "construction": construction,
                   "joint_floor": floor}
        number = len(attempts)
        if sink is not None:
            sink(number, "started", started)
        try:
            if iteration_error is not None:
                raise iteration_error
            if identity in seen:
                actual = {"outcome": "duplicate_construction", "execution_digest": None}
                verified = False
            else:
                seen.add(identity)
                actual = runner.run(construction, names, bundle_ids, budget)
                digest(actual)
                verified = _verified(actual, names, union, budget)
        except Exception as error:
            try:
                digest(actual)
            except Exception:
                actual = None
            actual = {"outcome": "invalid_or_failed_construction", "error_type": type(error).__name__,
                      "execution_digest": None, "returned_record": actual}
            verified = False
        attempt = {**started, "product": actual, "witness": verified}
        if sink is not None:
            sink(number, "finished", attempt)
        attempts.append(attempt)
        yield attempt
        if iteration_error is not None:
            return


def second_sample(rows, *, seed):
    unique_index(rows, lambda row: row.get("request"), "kstar request")
    return stratified(rows, ("language", "class"), fraction=0.2, seed=seed)


def disagreement(rows, *, sample):
    from .reports import adjudication

    expected = unique_index(sample["items"], lambda row: row.get("request"), "sampled kstar request")
    reviews = unique_index(rows, lambda row: row.get("request"), "kstar review")
    if expected.keys() != reviews.keys():
        raise ValueError("kstar reviews differ from the sampled requests")
    assessed = [adjudication(reviews[request], values=None) for request in expected]
    if any(row["first"]["value"] != expected[row["request"]]["kstar"] for row in assessed):
        raise ValueError("kstar review differs from the sampled first judgment")
    disagreements = sum(row["disagreed"] for row in assessed)
    return {"items": assessed, "disagreements": disagreements, "denominator": len(rows), "sample_digest": digest(sample),
            "rate": disagreements / len(rows) if rows else None, "input_digest": digest(rows)}
