"""Primary comparative analysis, exact bounds and development calibration."""
from __future__ import annotations

from bisect import bisect_right
from fractions import Fraction
from itertools import accumulate
from math import exp, isfinite, lcm, lgamma, log, log1p
from pathlib import Path

import numpy as np

from .plant import CATEGORIES
from .records import digest, read, rng, unique_index, write

SYSTEMS = ("UPMS", "B0", "B1", "B2")
RUBRIC = {"correct_grounded", "correct_ungrounded", "wrong", "abstained", "correct_abstention"}
SUCCESS = {"correct_grounded", "correct_abstention"}
METHOD = "D2 1.18 §10.8"
LOG_GUARD = 1e-9
BENCH_QUERY_KINDS = ("paraphrase", "identifier", "planted_fact")
BENCH_COMPONENTS = ("engine", "embedding", "reranking")
BENCH_CONFIGS = ("incumbent", "challenger")
BENCH_MODES = ("warm", "cold")


def check_answer_seeds(seeds):
    if (type(seeds) is not list or len(seeds) != 3
            or any(type(seed) is not int for seed in seeds) or len(set(seeds)) != 3):
        raise ValueError("freeze exactly three distinct answer seeds")


def _fraction(value):
    if isinstance(value, Fraction) or type(value) is int:
        return Fraction(value)
    if isinstance(value, str):
        return Fraction(value)
    if isinstance(value, (list, tuple)) and len(value) == 2 and all(type(v) is int for v in value):
        return Fraction(*value)
    raise ValueError("supply exact fractions as integer pairs, integers or rational strings")


def _exact(number):
    return [number.numerator, number.denominator]


def _capital(differences, margin, alpha, *, retain=True):
    mu0 = (1 - margin) / 2
    total, variation = Fraction(1, 2), Fraction(1, 4)
    log_k = maximum = 0.0
    threshold = log(alpha.denominator) - log(alpha.numerator)
    trajectory = []
    for i, difference in enumerate(differences, 1):
        x = (1 - difference) / 2
        delta = total / i - mu0
        stake = min(3 / (4 * mu0), max(Fraction(0), delta / (variation / i + delta**2)))
        log_k += log1p(float(stake * (x - mu0)))
        maximum = max(maximum, log_k)
        if retain:
            trajectory.append({"stake": _exact(stake), "log_k": log_k})
        total += x
        variation += (x - total / (i + 1))**2
    return {"rejected": maximum >= threshold + LOG_GUARD, "max_log_k": maximum,
            "threshold": threshold, "guard": LOG_GUARD, "trajectory": trajectory}


def paired_condition(pairs, *, margin, alpha):
    """Decide whether E[left − right] is below margin, in the given draw order."""
    margin, alpha = _fraction(margin), _fraction(alpha)
    if not -1 < margin < 1 or not 0 < alpha <= Fraction(1, 20):
        raise ValueError("invalid paired-test margin or level")
    items, differences = [], []
    for identity, left, right in unique_index(pairs, lambda row: row[0], "paired unit").values():
        left, right = _fraction(left), _fraction(right)
        if not (0 <= left <= 1 and 0 <= right <= 1):
            raise ValueError("unit scores must lie in [0, 1]")
        difference = left - right
        differences.append(difference)
        items.append({"unit": identity, "left": _exact(left), "right": _exact(right),
                      "difference": _exact(difference)})
    below = _capital(differences, margin, alpha)
    above = _capital([-d for d in differences], -margin, alpha)
    if below["rejected"] == above["rejected"]:
        outcome = "inconclusive"
    else:
        outcome = "shown" if below["rejected"] else "refuted"
    mean = sum(differences, Fraction()) / len(items) if items else None
    return {"method": METHOD, "margin": _exact(margin), "alpha": _exact(alpha), "outcome": outcome,
            "mean": float(mean) if mean is not None else None,
            "exact_mean": _exact(mean) if mean is not None else None,
            "n": len(items), "items": items, "below": below, "above": above}


