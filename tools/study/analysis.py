"""Primary comparative analysis, exact bounds and development calibration."""
from __future__ import annotations

from math import exp, fsum, isfinite, lgamma, log, log1p
from statistics import NormalDist

import numpy as np

from .plant import CATEGORIES
from .records import digest

SYSTEMS = ("UPMS", "B0", "B1", "B2")
RUBRIC = {"correct_grounded", "correct_ungrounded", "wrong", "abstained", "correct_abstention"}
SUCCESS = {"correct_grounded", "correct_abstention"}
RESAMPLES = 10000
NORMAL = NormalDist()


def bca(differences, *, seed):
    """95% BCa interval for the mean paired difference, resampling whole units.

    Bias correction is Phi^-1(bootstrap fraction strictly below observed mean).
    Acceleration is the standardized third moment of leave-one-unit-out influence.
    Both endpoints use the BCa transform of 0.025 and 0.975.
    """
    if type(seed) is not int or seed < 0:
        raise ValueError("a nonnegative bootstrap seed is required")
    if not all(isfinite(item) for item in differences):
        raise ValueError("nonfinite difference")
    n = len(differences)
    mean = fsum(differences) / n if n else None
    result = {"mean": mean, "n": n, "interval": None, "seed": seed,
              "resamples": RESAMPLES, "resamples_executed": 0, "reason": None}
    if n < 2 or all(item == differences[0] for item in differences):
        result["reason"] = "too_few_units" if n < 2 else "zero_jackknife_variation"
        return result
    values = np.asarray(differences, dtype=float)
    randomizer = np.random.Generator(np.random.PCG64(seed))
    # Bound scratch memory independently of the number of resamples.
    bootstrap = np.concatenate([
        values[randomizer.integers(n, size=(min(256, RESAMPLES - i), n))].mean(axis=1)
        for i in range(0, RESAMPLES, 256)
    ])
    # Compare paired means at floating-point precision, treating numerical ties
    # as ties rather than bias induced only by the summation order.
    tolerance = 4 * np.finfo(float).eps * max(abs(item) for item in differences)
    below = np.count_nonzero(bootstrap < mean - tolerance) / RESAMPLES
    result["resamples_executed"] = RESAMPLES
    if not 0 < below < 1:
        result["reason"] = "unbounded_bias_correction"
        return result
    bias = NORMAL.inv_cdf(below)
    influence = values - mean  # proportional to mean(jackknife means) - individual jackknife mean
    scale = max(abs(influence))
    influence = influence / scale
    acceleration = float(np.sum(influence**3) / (6 * np.sum(influence**2)**1.5))
    levels = []
    for level in (0.025, 0.975):
        adjusted = bias + NORMAL.inv_cdf(level)
        denominator = 1 - acceleration * adjusted
        if denominator <= 0:
            result["reason"] = "bca_pole"
            return result
        levels.append(NORMAL.cdf(bias + adjusted / denominator))
    result["interval"] = [float(value) for value in np.quantile(bootstrap, levels)]
    result["adjusted_quantiles"] = levels
    return result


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
            scores[system][category] = sum(set(parts).issubset(SUCCESS) for parts in outcomes) / 3
    return scores, exclusions


def comparative(episodes, *, answer_seeds, bootstrap_seed, expected_episodes, context_budget):
    """One all-parts completion per question; mean within repetition and episode."""
    if len(answer_seeds) != 3 or len(set(answer_seeds)) != 3 or any(
            type(seed) is not int for seed in answer_seeds):
        raise ValueError("three distinct fixed repetition seeds are required")
    if (type(expected_episodes) is not int or expected_episodes <= 0 or len(episodes) > expected_episodes
            or not isinstance(context_budget, dict) or not context_budget):
        raise ValueError("invalid fixed episode population")
    rows = []
    if len({item["episode"] for item in episodes}) != len(episodes):
        raise ValueError("duplicate episode")
    for item in episodes:
        if (item["split"] != "held_out" or type(item["invariants_pass"]) is not bool
                or item["context_budget"] != context_budget):
            raise ValueError("comparative analysis needs held-out rows and invariant outcomes")
        scores, exclusions = _episode_scores(item, answer_seeds)
        means = {system: fsum(categories.values()) / len(categories) if categories else None
                 for system, categories in scores.items()}
        rows.append({"source": item, "scores": scores, "means": means, "exclusions": exclusions})
    descriptive = {}
    for baseline in ("B0", "B1", "B2"):
        differences = [row["means"]["UPMS"] - row["means"][baseline] for row in rows
                       if row["means"]["UPMS"] is not None and row["means"][baseline] is not None]
        descriptive[baseline] = bca(differences, seed=bootstrap_seed)
    primary = descriptive["B1"]
    category_reports = {}
    for category in CATEGORIES:
        relevant = [row for row in rows if category in row["source"]["questions"]]
        results = {}
        for baseline in ("B0", "B1", "B2"):
            paired = [(row["scores"][baseline][category], row["scores"]["UPMS"][category])
                      for row in relevant
                      if category in row["scores"][baseline] and category in row["scores"]["UPMS"]]
            snapshot = bca([b - p for b, p in paired], seed=bootstrap_seed)
            snapshot["baseline_mean"] = fsum(b for b, _ in paired) / len(paired) if paired else None
            results[baseline] = snapshot
        available = [system for system, result in results.items() if result["n"]]
        best_mean = max((results[system]["baseline_mean"] for system in available), default=None)
        best = [system for system in available if results[system]["baseline_mean"] == best_mean]
        upper = [results[system]["interval"][1] if results[system]["interval"] else None
                 for system in best]
        category_reports[category] = {"population": len(relevant), "baselines": results,
                                      "best": best, "upper_end": max(upper) if upper and None not in upper else None,
                                      "shown": len(relevant) >= 10 and bool(upper) and
                                      all(x is not None and x <= 0.05 for x in upper)}
    interval = primary["interval"]
    complete = len(rows) == expected_episodes and not any(
        not gap.get("expected_non_applicable") for row in rows for gap in row["exclusions"])
    invariant_failure = any(not row["source"]["invariants_pass"] for row in rows)
    if invariant_failure or complete and interval and interval[1] < 0:
        status = "fail"
    elif complete and interval and interval[0] > 0 and all(
            row["shown"] for row in category_reports.values()):
        status = "pass"
    else:
        status = "inconclusive"
    return {"status": status, "primary": primary, "comparisons": descriptive,
            "categories": category_reports, "regression_margin": 0.05, "complete": complete,
            "invariant_failure": invariant_failure, "expected_episodes": expected_episodes,
            "answer_seeds": answer_seeds, "items": rows, "input_digest": digest(episodes),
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
