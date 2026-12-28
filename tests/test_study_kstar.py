"""Exact integer search and witness validation (Evidence §6.4, D2 §10.1)."""
from itertools import product
import os
from pathlib import Path
import random
import unittest

from tools.study.kstar import (Budget, ContextFloor, Cost, Part, adjudicate, bound_span_costs,
                               disagreement, integer_candidates, inventory, second_sample)
from tools.study.records import digest


class FixtureProduct:
    identity = "fixture-product/1"

    def __init__(self, compute):
        self.compute = compute
        self.calls = []

    def alternatives(self, parts, bundles):
        yield {"kind": "broad"}

    def run(self, construction, parts, bundles, budget):
        self.calls.append(construction["kind"])
        time, costs, grounded = self.compute(construction, parts, bundles)
        return {"outcome": "completed", "settled": list(parts) if grounded else [],
                "released_spans": sorted(set().union(*bundles)), "engine_seconds": time,
                "size": vars(costs), "task_context": costs.returned_context + costs.structure,
                "execution_digest": digest([construction, list(parts), bundles])}


def run(parts, costs, compute, *, limit=Cost(107, 1000, 1000), complete=True, task=None, **kwargs):
    product_adapter = FixtureProduct(compute)
    result = adjudicate(parts, costs, Budget(limit, 1, task), product_adapter,
                        bundle_inventory_complete=complete, floor_provenance={"fixture": "fixed"},
                        tokenizer_identity="fixture", **kwargs)
    return result, product_adapter.calls


def part(name, *bundles):
    return Part(str(name), tuple(frozenset(bundle) for bundle in bundles))


