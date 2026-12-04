"""Primary comparative analysis, exact bounds and development calibration."""
from __future__ import annotations

from fractions import Fraction
from math import exp, fsum, isfinite, lcm, lgamma, log, log1p
from pathlib import Path
from statistics import NormalDist

import numpy as np

from .plant import CATEGORIES
from .records import digest, read

SYSTEMS = ("UPMS", "B0", "B1", "B2")
RUBRIC = {"correct_grounded", "correct_ungrounded", "wrong", "abstained", "correct_abstention"}
SUCCESS = {"correct_grounded", "correct_abstention"}
RESAMPLES = 10000
NORMAL = NormalDist()


def bca(differences, *, seed, denominator=1):
    """Paired 95% BCa on whole units with exact resample totals and mid-ranks.

    Comparative inputs are integer scores with a common denominator. The bias
    correction takes half the ties. Acceleration uses jackknife influences
    proportional to n*x_i - sum(x). Only the BCa probability transform uses
    floating point. Interpolate the integer order statistics before scaling.
    """
    if type(seed) is not int or seed < 0 or type(denominator) is not int or denominator <= 0:
        raise ValueError("invalid bootstrap seed or score denominator")
    ratios = [Fraction(str(item)) / denominator for item in differences]
    common = lcm(*(item.denominator for item in ratios))
    totals = [int(item * common) for item in ratios]
    n = len(totals)
    total = sum(totals)
    mean = float(Fraction(total, n * common)) if n else None
    result = {"mean": mean, "n": n, "interval": None, "exact_interval": None, "seed": seed,
              "resamples": RESAMPLES, "resamples_executed": 0, "reason": None}
    if not n:
        result["reason"] = "too_few_units"
        return result
    if all(item == totals[0] for item in totals):
        result["reason"] = "zero_jackknife_variation"
        return result
    dtype = np.int64 if n * max(map(abs, totals)) <= np.iinfo(np.int64).max else object
    values = np.asarray(totals, dtype=dtype)
    randomizer = np.random.Generator(np.random.PCG64(seed))
    bootstrap = np.concatenate([
        values[randomizer.integers(n, size=(min(256, RESAMPLES - i), n))].sum(axis=1)
        for i in range(0, RESAMPLES, 256)
    ])
    less = np.count_nonzero(bootstrap < total)
    tied = np.count_nonzero(bootstrap == total)
    rank = (2 * less + tied) / (2 * RESAMPLES)
    result["resamples_executed"] = RESAMPLES
    if not 0 < rank < 1:
        result["reason"] = "unbounded_bias_correction"
        return result
    bias = NORMAL.inv_cdf(rank)
    influence = [n * value - total for value in totals]
    scale = max(map(abs, influence))
    centered = [value / scale for value in influence]
    acceleration = fsum(x**3 for x in centered) / (6 * fsum(x*x for x in centered)**1.5)
    ranked = sorted(map(int, bootstrap))
    levels, endpoints = [], []
    for level in (0.025, 0.975):
        adjusted = bias + NORMAL.inv_cdf(level)
        correction = 1 - acceleration * adjusted
        if correction <= 0:
            result["reason"] = "bca_pole"
            return result
        probability = NORMAL.cdf(bias + adjusted / correction)
        levels.append(probability)
        location = Fraction.from_float(probability * (RESAMPLES - 1))
        low = int(location)
        high = min(low + 1, RESAMPLES - 1)
        endpoints.append((ranked[low] + (location - low) * (ranked[high] - ranked[low])) / (n * common))
    result["interval"] = list(map(float, endpoints))
    result["exact_interval"] = [[value.numerator, value.denominator] for value in endpoints]
    result["adjusted_quantiles"] = levels
    return result


def _interval(result):
    return [Fraction(*part) for part in result["exact_interval"]] if result["exact_interval"] else None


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
        if system == "B2" and isinstance(runs, dict) and runs.get("not_applicable_reason"):
            exclusions.append({"system": system, "reason": runs["not_applicable_reason"],
                               "expected_non_applicable": True})
            continue
        if not isinstance(runs, list):
            raise ValueError("expected list of repeated runs")
        used = [run["seed"] for run in runs]
        if len(used) != len(set(used)) or set(used) - set(answer_seeds):
            raise ValueError("unexpected or duplicated repetition seed")
        if set(used) != set(answer_seeds):
            exclusions.append({"system": system, "reason": "missing_repetition",
                               "seeds_missing": [seed for seed in answer_seeds if seed not in used]})
            continue
        for run in runs:
            if set(run["outcomes"]) != set(questions):
                raise ValueError("judgments do not match question inventory")
        for category, count in questions.items():
            outcomes = [run["outcomes"][category] for run in runs]
            if any(len(parts) != count or not set(parts).issubset(RUBRIC) for parts in outcomes):
                raise ValueError("judgments do not match part inventory or rubric")
            scores[system][category] = sum(set(parts).issubset(SUCCESS) for parts in outcomes)
    return scores, exclusions


def comparative(root):
    """Read only the result slot of a preregistered development comparison."""
    from .qualification import comparison_registration

    registration = comparison_registration(root)
    results = read(Path(root) / "results.json")
    identity = digest(registration)
    if results["registration_digest"] != identity:
        raise ValueError("unbound comparative results")
    return {**_compare_development(results["episodes"], registration["settings"]),
            "registration_digest": identity, "generator_digest": registration["generator_digest"]}


