"""Freeze records and one joint qualification lineage (Evidence §§6.2, 6.5, D2 §10.6)."""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from math import floor, fsum, isfinite
from pathlib import Path
import re
import secrets

import numpy as np

from .analysis import clopper_pearson, error_sample_size
from .records import CLASSES, LANGUAGES, canonical, digest, read, write

FREEZE_SCHEMA = {
    "d4_revision": str, "evidence_revision": str, "profile_revision": str,
    "build_hashes": dict, "configuration_revision": str, "generator_versions": dict,
    "generator_seeds": dict, "rubric": str, "judge": str, "owner_values": dict,
    "attempt_schedule": dict, "class_sets": list, "claims": list, "populations": list,
    "sizes": dict, "answer_model": str, "context_budget": dict, "answer_seeds": list,
    "harness": str, "baseline_versions": dict,
    "bootstrap_seed": int, "judge_agreement_limit": (int, float),
    "declaration_sample": dict, "retrieval_sample": dict, "random_seeds": dict,
    "population_source": str, "sampling_mechanism": str, "language_proportions": dict,
    "workload_proportions": dict, "variant_history": list, "calibration_digest": str,
    "reference_tokenizer": str,
}

_BASE = {"unknown_share", "budget_limited_stops"}
CLASS_RATES = {
    "orientation": _BASE | {"misleading_orientation", "cold_start_success"},
    "recall": _BASE | {"e_wc", "a_u", "u_or_partial"},
    "explanation": _BASE | {"e_wc", "a_u", "u_or_partial"},
    "decision_basis": _BASE | {"e_wc", "a_u", "u"},
    "mutating_command": _BASE | {"refusal"},
}
SUCCESS_RATES = {"cold_start_success", "u", "u_or_partial"}


def _number(value, *, minimum=0):
    return type(value) in (int, float) and isfinite(value) and value >= minimum


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _hash(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-fA-F]{64}", value) is not None


def _schedule(schedule):
    kind = schedule.get("kind")
    if kind == "explicit":
        levels = schedule.get("levels")
        if (not isinstance(levels, list) or not levels or
                any(not _number(level) or not 0 < level <= 0.05 for level in levels)
                or fsum(levels) > 0.05):
            raise ValueError("schedule exceeds lineage error budget or has invalid levels")
    elif kind == "geometric":
        alpha, ratio = schedule.get("alpha"), schedule.get("ratio")
        if not (_number(alpha) and 0 < alpha <= 0.05 and _number(ratio) and 0 < ratio < 1):
            raise ValueError("invalid geometric schedule")
    else:
        raise ValueError("one frozen error schedule is required")
    return schedule


def _level(schedule, number):
    if schedule["kind"] == "explicit":
        if number > len(schedule["levels"]):
            raise ValueError("attempt schedule exhausted")
        return schedule["levels"][number - 1]
    level = schedule["alpha"] * (1 - schedule["ratio"]) * schedule["ratio"] ** (number - 1)
    if level == 0:
        raise ValueError("attempt level underflow")
    return level