class KStarCases(unittest.TestCase):
    def test_6_4_inventory_checks_nonplanted_joint_bundles(self):
        def judge(name, spans):
            return {"adjudicator": "fixture", "sufficient": set(spans) >= {"a", "b"}}

        results = inventory(["joint", "absent", "planted"], {"a": 1, "b": 2, "c": 3},
                            planted_bundles={"absent": [], "planted": [["c"]]}, judge=judge)
        self.assertEqual(len(results["assessments"]), 7)
        self.assertEqual(results["bundles"], {"joint": [["a", "b"], ["a", "b", "c"]],
                                              "absent": [], "planted": [["c"]]})

    def test_6_4_repeated_bundle_and_construction_cannot_add_a_retry(self):
        with self.assertRaisesRegex(ValueError, "duplicate evidence bundle"):
            run([part("a", "xy", "yx")], {"x": Cost(), "y": Cost()}, lambda *_: (0, Cost(), True))
        with self.assertRaisesRegex(ValueError, "duplicate evidence bundle"):
            inventory(["a"], {"x": "x", "y": "y"}, planted_bundles={"a": [["x", "y"], ["y", "x"]]}, judge=None)

        class Repeated(FixtureProduct):
            def alternatives(self, parts, bundles):
                yield {"identifiers": sorted(set().union(*bundles)), "kind": "exact_identifiers"}
                yield {"kind": "broad"}

        runner = Repeated(lambda construction, *_: (0, Cost(), construction["kind"] == "broad"))
        result = adjudicate([part("a", "x")], {"x": Cost()}, Budget(Cost(), 1), runner,
                            bundle_inventory_complete=True, floor_provenance={"fixture": True},
                            tokenizer_identity="fixture")
        self.assertEqual(runner.calls, ["exact_identifiers", "broad"])
        self.assertEqual(result["attempts"][1]["product"]["outcome"], "duplicate_construction")
        self.assertEqual(result["kstar"], 1)

    def test_6_4_seven_parts_share_100_token_fragment(self):
        parts = [part(i, "x") for i in range(7)]
        for cap in (100, 107):
            result, _ = run(parts, {"x": Cost(100)}, lambda *_: (0.1, Cost(100), True), limit=Cost(cap, 1, 1))
            self.assertEqual(result["method"], "integer_branch_and_bound")
            self.assertEqual(result["kstar"], 7)
            self.assertEqual(result["attempts"][0]["joint_floor"]["returned_context"], 100)

    def test_6_4_prose_cannot_charge_context_or_structure(self):
        for floor in (Cost(returned_context=1), Cost(structure=1)):
            with self.assertRaises(ValueError):
                Part("a", (frozenset("x"),), floor)
        assessed = Part("a", (frozenset("x"),), Cost(internal_tokens=1))
        with self.assertRaises(ValueError):
            run([assessed], {"x": Cost(100)}, lambda *_: (0.1, Cost(100), True))

    def test_6_4_alternative_bundle_costs(self):
        parts = [part("a", "x", "y"), part("b", "y")]
        def compute(_construction, _parts, bundles):
            return 0.1, Cost(50 if bundles == (("y",), ("y",)) else 110), True

        result, _ = run(parts, {"x": Cost(110), "y": Cost(50)}, compute)
        self.assertEqual(result["method"], "exhaustive")
        self.assertEqual(result["kstar"], 2)
        self.assertEqual(result["attempts"][0]["bundles"], (("y",), ("y",)))

    def test_6_4_fast_exact_before_slow_broad(self):
        def compute(construction, *_):
            return (0.1 if construction["kind"] == "exact_identifiers" else 1.01), Cost(50), True

        result, calls = run([part("a", "x")], {"x": Cost(50)}, compute)
        self.assertEqual(result["kstar"], 1)
        self.assertEqual(calls, ["exact_identifiers"])

    def test_6_4_failed_larger_witness_is_unknown(self):
        def compute(_, parts, _bundles):
            return (1.1 if len(parts) > 1 else 0.5), Cost(len(parts)), True

        result, calls = run([part("a", "x"), part("b", "y")], {"x": Cost(1), "y": Cost(1)}, compute)
        self.assertEqual(result["kstar"], "unknown")
        self.assertEqual(result["lower_bound"], 1)
        self.assertEqual(calls, ["exact_identifiers", "broad", "exact_identifiers"])
        self.assertEqual(result["search"][0]["status"], "constructions_failed")

    def test_6_4_incomplete_inventory_cannot_prove_infeasibility(self):
        result, _ = run([part("a", "x"), part("b")], {"x": Cost(1)},
                        lambda *_: (0.1, Cost(1), True), complete=False)
        self.assertEqual(result["kstar"], "unknown")
        self.assertEqual(result["lower_bound"], 1)
        self.assertEqual(result["search"][0]["status"], "inventory_incomplete")

    def test_6_4_bundle_infeasibility_and_no_answer_can_prove_maximum(self):
        result, _ = run([part("a", "x"), part("b", "y"), part("c")], {"x": Cost(70), "y": Cost(70)},
                        lambda *_: (0.1, Cost(70), True))
        self.assertEqual(result["kstar"], 1)
        self.assertEqual(result["search"][0]["status"], "eligible_answer_missing")
        self.assertEqual(result["search"][1]["individually_infeasible"], ["returned_context"])

    def test_6_4_joint_structure_charge(self):
        def compute(_, names, _bundles):
            return 0.1, Cost(40 * len(names), 0, 20 * len(names)), True
        result, _ = run([part("a", "x"), part("b", "y")],
                        {"x": Cost(40, 0, 20), "y": Cost(40, 0, 20)}, compute, task=100)
        self.assertEqual(result["kstar"], 1)
        self.assertEqual(result["search"][0]["individually_infeasible"], ["task_context_C_plus_G"])

    def test_6_4_grounded_witness_required(self):
        result, _ = run([part("a", "x")], {"x": Cost(1)}, lambda *_: (0.1, Cost(1), False))
        self.assertEqual(result["kstar"], "unknown")
        self.assertFalse(result["attempts"][0]["witness"])
        self.assertEqual(result["lower_bound"], 0)

    def test_6_4_no_product_witness_retains_only_trivial_lower_bound(self):
        result, _ = run([part("a", "x")], {"x": Cost(1)}, lambda *_: (2.0, Cost(1), True))
        self.assertEqual(result["kstar"], "unknown")
        self.assertEqual(result["lower_bound"], 0)
        self.assertIsNone(result["witness_attempt"])
        self.assertEqual(result["lower_bound_basis"], "nonnegative_cardinality")

    def test_6_4_measured_token_budget_rejects_floor_feasible_witness(self):
        result, _ = run([part("a", "x")], {"x": Cost(1)},
                        lambda _, parts, bundles: (0.1, Cost(1, 1001 if parts else 0), True))
        self.assertEqual(result["kstar"], "unknown")
        self.assertFalse(result["attempts"][0]["witness"])

    def test_6_4_all_integer_candidates_against_independent_enumeration(self):
        randomizer = random.Random(527903)
        for _ in range(180):
            costs = {str(i): Cost(*(randomizer.randrange(5) for _ in range(3))) for i in range(7)}
            parts = [Part(str(i), tuple(frozenset(randomizer.sample(list(costs), randomizer.randrange(4)))
                                        for _ in range(randomizer.randrange(3))), Cost(0, 1))
                     for i in range(randomizer.randrange(1, 9))]
            limit = Cost(*(randomizer.randint(2, 12) for _ in range(3)))
            task = randomizer.randint(3, 20)
            expected = set()
            for candidate in product(*[((None, *p.bundles)) for p in parts]):
                chosen = tuple((p.name, tuple(sorted(bundle))) for p, bundle in zip(parts, candidate)
                               if bundle is not None)
                spans = set(s for bundle in candidate if bundle is not None for s in bundle)
                c = sum(costs[s].returned_context for s in spans)
                t = sum(costs[s].internal_tokens for s in spans) + len(chosen)
                g = sum(costs[s].structure for s in spans)
                if c <= limit.returned_context and t <= limit.internal_tokens and g <= limit.structure and c + g <= task:
                    expected.add(chosen)
            actual = {tuple((p.name, tuple(sorted(b))) for p, b in zip(selected, bundles))
                      for target in range(len(parts) + 1)
                      for selected, bundles in integer_candidates(parts, costs, limit, target, task)}
            self.assertTrue(expected == actual)

    def test_6_4_profile_tokenizer_identity_and_exact_counts(self):
        tokenizer = Path(os.environ["UPMS_TOKENIZER_DIR"]) / "tokenizer" / "o200k_base.tiktoken"
        costs, identity = bound_span_costs({"a": "An answer.", "b": "中文测试"}, tokenizer_path=tokenizer,
                                           internal_floors={"a": 0, "b": 1}, structure_floors={"a": 1, "b": 0})
        self.assertTrue(identity.startswith("o200k_base/tiktoken-0.14.0/"))
        self.assertEqual(costs, {"a": Cost(0, 0, 1), "b": Cost(0, 1, 0)})
        floor = ContextFloor({"a": "An answer.", "b": "中文测试"}, tokenizer_path=tokenizer,
                             records={"one": "An answer.", "two": "中文测试"},
                             ranges={"a": ("one", 0, 10), "b": ("two", 0, 12)},
                             margin=1, certificate={"covers_all_releases": True, "evidence": "bounded fixture layouts"})
        self.assertEqual(floor({"a", "b"}), 4)

    def test_6_4_overlapping_and_adjacent_ranges_do_not_overcharge(self):
        from upms.refsize import ReferenceTokens

        path = Path(os.environ["UPMS_TOKENIZER_DIR"]) / "tokenizer" / "o200k_base.tiktoken"
        tokenizer = ReferenceTokens(path)
        left, right = "The deployment job.\n", "\n- Keep the report."
        text = left + right
        cap = tokenizer.count(text)
        self.assertGreater(tokenizer.count(left) + tokenizer.count(right), cap)
        spans = {"left": left, "right": right, "all": text}
        layout = ContextFloor(spans, tokenizer_path=path,
                              records={"r": text + " Unrelated material follows this source."},
                              ranges={"left": ("r", 0, len(left)), "right": ("r", len(left), len(text)),
                                      "all": ("r", 0, len(text))}, margin=0, certificate={"covers_all_releases": True, "evidence": "bounded fixture layouts"})
        self.assertEqual(layout({"left", "right"}), cap)
        self.assertEqual(layout({"left", "all", "right"}), cap)
        result, _ = run([part(i, {name}) for i, name in enumerate(("left", "right", "all"))],
                        dict.fromkeys(spans, Cost()), lambda *_: (0.1, Cost(cap), True),
                        limit=Cost(cap, 1, 1), context_floor=layout)
        self.assertEqual(result["kstar"], 3)

    def test_6_4_witness_must_obey_returned_context_cap(self):
        result, _ = run([part("a", "x")], {"x": Cost()},
                        lambda _, names, __: (0.1, Cost(108 if names else 0), True))
        self.assertEqual(result["kstar"], "unknown")
        self.assertFalse(result["attempts"][0]["witness"])

    def test_6_4_whole_record_may_be_cheaper_than_disjoint_slices(self):
        from upms.refsize import ReferenceTokens

        path = Path(os.environ["UPMS_TOKENIZER_DIR"]) / "tokenizer" / "o200k_base.tiktoken"
        tokenizer = ReferenceTokens(path)
        record = "abcdefghijklmnopqrstuvwxyz internationalization of the replay"
        cap = tokenizer.count(record)
        left_end, right_start = next((i, j) for i in range(1, len(record) - 2)
                                     for j in range(i + 1, min(i + 4, len(record) - 1))
                                     if tokenizer.count(record[:i]) + tokenizer.count(record[j:]) > cap)
        spans = {"left": record[:left_end], "right": record[right_start:]}
        options = {"tokenizer_path": path, "records": {"r": record}, "margin": 0,
                   "ranges": {"left": ("r", 0, left_end), "right": ("r", right_start, len(record))}}
        with self.assertRaises(ValueError):
            ContextFloor(spans, **options, certificate={"evidence": "slices only, bridging unknown"})
        floor = ContextFloor(spans, **options,
                             certificate={"covers_all_releases": True,
                                          "evidence": "fixture admits exactly disjoint slices or whole source"})
        result, _ = run([part(i, {name}) for i, name in enumerate(spans)], dict.fromkeys(spans, Cost()),
                        lambda *_: (0.1, Cost(cap), True), limit=Cost(cap, 1, 1), context_floor=floor)
        self.assertEqual(result["kstar"], 2)
        self.assertEqual(result["attempts"][0]["joint_floor"]["returned_context"], cap)

    def test_6_4_witness_must_release_evidence(self):
        class OmitsSpan(FixtureProduct):
            def run(self, *args):
                return {**super().run(*args), "released_spans": []}

        runner = OmitsSpan(lambda *_: (0.1, Cost(), True))
        result = adjudicate([part("a", "x")], {"x": Cost()}, Budget(Cost(100, 1, 1), 1), runner,
                            bundle_inventory_complete=True, floor_provenance={"fixture": True},
                            tokenizer_identity="fixture")
        self.assertFalse(result["attempts"][0]["witness"])
        self.assertEqual(result["kstar"], "unknown")

    def test_6_4_witness_adapter_errors_preserve_started_and_finished_attempts(self):
        events = []
        class Failing(FixtureProduct):
            def run(self, *args):
                result = super().run(*args)
                if len(self.calls) == 1:
                    result.pop("engine_seconds")
                else:
                    raise RuntimeError("fixture adapter error")
                return result

        runner = Failing(lambda *_: (0.1, Cost(), True))
        result = adjudicate([part("a", "x")], {"x": Cost()}, Budget(Cost(100, 1, 1), 1), runner,
                            bundle_inventory_complete=True, floor_provenance={"fixture": True},
                            tokenizer_identity="fixture",
                            attempt_sink=lambda number, stage, item: events.append((number, stage, item)))
        self.assertEqual(result["kstar"], "unknown")
        self.assertEqual(len(events), 2 * len(runner.calls))
        self.assertEqual([stage for _, stage, _ in events], ["started", "finished"] * len(runner.calls))
        self.assertEqual([r["product"]["error_type"] for r in result["attempts"]][:2],
                         ["KeyError", "RuntimeError"])

    def test_6_4_stratified_second_adjudicator_and_visible_resolution(self):
        rows = [{"language": "en", "class": "recall", "request": i, "kstar": 3} for i in range(10)]
        rows += [{"language": "zh", "class": "recall", "request": 10, "kstar": 3}]
        sample = second_sample(rows, seed=2)
        self.assertEqual(len(sample["items"]), 3)
        self.assertEqual(sample["indices"][-1], 10)
        single = {"items": [rows[0]]}
        disagree = {"request": 0, "first": {"adjudicator": "one", "value": 3},
                    "second": {"adjudicator": "two", "value": "unknown"}}
        with self.assertRaises(ValueError):
            disagreement([disagree], sample=single)
        disagree["resolution"] = {"adjudicator": "one", "reason": "proof missing", "value": "unknown"}
        report = disagreement([disagree], sample=single)
        self.assertEqual(report["rate"], 1)
        self.assertEqual(report["items"][0]["resolved"], "unknown")

    def test_6_4_review_identities_and_first_judgments_are_bound(self):
        case = {"request": "r1", "language": "en", "class": "recall", "kstar": 1}
        ref = {"request": "r1", "first": {"adjudicator": "one", "value": 1},
               "second": {"adjudicator": "two", "value": 1}}
        with self.assertRaisesRegex(ValueError, "duplicate kstar request"):
            second_sample([case, case], seed=1)
        sample = {"items": [case, {**case, "request": "r2"}]}
        with self.assertRaisesRegex(ValueError, "duplicate kstar review"):
            disagreement([ref, {**ref, "request": "r2"}, ref], sample=sample)
        with self.assertRaisesRegex(ValueError, "differ from the sampled requests"):
            disagreement([ref], sample=sample)
        with self.assertRaisesRegex(ValueError, "sampled first judgment"):
            disagreement([ref], sample={"items": [{**case, "kstar": 2}]})
        result = disagreement([{**ref, "request": "r2"}, ref], sample=sample)
        self.assertEqual([row["request"] for row in result["items"]], ["r1", "r2"])