def _episode_scores(episode, answer_seeds):
    questions = episode["questions"]
    if set(questions) - CATEGORIES.keys() or not questions or any(
        type(n) is not int or n <= 0 for n in questions.values()
    ):
        raise ValueError("invalid question categories or part counts")
    scores, exclusions = {}, []
    supplied = episode["systems"]
    if set(supplied) - set(SYSTEMS):
        raise ValueError("unexpected system")
    for system in SYSTEMS:
        scores[system] = {}
        runs = supplied.get(system, [])
        reason = runs.get("not_applicable_reason") if isinstance(runs, dict) else None
        if system == "B2" and isinstance(reason, str) and reason.strip():
            exclusions.append({"system": system, "reason": runs["not_applicable_reason"],
                               "expected_non_applicable": True})
            continue
        if not isinstance(runs, list):
            raise ValueError("expected list of repeated runs")
        used = [run["seed"] for run in runs]
        if (any(type(seed) is not int for seed in used)
                or len(used) != len(set(used)) or set(used) - set(answer_seeds)):
            raise ValueError("unexpected or duplicated repetition seed")
        for run in runs:
            if set(run["outcomes"]) != set(questions):
                raise ValueError("judgments do not match question inventory")
            for category, count in questions.items():
                parts = run["outcomes"][category]
                if len(parts) != count or not set(parts).issubset(RUBRIC):
                    raise ValueError("judgments do not match part inventory or rubric")
        if set(used) != set(answer_seeds):
            exclusions.append({"system": system, "reason": "missing_repetition",
                               "seeds_missing": [seed for seed in answer_seeds if seed not in used]})
            continue
        for category in questions:
            outcomes = [run["outcomes"][category] for run in runs]
            scores[system][category] = sum(set(parts).issubset(SUCCESS) for parts in outcomes)
    return scores, exclusions


def comparative(root):
    """Analyze only the result slot of a registered, fixed comparison."""
    from .qualification import comparison_registration

    registration = comparison_registration(root)
    results = read(Path(root) / "results.json")
    identity = digest(registration)
    if results["registration_digest"] != identity:
        raise ValueError("unbound comparative results")
    qualifying = registration["settings"]["analysis_use"] == "qualification"

    def evaluate():
        settings = registration["settings"]
        if "final_incomplete_reason" in results or "missing_results" in results:
            rows, missing = _comparison_rows(results["episodes"], settings, qualifying=qualifying)
            inventory = comparison_gaps(rows, missing)
            return {**_incomplete_paired_report(results, settings, qualifying, inventory),
                    "items": results["episodes"],
                    "invariant_failure": any(not row["source"]["invariants_pass"] for row in rows)}
        return _compare(results["episodes"], settings, qualifying=qualifying)

    return _assess(root, identity, qualifying, lambda: {
        **evaluate(),
        "registration_digest": identity, "generator_digest": registration["generator_digest"],
        "earlier_attempts": registration.get("earlier_attempts", []),
    })


def _assess(root, registration_digest, qualifying, evaluate):
    assessment = Path(root) / "assessment.json"
    has_retained = assessment.exists()
    try:
        result = evaluate()
    except (KeyError, TypeError, ValueError) as error:
        if not qualifying:
            raise
        result = {"status": "invalid_attempt", "result_kind": "qualification",
                  "qualification_allowed": False, "registration_digest": registration_digest,
                  "error_type": type(error).__name__}
        if not has_retained:
            write(assessment, result)
            raise
    if has_retained:
        if digest(read(assessment)) != digest(result):
            raise ValueError("retained assessment differs from recomputation")
    elif qualifying:
        write(assessment, result)
    return result


def _compare_development(episodes, freeze_record):
    if freeze_record.get("analysis_use") != "development":
        raise ValueError("development calculation requires development settings")
    return _compare(episodes, freeze_record, qualifying=False)