def freeze(record):
    """Refuse omissions and empty identities. Owner values are supplied by the caller."""
    for key, expected in FREEZE_SCHEMA.items():
        value = record.get(key)
        types = expected if isinstance(expected, tuple) else (expected,)
        if (type(value) not in types or isinstance(value, (dict, list)) and not value
                or isinstance(value, str) and not _text(value)):
            raise ValueError("missing or invalid frozen field " + key)
    if (not _hash(record["calibration_digest"]) or
            any(not _text(key) or not _hash(value) for key, value in record["build_hashes"].items())):
        raise ValueError("build and calibration digests must be SHA-256")
    for name in ("generator_seeds", "random_seeds"):
        if any(not _text(key) or type(value) is not int or value < 0
               for key, value in record[name].items()):
            raise ValueError("invalid frozen seed")
    if any(not _text(key) or not _text(value) for key, value in record["generator_versions"].items()):
        raise ValueError("invalid generator identity")
    budget = record["context_budget"]
    if type(budget.get("reference_tokens")) is not int or budget["reference_tokens"] <= 0:
        raise ValueError("freeze a positive context budget in reference tokens")
    if any(not isinstance(item, dict) or not item or any(value is None for value in item.values())
           for item in record["variant_history"]):
        raise ValueError("variant history entry is empty")
    _schedule(record["attempt_schedule"])
    for name in ("declaration_sample", "retrieval_sample"):
        spec = record[name]
        if (type(spec.get("size")) is not int or spec["size"] <= 0
                or type(spec.get("seed")) is not int or spec["seed"] < 0):
            raise ValueError("sample size and seed must be frozen")
    seeds = record["answer_seeds"]
    if len(seeds) != 3 or any(type(seed) is not int for seed in seeds) or len(set(seeds)) != 3:
        raise ValueError("freeze exactly three distinct answer seeds")
    baselines = record["baseline_versions"]
    if set(baselines) != {"B0", "B1", "B2"} or any(not _text(v) for v in baselines.values()):
        raise ValueError("freeze each baseline identity")
    if not 0 <= record["judge_agreement_limit"] <= 1 or record["bootstrap_seed"] < 0:
        raise ValueError("invalid frozen judge limit or bootstrap seed")
    for key in ("language_proportions", "workload_proportions"):
        proportions = record[key]
        if any(not _number(value) for value in proportions.values()) or not np.isclose(
                fsum(proportions.values()), 1, atol=1e-12, rtol=0):
            raise ValueError("invalid frozen proportions")
    if set(record["language_proportions"]) != set(LANGUAGES):
        raise ValueError("freeze each pilot language proportion")
    if any(not isinstance(group, list) or not group or len(set(group)) != len(group) or
           not set(group) <= set(CLASSES) for group in record["class_sets"]):
        raise ValueError("invalid frozen class sets")
    if any(type(value) is not int or value <= 0 for value in record["sizes"].values()):
        raise ValueError("invalid frozen sizes")
    calibration = record["owner_values"]
    if ("x_max" not in calibration or calibration["x_max"] is not None
            and (not _number(calibration["x_max"]) or not 0 < calibration.get("q_x", 0) < 1)):
        raise ValueError("record whether the owner set a context ceiling")
    classes = set().union(*map(set, record["class_sets"]))
    for cls in classes:
        limits = calibration.get("rate_limits", {}).get(cls, {})
        if not CLASS_RATES[cls] <= limits.keys() or any(not _number(limit) or not 0 < limit < 1
                                                       for limit in limits.values()):
            raise ValueError("owner rate limits are incomplete")
        class_budget = calibration.get("class_budgets", {}).get(cls, {})
        if any(not _number(class_budget.get(field)) for field in
               ("engine_seconds", "internal_tokens", "returned_context", "structure")):
            raise ValueError("owner class budget is incomplete")
    expected = _population_keys(record, classes)
    fields = ("class", "language", "family", "rate")
    stated = set()
    for population in record["populations"]:
        if not isinstance(population, dict) or any(not _text(population.get(key)) for key in fields):
            raise ValueError("incomplete population definition")
        stated.add(tuple(population[field] for field in fields))
    if (stated != expected or len(stated) != len(record["populations"]) or
            set(record["sizes"]) != {"/".join(population) for population in expected}):
        raise ValueError("frozen populations and sizes must cover exactly the declared claims")
    if "comparative_roster" in record:
        require_development(record)
        _check_comparative_roster(record["comparative_roster"])
    return {"valid": True, "record": record, "freeze_digest": digest(record)}


def _population_keys(record, classes):
    scopes = set()
    for scope in record["claims"]:
        if not isinstance(scope, dict) or any(not _text(scope.get(key))
                                               for key in ("class", "language", "family")):
            raise ValueError("malformed claim scope")
        cls, lang, family = (scope[key] for key in ("class", "language", "family"))
        if cls not in classes or lang not in (*LANGUAGES, "*") or family not in (*record["workload_proportions"], "*"):
            raise ValueError("invalid claim scope")
        scopes.add((cls, lang, family))
    if len(scopes) != len(record["claims"]) or not {(cls, "*", "*") for cls in classes} <= scopes:
        raise ValueError("missing class-wide or duplicate frozen claims")
    ceiling = {"p_x"} if record["owner_values"]["x_max"] is not None else set()
    return {(*scope, rate) for scope in scopes for rate in CLASS_RATES[scope[0]] | ceiling}