def _compare_development(episodes, freeze_record):
    from .qualification import require_development

    require_development(freeze_record)
    roster = {item["episode"]: item for item in freeze_record["comparative_roster"]}
    answer_seeds = freeze_record["answer_seeds"]
    bootstrap_seed = freeze_record["bootstrap_seed"]
    context_budget = freeze_record["context_budget"]
    expected_episodes = len(roster)
    by_id = {item["episode"]: item for item in episodes}
    if len(by_id) != len(episodes) or not by_id.keys() <= roster.keys():
        raise ValueError("duplicated or unfrozen episode")
    rows = []
    for key, frozen_episode in roster.items():
        if key not in by_id:
            continue
        item = by_id[key]
        if (item["split"] != "development" or type(item["invariants_pass"]) is not bool
                or item["context_budget"] != context_budget
                or any(item.get(field) != frozen_episode[field] for field in ("questions", "question_ids"))):
            raise ValueError("result differs from the frozen comparative roster or settings")
        b2 = item["systems"].get("B2", [])
        reported_na = isinstance(b2, dict) and bool(b2.get("not_applicable_reason"))
        if reported_na == frozen_episode["b2_applicable"]:
            raise ValueError("B2 applicability differs from the frozen fit decision")
        scores, exclusions = _episode_scores(item, answer_seeds)
        # 18 is divisible by 3 repetitions times any permitted category count (1–3).
        means = {system: sum(categories.values()) * (6 // len(categories)) if categories else None
                 for system, categories in scores.items()}
        rows.append({"source": item, "completion_counts": scores,
                     "scores": {system: {c: x / 3 for c, x in values.items()}
                                for system, values in scores.items()},
                     "mean_units": means, "means": {name: value / 18 if value is not None else None
                                                    for name, value in means.items()},
                     "exclusions": exclusions})
    descriptive = {}
    for baseline in ("B0", "B1", "B2"):
        differences = [row["mean_units"]["UPMS"] - row["mean_units"][baseline] for row in rows
                       if row["mean_units"]["UPMS"] is not None and row["mean_units"][baseline] is not None]
        descriptive[baseline] = bca(differences, seed=bootstrap_seed, denominator=18)
    primary = descriptive["B1"]
    category_reports = {}
    for category in CATEGORIES:
        category_roster = [item for item in roster.values() if category in item["questions"]]
        population = len(category_roster)
        results = {}
        for baseline in ("B0", "B1", "B2"):
            paired = [(scores[baseline][category], scores["UPMS"][category])
                      for row in rows if category in (scores := row["completion_counts"])[baseline]
                      and category in scores["UPMS"]]
            snapshot = bca([b - p for b, p in paired], seed=bootstrap_seed, denominator=3)
            total = sum(b for b, _ in paired)
            snapshot["baseline_completion_total"] = total
            snapshot["baseline_mean"] = total / (3 * len(paired)) if paired else None
            results[baseline] = snapshot
        full = ["B0", "B1"] if population else []
        if population and all(item["b2_applicable"] for item in category_roster):
            full.append("B2")
        complete_category = bool(full) and all(results[system]["n"] == population for system in full)
        best_total = (max(results[system]["baseline_completion_total"] for system in full)
                      if complete_category else None)
        best = [system for system in full if results[system]["baseline_completion_total"] == best_total]
        intervals = [_interval(results[system]) if complete_category else None for system in full]
        upper = [interval[1] if interval else None for interval in intervals]
        category_reports[category] = {"population": population, "baselines": results,
                                      "full_baselines": full, "complete": complete_category, "best": best,
                                      "upper_end": float(max(upper)) if upper and None not in upper else None,
                                      "shown": population >= 10 and bool(upper) and
                                      all(x is not None and x <= Fraction(1, 20) for x in upper)}
    interval = _interval(primary)
    missing = sorted(roster.keys() - by_id.keys())
    complete = not missing and not any(
        not gap.get("expected_non_applicable") for row in rows for gap in row["exclusions"])
    invariant_failure = any(not row["source"]["invariants_pass"] for row in rows)
    if invariant_failure or complete and interval and interval[1] < 0:
        status = "fail"
    elif complete and interval and interval[0] > 0 and all(
            row["shown"] for row in category_reports.values()):
        status = "development_pass"
    else:
        status = "inconclusive"
    return {"status": status, "result_kind": "development", "qualification_allowed": False,
            "open_issue": "SC-D205-R3-01", "primary": primary, "comparisons": descriptive,
            "categories": category_reports, "regression_margin": 0.05, "complete": complete,
            "invariant_failure": invariant_failure, "expected_episodes": expected_episodes,
            "answer_seeds": answer_seeds, "items": rows, "input_digest": digest(episodes),
            "settings_digest": digest(freeze_record), "missing_episodes": missing,
            "context_budget": context_budget, "numpy_version": np.__version__}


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
    for row in rows:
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
            if len(ratios) >= 100:
                results[measure + "_ratio_interval"] = np.quantile(ratios, (0.05, 0.95)).tolist()
        results["exclusions"] = [row for row in pairs if row.get("exclusion")]
        report[family] = results
    return {"families": report, "input_digest": digest(rows), "items": rows,
            "numpy_version": np.__version__}