def _comparison_rows(episodes, freeze_record, *, qualifying, require_complete=False):
    if not isinstance(episodes, (list, tuple)):
        raise ValueError("provide comparative episodes as a sequence")
    roster = {item["episode"]: item for item in freeze_record["comparative_roster"]}
    answer_seeds = freeze_record["answer_seeds"]
    check_answer_seeds(answer_seeds)
    split = "held_out" if qualifying else "development"
    context_budget = freeze_record["context_budget"]
    by_id = unique_index(episodes, lambda item: item.get("episode"), "comparative episode")
    if by_id.keys() - roster.keys():
        raise ValueError(f"unfrozen comparative episodes: {sorted(by_id.keys() - roster.keys())}")
    missing = sorted(roster.keys() - by_id.keys())
    if require_complete and missing:
        raise ValueError(f"missing comparative episodes: {missing}")
    rows = []
    for key, frozen_episode in roster.items():
        if key not in by_id:
            continue
        item = by_id[key]
        if (item["split"] != split or type(item["invariants_pass"]) is not bool
                or item["context_budget"] != context_budget
                or any(item.get(field) != frozen_episode[field] for field in ("questions", "question_ids"))):
            raise ValueError(f"episode {key} differs from the frozen comparative roster or settings")
        b2 = item["systems"].get("B2", [])
        reported_na = isinstance(b2, dict) and bool(b2.get("not_applicable_reason"))
        if reported_na == frozen_episode["b2_applicable"]:
            raise ValueError(f"episode {key}: B2 applicability differs from the frozen fit decision")
        try:
            scores, exclusions = _episode_scores(item, answer_seeds)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"episode {key}: {error}") from error
        missing_runs = [gap for gap in exclusions if "seeds_missing" in gap]
        if require_complete and missing_runs:
            raise ValueError(f"episode {key}: missing repetitions {missing_runs}")
        # 18 is divisible by 3 repetitions times any permitted category count (1–3).
        means = {system: sum(categories.values()) * (6 // len(categories)) if categories else None
                 for system, categories in scores.items()}
        rows.append({"source": item, "completion_counts": scores,
                     "scores": {system: {c: x / 3 for c, x in values.items()}
                                for system, values in scores.items()},
                     "mean_units": means, "means": {name: value / 18 if value is not None else None
                                                    for name, value in means.items()},
                     "exclusions": exclusions})
    return rows, missing


def comparison_gaps(rows, missing_episodes):
    return ([{"episode": key, "reason": "missing_episode"} for key in missing_episodes] +
            [{"episode": row["source"]["episode"], "system": gap["system"], "seed": seed,
              "reason": "missing_repetition"} for row in rows for gap in row["exclusions"]
             for seed in gap.get("seeds_missing", [])])


def incomplete_fields(reason, missing):
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("final incomplete submission requires a nonblank reason")
    if not missing:
        raise ValueError("a complete submission cannot be finalized as incomplete")
    return {"final_incomplete_reason": reason, "missing_results": missing}


def _incomplete_paired_report(packet, settings, qualifying, missing):
    fields = incomplete_fields(packet.get("final_incomplete_reason"), missing)
    if digest(packet.get("missing_results")) != digest(missing):
        raise ValueError("final incomplete result inventory differs from the registered roster")
    return {**fields, "status": "inconclusive", "complete": False, "qualification_allowed": False,
            "result_kind": "qualification" if qualifying else "development",
            "lineage": settings["study_lineage"], "attempt": settings["attempt_number"],
            "alpha": _exact(Fraction(str(settings["attempt_level"]))),
            "input_digest": digest(packet), "settings_digest": digest(settings)}


def _compare(episodes, freeze_record, *, qualifying):
    rows, missing = _comparison_rows(episodes, freeze_record, qualifying=qualifying)
    roster = {item["episode"]: item for item in freeze_record["comparative_roster"]}
    expected_episodes = len(roster)
    alpha = Fraction(str(freeze_record["attempt_level"]))

    def complete_pairs(left, right, category=None):
        def score(row, system):
            if category is None:
                count = row["mean_units"][system]
                return None if count is None else Fraction(count, 18)
            count = row["completion_counts"][system].get(category)
            return None if count is None else Fraction(count, 3)

        for row in rows:
            a, b = score(row, left), score(row, right)
            if a is not None and b is not None:
                yield row["source"]["episode"], a, b

    def condition(left, right, margin, expected, *, category=None, minimum=1):
        result = paired_condition(complete_pairs(left, right, category), margin=margin, alpha=alpha)
        result["eligible"] = expected is not None
        result["expected_n"] = expected
        result["observed_outcome"] = result.pop("outcome")
        if expected is None:
            result.update(outcome="descriptive", restriction="partial_baseline")
        elif expected < minimum or result["n"] != expected:
            result.update(outcome="inconclusive", restriction="below_minimum" if expected < minimum else "missing_units")
        else:
            result["outcome"] = result["observed_outcome"]
        return result

    # The primary outcome is UPMS − B1; the below-zero condition uses its negative.
    primary = condition("B1", "UPMS", 0, expected_episodes)
    primary["improvement_mean"] = None if primary["mean"] is None else -primary["mean"]
    primary["exact_improvement_mean"] = (None if primary["exact_mean"] is None
                                          else _exact(-Fraction(*primary["exact_mean"])))

    def regressions(population, margin, *, category=None, minimum=1):
        full = ["B0", "B1"]
        if population and all(item["b2_applicable"] for item in population):
            full.append("B2")
        results = {baseline: condition(baseline, "UPMS", margin,
                                       len(population) if baseline in full else None,
                                       category=category, minimum=minimum)
                   for baseline in ("B0", "B1", "B2")}
        totals = {baseline: sum(Fraction(*item["left"]) for item in results[baseline]["items"])
                  for baseline in full if results[baseline]["n"] == len(population)}
        best = [baseline for baseline in full
                if len(totals) == len(full) and totals[baseline] == max(totals.values())]
        return {"population": len(population), "baselines": results, "full_baselines": full,
                "best": best, "complete": all(results[baseline]["n"] == len(population) for baseline in full),
                "shown": all(results[baseline]["outcome"] == "shown" for baseline in full)}

    overall = regressions(list(roster.values()), Fraction(1, 20))
    category_reports = {
        category: regressions([item for item in roster.values() if category in item["questions"]],
                              Fraction(1, 5), category=category, minimum=30)
        for category in CATEGORIES
    }
    if qualifying:
        # Evidence 1.90 §6.6: the resulting shares are reported, and the draw stands.
        for category, panel in category_reports.items():
            absent = sum(category in item["absent_categories"] for item in roster.values())
            panel["absent_questions"] = absent
            panel["absent_share"] = absent / panel["population"] if panel["population"] else None
    decisions = [primary["outcome"]] + [
        panel["baselines"][baseline]["outcome"]
        for panel in (overall, *category_reports.values()) for baseline in panel["full_baselines"]
    ]
    complete = not missing and not any(
        not gap.get("expected_non_applicable") for row in rows for gap in row["exclusions"])
    invariant_failure = any(not row["source"]["invariants_pass"] for row in rows)
    if invariant_failure or "refuted" in decisions:
        status = "fail"
    elif complete and all(decision == "shown" for decision in decisions):
        status = "pass" if qualifying else "development_pass"
    else:
        status = "inconclusive"
    return {"status": status, "result_kind": "qualification" if qualifying else "development",
            "qualification_allowed": qualifying, "method": METHOD,
            "lineage": freeze_record["study_lineage"], "attempt": freeze_record["attempt_number"],
            "alpha": _exact(alpha), "primary": primary, "overall_regressions": overall,
            "categories": category_reports, "complete": complete, "invariant_failure": invariant_failure,
            "expected_episodes": expected_episodes, "answer_seeds": freeze_record["answer_seeds"], "items": rows,
            "input_digest": digest(episodes), "settings_digest": digest(freeze_record),
            "missing_episodes": missing, "context_budget": freeze_record["context_budget"]}


def bench_comparative(root):
    """Apply the same test to paired R1 means of frozen, ordered bench units."""
    from .qualification import bench_registration

    root = Path(root)
    registration = bench_registration(root)
    result_slot = read(root / "results.json")
    identity = digest(registration)
    if result_slot["registration_digest"] != identity:
        raise ValueError("unbound bench results")
    qualifying = registration["settings"]["analysis_use"] == "qualification"
    return _assess(root, identity, qualifying, lambda: {
        **_bench_result(registration["settings"], result_slot, qualifying=qualifying),
        "registration_digest": identity, "earlier_attempts": registration.get("earlier_attempts", []),
    })


def _bench_observations(query, *, absent):
    for config in BENCH_CONFIGS:
        observation = query.get(config, {})
        if absent and (type(observation.get("exact_group_empty")) is not bool
                       or type(observation.get("proposals")) is not int
                       or not 0 <= observation["proposals"] <= 5):
            raise ValueError(f"{config}: absence queries require exact-group emptiness and the first-page proposal count")
        timings = observation.get("components_ms", {})
        if set(timings) != set(BENCH_MODES):
            raise ValueError(f"{config}: supply warm and cold component measurements")
        for mode, row in timings.items():
            if set(row) != set(BENCH_COMPONENTS):
                raise ValueError(f"{config} {mode}: component measurements differ from {BENCH_COMPONENTS}")
            for component, value in row.items():
                if ((component == "engine" or value is not None)
                        and (type(value) not in (int, float) or not isfinite(value) or value < 0)):
                    raise ValueError(f"{config} {mode} {component}: invalid component measurements")


def _bench_measures(observations, scores):
    absent = [query for query in observations if query["relevant"] == 0]
    measured = {}
    for index, config in enumerate(BENCH_CONFIGS, 1):
        exact = sum(not query[config]["exact_group_empty"] for query in absent)
        timings = {}
        for mode in BENCH_MODES:
            timings[mode] = {}
            for component in BENCH_COMPONENTS:
                samples = [query[config]["components_ms"][mode][component] for query in observations]
                values = [value for value in samples if value is not None]
                timings[mode][component] = {
                    "n": len(values), "skipped": len(samples) - len(values),
                    "p50": float(np.median(values)) if values else None,
                    "p95": float(np.quantile(values, 0.95)) if values else None,
                }
        measured[config] = {
            "R1": {"units": len(scores), "queries": len(observations) - len(absent),
                   "exact_mean": _exact(sum(row[index] for row in scores) / len(scores)) if scores else None},
            "absence": {"n": len(absent), "false_exact_matches": exact,
                        "false_exact_rate": exact / len(absent) if absent else None,
                        "total_proposals": sum(query[config]["proposals"] for query in absent)},
            "components_ms": timings,
        }
    return measured


def _bench_packet(settings, result_slot, *, require_complete):
    roster = settings["roster"]
    rows = result_slot["units"]
    if not isinstance(rows, (list, tuple)):
        raise ValueError("provide bench units as a sequence")
    indexed = unique_index(rows, lambda row: row.get("episode"), "bench unit")
    expected = {row["episode"] for row in roster}
    if indexed.keys() - expected:
        raise ValueError(f"unfrozen bench units: {sorted(indexed.keys() - expected)}")
    if require_complete and expected - indexed.keys():
        raise ValueError(f"missing bench units: {sorted(expected - indexed.keys())}")
    for unit in roster:
        episode = unit["episode"]
        if episode not in indexed:
            continue
        row = indexed[episode]
        planned = [q["id"] for q in unit["queries"]]
        observed = [q["id"] for q in row["queries"]]
        if row["split"] != unit["split"] or observed != planned:
            raise ValueError(f"bench unit {episode}: expected queries {planned} in registered order, received {observed}")
        for query, frozen in zip(row["queries"], unit["queries"], strict=True):
            identity = query["id"]
            if query["language"] != frozen["language"]:
                raise ValueError(f"bench query {identity}: language differs from the registered roster")
            if query.get("kind") != frozen["kind"]:
                raise ValueError(f"bench query {identity}: kind differs from the registered roster")
            try:
                a, b, n = (query[name] for name in ("incumbent_hits", "challenger_hits", "relevant"))
                if any(type(v) is not int for v in (a, b, n)) or not 0 <= a <= n or not 0 <= b <= n:
                    raise ValueError("invalid first-page recall counts")
                _bench_observations(query, absent=n == 0)
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(f"bench query {identity}: {error}") from error
    latency = result_slot["latency"]
    if set(latency) != set(BENCH_CONFIGS):
        raise ValueError(f"bench latency requires configurations {BENCH_CONFIGS}")
    for config, by_class in latency.items():
        if set(by_class) != set(settings["served_classes"]):
            raise ValueError(f"bench latency for {config}: expected classes {settings['served_classes']}")
        for cls, row in by_class.items():
            if set(row) != set(settings["latency_limits"]) or any(
                    type(value) not in (int, float) or not isfinite(value) or value < 0 for value in row.values()):
                raise ValueError(f"bench latency for {config}/{cls}: supply measured warm_ms and cold_ms p95")
    return indexed


def bench_gaps(settings, indexed):
    return [{"episode": unit["episode"], "reason": "missing_unit"}
            for unit in settings["roster"] if unit["episode"] not in indexed]


def _bench_result(settings, result_slot, *, qualifying):
    from .records import LANGUAGES

    roster = settings["roster"]
    rows = result_slot["units"]
    indexed = _bench_packet(settings, result_slot, require_complete=False)
    if "final_incomplete_reason" in result_slot or "missing_results" in result_slot:
        return {**_incomplete_paired_report(result_slot, settings, qualifying, bench_gaps(settings, indexed)),
                "items": rows, "latency": result_slot["latency"],
                "configurations": {config: settings[config] for config in BENCH_CONFIGS}}
    scores = {key: [] for key in ("all", *LANGUAGES, *BENCH_QUERY_KINDS)}
    observations = {key: [] for key in scores}
    exclusions = []
    for unit in roster:
        episode = unit["episode"]
        if episode not in indexed:
            exclusions.append({"episode": episode, "reason": "missing_unit"})
            continue
        row = indexed[episode]
        grouped = {key: [] for key in scores}
        for query, frozen in zip(row["queries"], unit["queries"], strict=True):
            a, b, n = (query[name] for name in ("incumbent_hits", "challenger_hits", "relevant"))
            keys = ("all", frozen["language"], frozen["kind"])
            for key in keys:
                observations[key].append(query)
            if n:
                pair = Fraction(a, n), Fraction(b, n)
                for key in keys:
                    grouped[key].append(pair)
            else:
                exclusions.append({"episode": episode, "query": query["id"], "reason": "no_relevant_span"})
        for key, group in grouped.items():
            if group:
                left, right = (sum(component) / len(group) for component in zip(*group))
                scores[key].append((episode, left, right))
    alpha = Fraction(str(settings["attempt_level"]))
    improvement = paired_condition(scores["all"], margin=-_fraction(settings["delta"]), alpha=alpha)
    improvement["exact_improvement_mean"] = (None if improvement["exact_mean"] is None
                                               else _exact(-Fraction(*improvement["exact_mean"])))
    regressions = {lang: paired_condition(scores[lang], margin=settings["language_limit"], alpha=alpha)
                   for lang in LANGUAGES}
    latency = result_slot["latency"]
    limits = settings["latency_limits"]
    latency_status = {}
    for config, by_class in latency.items():
        failures = [{"class": cls, "measure": key, "p95_ms": row[key], "limit_ms": limit}
                    for cls, row in by_class.items() for key, limit in limits.items() if row[key] > limit]
        latency_status[config] = {"passes": not failures, "failures": failures}
    latency_ok = all(panel["passes"] for panel in latency_status.values())
    shown = (latency_ok and len(rows) == len(roster) and len(scores["all"]) >= settings["minimum_relevant_units"]
             and improvement["outcome"] == "shown"
             and all(value["outcome"] == "shown" for value in regressions.values()))
    return {"status": ("confirmed" if qualifying else "development_confirmed") if shown else "inconclusive",
            "result_kind": "qualification" if qualifying else "development", "qualification_allowed": qualifying,
            "lineage": settings["study_lineage"], "attempt": settings["attempt_number"], "alpha": _exact(alpha),
            "improvement": improvement, "language_regressions": regressions,
            "latency_pass": latency_ok, "latency": latency, "exclusions": exclusions,
            "latency_by_configuration": latency_status,
            "latency_failures": [f"{config}_latency_limit" for config, panel in latency_status.items()
                                 if not panel["passes"]],
            "measures": {key: _bench_measures(group, scores[key]) for key, group in observations.items()},
            "configurations": {config: settings[config] for config in BENCH_CONFIGS},
            "input_digest": digest(result_slot), "settings_digest": digest(settings), "items": rows}


def _boundary_populations(populations, margin):
    if set(populations) != {"spread", "rare_full_loss", "mixed"}:
        raise ValueError("declare all three boundary populations")
    seen = set()
    for name, support in sorted(populations.items()):
        values = [_fraction(point["difference"]) for point in support]
        weights = [_fraction(point["probability"]) for point in support]
        if (len(set(values)) != len(values) or any(not -1 <= value <= 1 for value in values)
                or any(weight <= 0 for weight in weights)
                or sum(weights) != 1 or sum(v * w for v, w in zip(values, weights)) != margin):
            raise ValueError("validation population must be exactly at the condition limit with distinct atoms")
        full_loss = dict(zip(values, weights)).get(1, 0)  # positive is a loss in baseline minus UPMS
        if name == "spread":
            valid = min(values) < 0 < max(values)
        elif name == "rare_full_loss":
            valid = len(values) == 2 and 0 < full_loss < Fraction(1, 2)
        else:
            valid = len(values) >= 3 and -1 < min(values) < 0 and 0 < full_loss < Fraction(1, 2)
        if not valid:
            raise ValueError(f"invalid boundary population shape: {name}")
        identity = frozenset(zip(values, weights))
        if identity in seen:
            raise ValueError("each boundary label needs a distinct population")
        seen.add(identity)
        yield name, values, weights


def _boundary_draws(weights, n, seed, name, samples):
    denominator = lcm(*(weight.denominator for weight in weights))
    cumulative = list(accumulate(int(weight * denominator) for weight in weights))
    randomizer = rng(seed, ["condition validation", name])
    for _ in range(samples):
        yield [bisect_right(cumulative, randomizer.randrange(denominator)) for _ in range(n)]


def validate_condition(*, margin, alpha, n, seed, samples, populations, generator=None, condition=None):
    """Evidence §6.6(b). Count this condition's own lower-direction rejections."""
    margin, alpha = _fraction(margin), _fraction(alpha)
    if not -1 < margin < 1 or not 0 < alpha <= Fraction(1, 20):
        raise ValueError("invalid validation margin or level")
    if type(n) is not int or n < 1 or type(samples) is not int or samples < 20000:
        raise ValueError("pre-freeze validation needs the planned size and at least 20,000 samples")
    reports = {}
    for name, values, weights in list(_boundary_populations(populations, margin)):
        items = []
        for indices in _boundary_draws(weights, n, seed, name, samples):
            test = _capital([values[index] for index in indices], margin, alpha, retain=False)
            items.append({"indices": indices, "rejected": test["rejected"], "max_log_k": test["max_log_k"]})
        rejected = sum(item["rejected"] for item in items)
        upper = clopper_pearson(rejected, samples, 0.01, "upper")
        reports[name] = {"rejections": rejected, "n": samples, "upper_99": upper,
                         "passes": upper <= float(alpha), "items": items}
    return {"result_kind": "development", "method": METHOD, "generator": generator, "condition": condition,
            "margin": _exact(margin), "alpha": _exact(alpha),
            "unit_count": n, "seed": seed, "populations": populations, "reports": reports,
            "passes": all(report["passes"] for report in reports.values()), "population_digest": digest(populations)}


def planning(*, scenarios, settings, cohort_inventory, development_digest, simulation_version, seed):
    """Evaluate the whole comparative rule on prespecified development simulations."""
    from .qualification import _check_comparative_roster, _hash

    check_answer_seeds(settings["answer_seeds"])
    if (not _hash(development_digest) or not simulation_version or type(seed) is not int
            or settings["analysis_use"] != "development"):
        raise ValueError("planning needs the development input and simulation identities")
    if len(scenarios) != 3 or {_fraction(row["advantage"]) for row in scenarios} != {
            Fraction(1, 20), Fraction(1, 10), Fraction(3, 20)}:
        raise ValueError("plan at all three declared advantages")
    if set(cohort_inventory) != {"1/20", "1/10", "3/20"}:
        raise ValueError("freeze the cohort inventory for every planned advantage")
    for scenario in scenarios:
        draws = scenario["draws"]
        if not draws or [digest(draw["roster"]) for draw in draws] != cohort_inventory[str(_fraction(scenario["advantage"]))]:
            raise ValueError("simulated draws differ from the frozen cohort inventory")
        seen = set()
        for draw in scenario["draws"]:
            rows, roster = draw["episodes"], draw["roster"]
            _check_comparative_roster(roster, "development")
            identities = frozenset(item["episode"] for item in roster)
            if len(rows) != 200 or len(roster) != 200 or {row["episode"] for row in rows} != identities:
                raise ValueError("planning requires the complete planned comparative cohort")
            if identities in seen:
                raise ValueError("duplicate simulated cohort")
            seen.add(identities)
    results = []
    for scenario in scenarios:
        samples = []
        for draw in scenario["draws"]:
            rows, roster = draw["episodes"], draw["roster"]
            samples.append(_compare_development(rows, {**settings, "comparative_roster": roster}))
        if not all(sample["complete"] for sample in samples):
            raise ValueError("planning requires every applicable system and repetition")
        passes = sum(sample["status"] == "development_pass" for sample in samples)
        results.append({"advantage": scenario["advantage"], "passes": passes, "samples": len(samples),
                        "pass_share": passes / len(samples), "items": samples})
    return {"result_kind": "development", "method": METHOD, "development_digest": development_digest,
            "simulation_version": simulation_version, "seed": seed, "input_digest": digest(scenarios),
            "settings_digest": digest(settings), "cohort_inventory": cohort_inventory, "results": results}


def binomial_cdf(x, n, p):
    """P(Binomial(n,p) <= x), using the shorter of the two log-space tails."""
    if x < 0 or p == 1 and x < n:
        return 0.0
    if x >= n or p == 0:
        return 1.0
    if x > n * p:
        return 1 - binomial_cdf(n - x - 1, n, 1 - p)
    log_p, log_q = log(p), log1p(-p)
    last = (lgamma(n + 1) - lgamma(x + 1) - lgamma(n - x + 1)
            + x * log_p + (n - x) * log_q)
    relative, total = 1.0, 1.0
    for j in range(x, 0, -1):
        relative *= j / (n - j + 1) * (1 - p) / p
        total += relative
    return min(1.0, exp(last + log(total)))


def clopper_pearson(x, n, alpha, side):
    """One-sided exact bound. Upper inverts P_p[X <= x] = alpha."""
    if (type(x) is not int or type(n) is not int or not 0 <= x <= n
            or not 0 < alpha < 1 or side not in {"upper", "lower"}):
        raise ValueError("invalid exact-binomial parameters")
    if n == 0:
        return None
    if side == "lower":
        return 1 - clopper_pearson(n - x, n, alpha, "upper")
    if x == n:
        return 1.0
    if x == 0:
        from math import expm1

        return -expm1(log(alpha) / n)
    low, high = 0.0, 1.0
    for _ in range(56):
        mid = (low + high) / 2
        if binomial_cdf(x, n, mid) > alpha:
            low = mid
        else:
            high = mid
    # Return the conservative endpoint of the inversion bracket.
    return high


def error_sample_size(limit, alpha, indicated):
    """Minimum fixed population whose upper bound meets the limit at x errors."""
    if not 0 < limit < 1 or not 0 < alpha < 1 or type(indicated) is not int or indicated < 0:
        raise ValueError("invalid planning parameters")
    low = high = indicated + 1
    while clopper_pearson(indicated, high, alpha, "upper") > limit:
        high *= 2
    while low < high:
        middle = (low + high) // 2
        if clopper_pearson(indicated, middle, alpha, "upper") <= limit:
            high = middle
        else:
            low = middle + 1
    return low


def calibration(rows, *, expected_families):
    """Fit elapsed time from measured CPU work by OLS per development plan family."""
    if not expected_families or len(set(expected_families)) != len(expected_families):
        raise ValueError("explicit development plan families required")
    groups = {family: [] for family in expected_families}
    for row in unique_index(rows, lambda row: row.get("pair"), "development cost pair").values():
        if row["split"] != "development" or row["family"] not in groups:
            raise ValueError("calibration accepts declared development pairs only")
        groups[row["family"]].append(row)
    report = {}
    for family, pairs in groups.items():
        samples = [row for row in pairs if not row.get("exclusion")]
        work, times, predicted_tokens, actual_tokens = (
            np.array([row[key] for row in samples]) for key in
            ("cpu_seconds", "elapsed_seconds", "predicted_tokens", "actual_tokens"))
        if any(not np.all(np.isfinite(array) & (array >= 0))
               for array in (work, times, predicted_tokens, actual_tokens)):
            raise ValueError("cost samples must be finite and nonnegative")
        results = {"pairs": len(samples), "fit": "unknown", "time_ratio_interval": "unknown",
                   "token_ratio_interval": "unknown", "items": []}
        if len(samples) >= 20 and np.ptp(work) > 0:
            centered = work - work.mean()
            slope = float(np.dot(centered, times - times.mean()) / np.dot(centered, centered))
            intercept = float(times.mean() - slope * work.mean())
            predicted_time = intercept + slope * work
            results["fit"] = {"slope": slope, "intercept": intercept}
        else:
            predicted_time = np.zeros(len(samples))
        for i, row in enumerate(samples):
            results["items"].append({"source": row,
                                     "predicted_seconds": float(predicted_time[i]) if results["fit"] != "unknown" else None,
                                     "time_ratio": float(times[i] / predicted_time[i]) if predicted_time[i] > 0 else None,
                                     "token_ratio": float(actual_tokens[i] / predicted_tokens[i]) if predicted_tokens[i] > 0 else None})
        for measure in ("time", "token"):
            ratios = [item[measure + "_ratio"] for item in results["items"]
                      if item[measure + "_ratio"] is not None]
            results[measure + "_ratio_n"] = len(ratios)
            if len(ratios) >= 100:
                results[measure + "_ratio_interval"] = np.quantile(ratios, (0.05, 0.95)).tolist()
        results["exclusions"] = [row for row in pairs if row.get("exclusion")]
        report[family] = results
    return {"families": report, "input_digest": digest(rows), "items": rows,
            "numpy_version": np.__version__}