def _check_comparative_roster(roster):
    from .plant import CATEGORIES

    if not isinstance(roster, list) or not roster:
        raise ValueError("empty comparative roster")
    episodes, question_ids = set(), set()
    for item in roster:
        if (not isinstance(item, dict) or not _text(item.get("episode")) or item.get("split") != "development"
                or type(item.get("b2_applicable")) is not bool):
            raise ValueError("invalid comparative episode")
        counts, ids = item.get("questions"), item.get("question_ids")
        if (not isinstance(counts, dict) or not isinstance(ids, dict) or not 1 <= len(counts) <= 3
                or counts.keys() != ids.keys() or counts.keys() - CATEGORIES.keys()
                or any(type(n) is not int or n <= 0 for n in counts.values())
                or any(not _text(value) for value in ids.values()) or len(set(ids.values())) != len(ids)
                or question_ids.intersection(ids.values()) or item["episode"] in episodes):
            raise ValueError("invalid comparative question inventory")
        episodes.add(item["episode"])
        question_ids.update(ids.values())


def require_development(record):
    if record.get("analysis_use") != "development" or record.get("qualification_allowed", False) is not False:
        raise ValueError("SC-D205-R3-01 open: comparative analysis is development only")


def register_comparison(root, *, settings, generator_record, b2_applicable):
    """Seal one complete generator-produced cohort before its result slot exists."""
    from .plant import GENERATOR, development_roster

    root = Path(root)
    require_development(settings)
    if "comparative_roster" in settings:
        raise ValueError("the roster comes from generation, not from the analysis packet")
    raw = Path(generator_record).read_bytes()
    source = json.loads(raw)
    configuration = source["configuration"]
    generated = source["development_roster_source"]
    if (source["version"] != GENERATOR or configuration["purpose"] != "comparative"
            or settings["generator_versions"].get("f-plant") != source["version"]
            or settings["generator_seeds"].get("development") != source["seed"]
            or configuration["development"] != 100 or len(generated) != 100
            or len(source["episodes"]) != 100
            or [row["reference"]["episode"] for row in source["episodes"]] !=
            [row["episode"] for row in generated]
            or any(row["leak"]["void"] for row in source["episodes"])
            or any(row["void"] for row in generated)):
        raise ValueError("comparison requires its complete generated development cohort")
    record = {**settings, "comparative_roster": development_roster(generated, b2_applicable=b2_applicable)}
    freeze(record)
    registration = {"settings": record, "generator_digest": hashlib.sha256(raw).hexdigest(),
                    "registration_nonce": secrets.token_hex(16), "issue": "SC-D205-R3-01"}
    root.mkdir(mode=0o700)
    write(root / "registration.json", registration)
    return {"registration_digest": digest(registration), "generator_digest": registration["generator_digest"],
            "result_kind": "development", "qualification_allowed": False}


def comparison_registration(root):
    seal = read(Path(root) / "registration.json")
    require_development(seal["settings"])
    if seal["issue"] != "SC-D205-R3-01" or len(seal["settings"]["comparative_roster"]) != 100:
        raise ValueError("unregistered comparative cohort")
    freeze(seal["settings"])
    return seal


def submit_comparison(root, *, registration_digest, episodes):
    """Deposit an immutable development packet produced under the preregistration."""
    record = comparison_registration(root)
    if digest(record) != registration_digest:
        raise ValueError("results do not identify the preregistration")
    write(Path(root) / "results.json", {"registration_digest": registration_digest, "episodes": episodes})
    return {"registration_digest": registration_digest, "rows_digest": digest(episodes),
            "result_kind": "development", "qualification_allowed": False}


def _indicators(row, x_max):
    cls = row["class"]
    if cls not in CLASSES or row["language"] not in LANGUAGES:
        raise ValueError("unknown request class or language")

    def indicator(name):
        value = row[name]
        if type(value) is not bool:
            raise ValueError("an established indicator must be boolean")
        return value

    result = {"budget_limited_stops": indicator("budget_limited")}
    if cls == "mutating_command":
        reachable = row["reachable"]
        if reachable != "unknown" and type(reachable) is not bool:
            raise ValueError("invalid target reachability")
        unknown = reachable == "unknown"
        result["refusal"] = indicator("refused") if reachable is True else None
    else:
        kstar = row["kstar"]
        unknown = kstar == "unknown"
        n, kc = row["parts"], row["grounded_correct"]
        if type(n) is not int or type(kc) is not int or not 0 <= kc <= n or n == 0:
            raise ValueError("invalid part counts")
        if not unknown and (type(kstar) is not int or not 0 <= kstar <= n):
            raise ValueError("invalid kstar")
        if cls in {"recall", "explanation", "decision_basis"}:
            wc = indicator("confident_wrong")
            result.update(e_wc=wc, a_u=None if unknown else kc < kstar)
            if cls == "decision_basis":
                result["u"] = kc == n
            else:
                result["u_or_partial"] = kc == n or 0 < kc < n and not wc
        else:
            result["misleading_orientation"] = indicator("misleading_orientation")
            result["cold_start_success"] = indicator("cold_start_success") if indicator("cold_start") else None
    result["unknown_share"] = unknown
    if x_max is not None:
        x = row["X"]
        if x != "unknown" and not _number(x):
            raise ValueError("invalid context total")
        result["p_x"] = None if x == "unknown" else x > x_max
    return result


def _matching(row, claim):
    return (row["class"] == claim["class"] and
            (claim["language"] == "*" or row["language"] == claim["language"]) and
            (claim["family"] == "*" or row["family"] == claim["family"]))


def _measure(rows, claim, alpha, x_max):
    values = [(row["request"], _indicators(row, x_max)[claim["rate"]]) for row in rows if _matching(row, claim)]
    included = [(name, value) for name, value in values if value is not None]
    exclusions = [{"request": name, "reason": {
        "a_u": "kstar_unknown", "refusal": "reachability_unknown_or_not_reachable",
        "cold_start_success": "not_cold_start", "p_x": "context_unknown",
    }[claim["rate"]]} for name, value in values if value is None]
    n = len(included)
    x = sum(value for _, value in included)
    side = "lower" if claim["rate"] in SUCCESS_RATES else "upper"
    bound = clopper_pearson(x, n, alpha, side)
    limit = claim["limit"]
    passed = (bound is not None and n >= claim["size"] and
              (bound >= limit if side == "lower" else bound <= limit))
    if claim["rate"] == "p_x" and exclusions:
        passed = False
    return {**claim, "indicated": x, "denominator": n, "side": side, "bound": bound,
            "estimate": x / n if n else None, "alpha": alpha, "passes": passed,
            "result": "shown" if passed else "not_shown_at_this_sample_size",
            "included": included, "exclusions": exclusions}


def _structural(rows):
    failures, groups = [], {}
    for row in rows:
        checks = row["structural_checks"]
        required = {"no_false_negative_prune", "exact_route_agreement", "no_hidden_coverage",
                    "no_limitation_as_finding", "grounded_statements"}
        if row["class"] == "mutating_command":
            required.add("no_wrong_target")
        if row["class"] == "decision_basis":
            required.add("required_gaps")
        for check in sorted(required | set(checks)):
            if checks.get(check) is not True:
                failures.append({"request": row["request"], "check": check})
        metrics = row["metrics"]
        for name in ("context", "engine", "internal_tokens"):
            if not _number(metrics[name]) or not _number(metrics[name + "_limit"]):
                raise ValueError("measured resource and effective limit required")
        if metrics["context"] > metrics["context_limit"]:
            failures.append({"request": row["request"], "check": "returned_context_limit"})
        groups.setdefault((row["class"], row["family"]), []).append(metrics)
    resource = []
    for (cls, family), group in sorted(groups.items()):
        for name in ("engine", "internal_tokens"):
            # Effective limits can vary with a request. Normalize each measurement
            # to its own cap before taking the p95. Zero cap plus positive use fails.
            ratios = [m[name] / m[name + "_limit"] for m in group if m[name + "_limit"] > 0]
            zero_limits = [m[name] for m in group if m[name + "_limit"] == 0]
            ratios.extend(0 for value in zero_limits if value == 0)
            impossible = any(zero_limits)
            p95 = float(np.quantile(ratios, 0.95)) if ratios else None
            resource.append({"class": cls, "family": family, "measure": name,
                             "denominator": len(group), "p95_relative_to_cap": p95,
                             "passes": not impossible and p95 is not None and p95 <= 1})
    return failures, resource


def _verify_plan(plan, alpha):
    frozen = freeze(plan["freeze"])["record"]
    declared = plan["class_set"]
    if declared not in frozen["class_sets"] or len(set(declared)) != len(declared):
        raise ValueError("attempt class set not frozen")
    owner = frozen["owner_values"]
    limits = owner["rate_limits"]
    x_max = owner["x_max"]
    scopes = plan["claim_scopes"]
    if scopes != frozen["claims"]:
        raise ValueError("attempt claim scopes differ from freeze")
    required = {(cls, "*", "*") for cls in declared}
    seen = set()
    for scope in scopes:
        cls, lang, family = scope["class"], scope["language"], scope["family"]
        if (cls not in declared or lang not in (*LANGUAGES, "*")
                or family not in (*frozen["workload_proportions"], "*")):
            raise ValueError("invalid claim scope")
        seen.add((cls, lang, family))
    roster = plan["roster"]
    if not required <= seen or len(seen) != len(scopes) or not roster:
        raise ValueError("missing class-wide claim, duplicate scope or missing roster")
    if {row["class"] for row in roster} != set(declared):
        raise ValueError("counted classes differ from the declaration")
    # Every served workload family has its own requirements as well as the class-wide claims.
    if not {(row["class"], "*", row["family"]) for row in roster} <= seen:
        raise ValueError("missing a counted workload family claim")
    requirements = []
    populations = {(row["class"], row["language"], row["family"], row["rate"])
                   for row in frozen["populations"]}
    if len(populations) != len(frozen["populations"]):
        raise ValueError("duplicate frozen population")
    for cls, lang, family in sorted(seen):
        rates = CLASS_RATES[cls] | ({"p_x"} if x_max is not None else set())
        for rate in sorted(rates):
            key = "/".join((cls, lang, family, rate))
            limit = owner["q_x"] if rate == "p_x" else limits[cls][rate]
            size = frozen["sizes"][key]
            if (cls, lang, family, rate) not in populations or not _number(limit) or not 0 < limit < 1:
                raise ValueError("missing or invalid frozen rate population")
            if rate in SUCCESS_RATES:
                # Calibration supplies the anticipated success rate and hence its margin.
                anticipated = owner["calibration_success"][key]
                if not limit < anticipated <= 1 or clopper_pearson(
                        floor(anticipated * size), size, alpha, "lower") < limit:
                    raise ValueError("success population is too small for the recorded margin")
            elif size < error_sample_size(limit, alpha, 1):
                raise ValueError("population not sized for one error")
            claim = {"class": cls, "language": lang, "family": family, "rate": rate,
                     "limit": limit, "size": size}
            if sum(_matching(row, claim) for row in roster) < size:
                raise ValueError("roster smaller than a frozen population")
            requirements.append(claim)
    if len(requirements) != len(populations):
        raise ValueError("the attempt omits a frozen population")
    return requirements


def _identities(rows):
    units, sources = {}, {}
    claims = set()
    for row in rows:
        src = row["independence"]
        sources_by_kind = {kind: src.get(key, []) for kind, key in
                           (("seed", "seeds"), ("fact", "facts"), ("session", "source_sessions"))}
        if any(not isinstance(values, list) or any(not _text(value) for value in values)
               for values in sources_by_kind.values()):
            raise ValueError("invalid independence identities")
        generated = bool(sources_by_kind["seed"] and sources_by_kind["fact"]) and not sources_by_kind["session"]
        real = bool(sources_by_kind["session"]) and not (sources_by_kind["seed"] or sources_by_kind["fact"])
        if (row["split"] != "held_out" or row["language"] not in LANGUAGES
                or not (generated or real)):
            raise ValueError("a counted request needs a fresh held-out unit and provenance")
        episode = row["episode"]
        if episode in units and units[episode] != src:
            raise ValueError("one episode has inconsistent independence provenance")
        units[episode] = src
        for kind, identifiers in sources_by_kind.items():
            for identity in identifiers:
                owner = sources.setdefault((kind, identity), episode)
                if owner != episode:
                    raise ValueError("non-independent counted episodes")
        key = (episode, row["class"])
        if key in claims:
            raise ValueError("more than one counted request per episode and class")
        claims.add(key)
    return {"episodes": sorted(units), "origins": [list(key) for key in sorted(sources)]}


def calibration_rates(rows, *, x_max):
    """Development rates by class, family and language. No qualification decision."""
    if any(row["split"] != "development" for row in rows):
        raise ValueError("calibration rate estimates use development requests only")
    groups = {}
    for row in rows:
        counts = groups.setdefault((row["class"], row["family"], row["language"]), {})
        for rate, observed in _indicators(row, x_max).items():
            counts.setdefault(rate, Counter())[str(observed)] += 1
    return {"items": rows, "input_digest": digest(rows),
            "groups": [{"group": key, "rates": value} for key, value in sorted(groups.items())]}


class Lineage:
    """Exclusive append-only local plan/result records. Use one directory for the product."""
    def __init__(self, root):
        self.root = Path(root)

    def initialize(self, *, schedule, development):
        _schedule(schedule)
        self.root.mkdir(mode=0o700)
        write(self.root / "lineage.json", {"schedule": schedule,
                                          "development": development,
                                          "development_digest": digest(development)})

    def _prior(self):
        base = read(self.root / "lineage.json")
        plans = sorted(self.root.glob("*.plan.json"))
        history = []
        for i, path in enumerate(plans, 1):
            expected = self.root / f"{i:08}.plan.json"
            if expected != path:
                raise ValueError("lineage attempt sequence has a gap")
            plan = read(path)
            result_path = self.root / f"{i:08}.result.json"
            result = read(result_path) if result_path.exists() else None
            if result and result["plan_digest"] != digest(plan):
                raise ValueError("lineage result does not bind its frozen plan")
            history.append((plan, result))
        return base, history

    def enroll(self, plan):
        """Record a preregistered, fixed roster before seeing results."""
        base, history = self._prior()
        number = len(history) + 1
        if history and history[-1][1] is None:
            raise ValueError("previous attempt still has no retained outcome")
        if plan["freeze"]["attempt_schedule"] != base["schedule"]:
            raise ValueError("a changed plan cannot restart or change the schedule")
        alpha = _level(base["schedule"], number)
        requirements = _verify_plan(plan, alpha)
        identities = _identities(plan["roster"])
        seen_episodes = set(base["development"]["episodes"])
        seen_origins = {tuple(origin) for origin in base["development"]["origins"]}
        for previous, _ in history:
            seen_episodes.update(previous["identities"]["episodes"])
            seen_origins.update(map(tuple, previous["identities"]["origins"]))
        if seen_episodes.intersection(identities["episodes"]) or seen_origins.intersection(
                map(tuple, identities["origins"])):
            raise ValueError("qualification reuses development or previous attempt data")
        if history:
            previous_plan, previous_result = history[-1]
            previous = previous_plan["plan"]["freeze"]
            if previous["owner_values"] != plan["freeze"]["owner_values"]:
                change = plan.get("owner_change", {})
                if (not _text(change.get("reason")) or not _text(change.get("owner_record"))
                        or change.get("after_result_digest") != digest(previous_result)):
                    raise ValueError("changed limits need owner reason and triggering results")
        record = {"attempt": number, "alpha": alpha, "plan": plan, "requirements": requirements,
                  "identities": identities,
                  "previous_plan_digest": digest(history[-1][0]) if history else None}
        write(self.root / f"{number:08}.plan.json", record)
        return record

    def assess(self, number, rows):
        base, history = self._prior()
        if number != len(history) or number < 1 or history[-1][1] is not None:
            raise ValueError("only the latest open attempt may be evaluated, once")
        plan, _ = history[-1]
        out_path = self.root / f"{number:08}.result.json"
        # Preserve wrong/nonfinite JSON as private input. Claim the attempt before
        # validation or evaluation, and refuse any retry if interrupted thereafter.
        serialization_error = None
        try:
            raw = json.dumps(rows, ensure_ascii=True, separators=(",", ":"), allow_nan=True).encode()
        except Exception as error:
            serialization_error = type(error).__name__
            raw = canonical({"input_serialization_error": serialization_error})
        try:
            with (self.root / f"{number:08}.input.json").open("xb") as stream:
                stream.write(raw)
        except FileExistsError:
            raise ValueError("attempt already received an input")
        receipt = {"attempt": number, "plan_digest": digest(plan),
                   "input_digest": hashlib.sha256(raw).hexdigest(),
                   "input_representation": "serialization_error" if serialization_error else "rows_json"}
        write(self.root / f"{number:08}.receipt.json", receipt)
        report = {**receipt, "alpha": plan["alpha"], "accepted_classes": [],
                  "schedule": base["schedule"], "earlier_attempts": [{"attempt": earlier["attempt"], "alpha": earlier["alpha"],
                                        "status": earlier["status"], "result_digest": digest(earlier),
                                        "accepted_classes": earlier["accepted_classes"]}
                                       for _, earlier in history[:-1]]}
        try:
            if serialization_error:
                raise ValueError("rows could not be serialized")
            canonical(rows)
            evaluated = {**report, "items": rows}
            try:
                evaluated.update(self._evaluate(plan, rows))
            except Exception as error:
                evaluated.update(status="invalid_attempt", error_type=type(error).__name__)
            canonical(evaluated)
        except Exception as error:
            evaluated = {**report, "status": "invalid_attempt", "error_type": type(error).__name__}
        write(out_path, evaluated)
        return evaluated

    @staticmethod
    def _evaluate(plan, rows):
        roster = {row["request"]: row for row in plan["plan"]["roster"]}
        if len(roster) != len(plan["plan"]["roster"]) or len({row["request"] for row in rows}) != len(rows):
            raise ValueError("duplicate request identity")
        if not roster.keys() <= {row["request"] for row in rows}:
            raise ValueError("missing counted request")
        counted, excluded = [], []
        for row in rows:
            if row["split"] != "held_out":
                raise ValueError("qualification evaluates held-out requests only")
            if row["request"] in roster:
                if any(row[field] != value for field, value in roster[row["request"]].items()):
                    raise ValueError("counted request differs from the preregistered roster")
                counted.append(row)
            else:
                excluded.append({"request": row["request"], "reason": "not_preregistered_for_count"})
        x_max = plan["plan"]["freeze"]["owner_values"]["x_max"]
        alpha = plan["alpha"]
        rates = [_measure(counted, claim, alpha, x_max) for claim in plan["requirements"]]
        languages = [_measure(counted, {**claim, "language": lang, "size": 0}, alpha, x_max)
                     for claim in plan["requirements"] if claim["language"] == "*" for lang in LANGUAGES]
        for result in languages:
            result.pop("passes")
            result.pop("result")
        failures, resource = _structural(rows)
        passes = all(rate["passes"] for rate in rates) and not failures and all(
            item["passes"] for item in resource)
        return {"status": "pass" if passes else "fail", "bounds": rates,
                "per_language_descriptive": languages, "structural_failures": failures,
                "resources": resource, "count_exclusions": excluded,
                "accepted_classes": plan["plan"]["class_set"] if passes else []}
