"""Freeze records and one joint qualification lineage (Evidence §§6.2, 6.5, D2 §10.6)."""
from __future__ import annotations

from collections import Counter
from contextlib import contextmanager
from fractions import Fraction
import hashlib
import json
from math import floor, fsum, isfinite, log
from pathlib import Path
import re
import secrets

import numpy as np

from .analysis import (BENCH_QUERY_KINDS, METHOD, check_answer_seeds,
                       clopper_pearson, error_sample_size)
from .records import CLASSES, LANGUAGES, canonical, digest, parse_packet, read, unique_index, write, write_bytes

PROFILE_AUTHORITY = {
    "D-243": "8036b95f20c842ccba42a077ddf1d82751d4fc232ca1737e30828fd0da374971",
    "D-244": "19d63eaaef4010f7a0850829980285dc62224fe6bb905f587cb7fb3be0e85c43",
}

FREEZE_SCHEMA = {
    "d4_revision": str, "evidence_revision": str, "profile_revision": str,
    "build_hashes": dict, "configuration_revision": str, "generator_versions": dict,
    "generator_seeds": dict, "rubric": str, "judge": str, "owner_values": dict,
    "attempt_schedule": dict, "class_sets": list, "claims": list, "populations": list,
    "sizes": dict, "answer_model": str, "context_budget": dict, "answer_seeds": list,
    "harness": str, "baseline_versions": dict,
    "study_lineage": str, "attempt_number": int, "attempt_level": (int, float, str),
    "judge_agreement_limit": (int, float),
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


def _check_attempt(record):
    schedule = _schedule(record["attempt_schedule"])
    number = record["attempt_number"]
    if not _text(record["study_lineage"]) or type(number) is not int or number < 1:
        raise ValueError("freeze the lineage and positive attempt number")
    if schedule["kind"] == "explicit":
        levels = list(map(lambda level: Fraction(str(level)), schedule["levels"]))
        if sum(levels) > Fraction(1, 20) or number > len(levels):
            raise ValueError("invalid exact error schedule or attempt")
        level = levels[number - 1]
    else:
        ratio = Fraction(str(schedule["ratio"]))
        level = Fraction(str(schedule["alpha"])) * (1 - ratio) * ratio ** (number - 1)
    if Fraction(str(record["attempt_level"])) != level:
        raise ValueError("attempt level does not match the frozen schedule")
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
    _check_attempt(record)
    for name in ("declaration_sample", "retrieval_sample"):
        spec = record[name]
        if (type(spec.get("size")) is not int or spec["size"] <= 0
                or type(spec.get("seed")) is not int or spec["seed"] < 0):
            raise ValueError("sample size and seed must be frozen")
    check_answer_seeds(record["answer_seeds"])
    baselines = record["baseline_versions"]
    if set(baselines) != {"B0", "B1", "B2"} or any(not _text(v) for v in baselines.values()):
        raise ValueError("freeze each baseline identity")
    if not 0 <= record["judge_agreement_limit"] <= 1:
        raise ValueError("invalid frozen judge limit")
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
    if record.get("analysis_use") != "development":
        require_eligible_generators(record["generator_versions"].values())
    if "comparative_roster" in record:
        use = _comparison_use(record)
        _check_comparative_roster(record["comparative_roster"], "held_out" if use == "qualification" else "development")
        if use == "qualification":
            _qualifying_comparison_freeze(record)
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


def _check_comparative_roster(roster, split):
    from .plant import CATEGORIES

    if not isinstance(roster, list) or not roster:
        raise ValueError("empty comparative roster")
    episodes, question_ids = set(), set()
    for item in roster:
        if (not isinstance(item, dict) or not _text(item.get("episode")) or item.get("split") != split
                or type(item.get("b2_applicable")) is not bool):
            raise ValueError("invalid comparative episode")
        counts, ids = item.get("questions"), item.get("question_ids")
        if (not isinstance(counts, dict) or not isinstance(ids, dict) or not 1 <= len(counts) <= 3
                or counts.keys() != ids.keys() or counts.keys() - CATEGORIES.keys()
                or any(type(n) is not int or n <= 0 for n in counts.values())
                or any(not _text(value) for value in ids.values()) or len(set(ids.values())) != len(ids)
                or question_ids.intersection(ids.values()) or item["episode"] in episodes):
            raise ValueError("invalid comparative question inventory")
        if split == "held_out" and (type(item.get("absent_categories")) is not list
                                    or len(set(item["absent_categories"])) != len(item["absent_categories"])
                                    or not set(item["absent_categories"]) <= counts.keys()):
            raise ValueError("missing or invalid held-out absence inventory")
        episodes.add(item["episode"])
        question_ids.update(ids.values())


def _comparison_use(record):
    use = record.get("analysis_use")
    if use not in ("development", "qualification") or (
            "qualification_allowed" in record and record["qualification_allowed"] is not (use == "qualification")):
        raise ValueError("invalid analysis use")
    return use


def _development_identities(development):
    if not isinstance(development, dict) or set(development) != {"episodes", "origins"}:
        raise ValueError("record earlier development episodes and origins")
    episodes, origins = development["episodes"], development["origins"]
    if (not isinstance(episodes, list) or any(not _text(episode) for episode in episodes)
            or not isinstance(origins, list) or any(
                not isinstance(origin, (tuple, list)) or len(origin) != 2
                or origin[0] not in ("seed", "fact", "session") or not _text(origin[1]) for origin in origins)):
        raise ValueError("invalid development episode or origin identity")
    unique_index(episodes, lambda episode: episode, "development episode")
    unique_index(origins, tuple, "development origin")


class RefusedSubmission(ValueError):
    pass


@contextmanager
def _submission(root, operation, packet):
    """Keep submitted measurements separately from the single accepted slot."""
    archive = Path(root) / "submissions"
    archive.mkdir(mode=0o700, exist_ok=True)
    try:
        raw = json.dumps(packet, ensure_ascii=True, separators=(",", ":"), allow_nan=True).encode()
    except (TypeError, ValueError):
        raw = repr(packet).encode("utf-8", errors="backslashreplace")
    name = f"{operation}-{hashlib.sha256(raw).hexdigest()}"
    try:
        write_bytes(archive / f"{name}.input.json", raw)
    except FileExistsError:
        pass  # The same bytes already have a private receipt.
    try:
        yield raw
        canonical(packet)
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        detail = f"missing field {error.args[0]!r}" if isinstance(error, KeyError) else str(error)
        try:
            write(archive / f"{name}.refusal.json", {"operation": operation, "reason": detail})
        except FileExistsError:
            pass
        raise RefusedSubmission(f"{operation}: {detail}") from error


def initialize_paired_lineage(root, *, study_lineage, kind, attempt_schedule, development):
    if not _text(study_lineage) or kind not in {"comparative", "bench"}:
        raise ValueError("name the comparative or bench lineage")
    _schedule(attempt_schedule)
    _development_identities(development)
    root = Path(root)
    state = {"study_lineage": study_lineage, "kind": kind, "attempt_schedule": attempt_schedule,
             "development": development}
    identity = digest(state)
    root.mkdir(mode=0o700)
    write(root / "lineage.json", state)
    return {"lineage_digest": identity}


def _paired_history(root, record, kind, identities):
    """Bind incremental attempts and reject data used earlier in this lineage."""
    base = read(root.parent / "lineage.json")
    number = record["attempt_number"]
    if (base["kind"] != kind or base["study_lineage"] != record["study_lineage"]
            or base["attempt_schedule"] != record["attempt_schedule"]
            or root.name != f"{number:08d}"):
        raise ValueError("attempt does not belong to this fixed study lineage")
    seen = set(base["development"]["episodes"])
    origins = set(map(tuple, base["development"]["origins"]))
    history = []
    if number > 1:
        from .analysis import bench_comparative, comparative

        evaluate = comparative if kind == "comparative" else bench_comparative
        previous_root = root.parent / f"{number - 1:08d}"
        if not (previous_root / "assessment.json").is_file():
            raise ValueError("earlier paired attempt has no retained assessment")
        evaluate(previous_root)
    for earlier in range(1, number):
        previous_root = root.parent / f"{earlier:08d}"
        previous = read(previous_root / "registration.json")
        assessment = read(previous_root / "assessment.json")
        if (previous["kind"] != kind or _comparison_use(previous["settings"]) != "qualification"
                or assessment["registration_digest"] != digest(previous)):
            raise ValueError("earlier assessment is not bound to a qualifying registration")
        seen.update(previous["identities"]["episodes"])
        origins.update(map(tuple, previous["identities"]["origins"]))
        history.append({"attempt": earlier, "status": assessment["status"],
                        "registration_digest": digest(previous), "assessment_digest": digest(assessment)})
    if seen.intersection(identities["episodes"]) or origins.intersection(map(tuple, identities["origins"])):
        raise ValueError("paired attempt reuses previous or development units")
    return history


class IneligibleGenerator(ValueError):
    reason = "generator_text_requirements_unmet"


def require_eligible_generators(versions):
    # None has the reviewed phrasings of evidence 1.90 §6.6 for each kind of statement (F-16C1-R4-02).
    if any(version in ("f-plant/3", "f-plant/4", "f-plant/5") for version in versions):
        raise IneligibleGenerator("no f-plant version up to 5 meets every text rule of evidence §6.6")


def _validation_conditions():
    from .plant import CATEGORIES

    return {"improvement": Fraction(0),
            **{f"overall/{baseline}": Fraction(1, 20) for baseline in ("B0", "B1", "B2")},
            **{f"{category}/{baseline}": Fraction(1, 5)
               for category in CATEGORIES for baseline in ("B0", "B1", "B2")}}


def _check_boundary_result(result, *, condition, margin, alpha, n, generator):
    from .analysis import LOG_GUARD, _boundary_draws, _boundary_populations, _exact

    if (result.get("passes") is not True or result.get("method") != METHOD
            or result.get("generator") != generator or result.get("alpha") != _exact(alpha)
            or result.get("condition") != condition or result.get("margin") != _exact(margin)
            or type(result.get("unit_count")) is not int or result["unit_count"] != n
            or type(result.get("seed")) is not int):
        raise ValueError("validation result differs from the planned condition, size, level or generator")
    populations, panels = result["populations"], result["reports"]
    if set(panels) != set(populations) or result.get("population_digest") != digest(populations):
        raise ValueError("validation results must cover the exact three boundary populations")
    threshold = log(alpha.denominator) - log(alpha.numerator) + LOG_GUARD
    for name, values, weights in _boundary_populations(populations, margin):
        panel = panels[name]
        items = panel["items"]
        if (len(items) < 20000 or panel["n"] != len(items)
                or any(type(row["rejected"]) is not bool or len(row["indices"]) != n
                       or not _number(row["max_log_k"]) or row["rejected"] != (row["max_log_k"] >= threshold)
                       or any(type(i) is not int or not 0 <= i < len(values) for i in row["indices"])
                       for row in items)):
            raise ValueError("boundary validation needs at least 20,000 complete draws per population")
        draws = _boundary_draws(weights, n, result["seed"], name, len(items))
        if any(row["indices"] != draw for row, draw in zip(items, draws, strict=True)):
            raise ValueError("boundary draw identities or order differ from the recorded seed")
        count = sum(row["rejected"] for row in items)
        upper = clopper_pearson(count, len(items), 0.01, "upper")
        if (panel["rejections"] != count or panel["upper_99"] != upper
                or upper > float(alpha) or panel["passes"] is not True):
            raise ValueError("boundary validation exceeds the planned level or has inconsistent counts")


def _check_analysis_validation(record, result, alpha):
    conditions = _validation_conditions()
    plan, observed = record.get("validation_plan", {}), result.get("conditions", {})
    if conditions.keys() != plan.keys() or plan.keys() != observed.keys():
        raise ValueError("bind validation for every planned comparison condition")
    if result.get("controls") != {"improvement": "pass", "decrease": "fail", "null": "inconclusive"}:
        raise ValueError("report the three fixed analysis control dispositions")
    gate = result.get("whole_gate", {})
    if (type(gate.get("samples")) is not int or type(gate.get("passes")) is not int
            or not 0 <= gate["passes"] <= gate["samples"] or gate["samples"] < 1):
        raise ValueError("report the descriptive whole-gate counts")
    generator = record["generator_versions"]["f-plant"]
    for name, reports in observed.items():
        sizes, margin = plan[name], conditions[name]
        if (type(sizes) is not list or not sizes or any(type(n) is not int or not 30 <= n <= 200 for n in sizes)
                or len(set(sizes)) != len(sizes) or (margin != Fraction(1, 5) and sizes != [200])
                or sorted(row["unit_count"] for row in reports) != sorted(sizes)):
            raise ValueError(f"validation sizes differ from the planned sizes: {name}")
        for report in reports:
            _check_boundary_result(report, condition=name, margin=margin, alpha=alpha,
                                   n=report["unit_count"], generator=generator)


def _check_prerequisite_disposition(name, result, generator):
    expected = {"planning_shown_to_owner": "shown", "generator_human_audit": "approved",
                "invariant_suite": "pass", "independence": "established"}
    if (result.get("kind") != name or result.get("disposition") != expected[name]
            or not _text(result.get("recorded_by")) or not _hash(result.get("evidence_digest"))):
        raise ValueError(f"missing typed pre-freeze disposition: {name}")
    if name == "generator_human_audit":
        from .plant import audit_result

        audit = result.get("audit", {})
        if (audit.get("version") != generator or audit.get("void_version") is not False
                or audit.get("failures") != [] or audit.get("sheet_digest") != result["evidence_digest"]
                or not isinstance(result.get("sheet"), dict)
                or canonical(audit) != canonical(audit_result(result["sheet"]))):
            raise ValueError("the human audit must approve this generator with reviewed items")


def _freeze_prerequisites(record):
    from .diagnostics import SHORTCUT_VERSION, verify_shortcut_report

    evidence = record.get("freeze_prerequisites", {})
    required = {"analysis_validation", "planning_shown_to_owner", "generator_human_audit",
                "shortcut_check", "invariant_suite", "independence"}
    if not isinstance(evidence, dict) or not required <= evidence.keys():
        raise ValueError("bind the completed pre-freeze records as files")
    alpha = _check_attempt(record)
    for name, entry in evidence.items():
        if (not isinstance(entry, dict) or not _text(entry.get("path"))
                or not _hash(entry.get("sha256"))):
            raise ValueError("each pre-freeze record needs a path and SHA-256")
        try:
            raw = Path(entry["path"]).read_bytes()
        except OSError as error:
            raise ValueError("pre-freeze record is unavailable") from error
        if hashlib.sha256(raw).hexdigest() != entry["sha256"].lower():
            raise ValueError("pre-freeze record digest mismatch")
        if name not in required:
            continue
        result = parse_packet(raw)
        if not isinstance(result, dict):
            raise ValueError("pre-freeze records must be JSON objects")
        if name == "analysis_validation":
            _check_analysis_validation(record, result, alpha)
        elif name == "shortcut_check":
            if (result.get("passes") is not True
                    or result.get("method") != METHOD
                    or result.get("generator") != record["generator_versions"]["f-plant"]
                    or result.get("alpha") != [alpha.numerator, alpha.denominator]):
                raise ValueError("prerequisite did not pass for the frozen method, generator and level")
            if (
                    result.get("shortcuts") != SHORTCUT_VERSION
                    or result.get("context_budget") != record["context_budget"]["reference_tokens"]
                    or result.get("tokenizer") != record["reference_tokenizer"]):
                raise ValueError("shortcut check differs from the frozen scorer, tokenizer or budget")
            if not result.get("seeds") or set(result["seeds"]) & set(record["generator_seeds"].values()):
                raise ValueError("the shortcut check needs seeds of its own")
            verify_shortcut_report(result, Path(entry["path"]).parent / "draws",
                                   tokenizer_path=record["reference_tokenizer_path"])
        else:
            _check_prerequisite_disposition(name, result, record["generator_versions"]["f-plant"])


def _qualifying_comparison_freeze(record):
    from .plant import GENERATOR
    from upms.refsize import ReferenceTokens

    versions = record["generator_versions"]
    require_eligible_generators(versions.values())
    if ((record["d4_revision"], record["evidence_revision"], record["profile_revision"]) != ("0.86", "1.90", "0.61")
            or record.get("profile_authority") != PROFILE_AUTHORITY):
        raise ValueError("qualifying comparison must bind D-242 and profile 0.61 with D-243/D-244")
    if (versions.get("f-plant") != GENERATOR
            or not _text(record.get("reference_tokenizer_path"))
            or ReferenceTokens(record["reference_tokenizer_path"]).identity != record["reference_tokenizer"]):
        raise ValueError("bind the current generator and pinned reference tokenizer")
    _freeze_prerequisites(record)


def _verify_held_out_roster(settings, roster):
    """Reproduce the private draw from its bound inputs, without creating stores."""
    from . import plant

    if settings["generator_versions"]["f-plant"] != plant.GENERATOR:
        raise ValueError("held-out generator version differs from the implementation")
    pairs = plant.episodes(settings["generator_seeds"]["held_out"], development=0, held_out=200,
                           purpose="comparative", context_budget=settings["context_budget"]["reference_tokens"],
                           tokenizer_path=settings["reference_tokenizer_path"])
    expected = [plant.roster_entry(public, oracle, void=False) for public, oracle in pairs]
    if digest(roster) != digest(expected):
        raise ValueError("held-out roster differs from the regenerated draw")


def prepare_comparison(root, *, settings):
    """Bind the qualifying seed and settings before generating any held-out material."""
    from .plant import GENERATOR

    root = Path(root)
    if _comparison_use(settings) != "qualification" or "comparative_roster" in settings:
        raise ValueError("prepare a qualifying comparison before its roster is drawn")
    _qualifying_comparison_freeze(settings)
    freeze(settings)
    if (settings["generator_versions"].get("f-plant") != GENERATOR
            or settings["generator_seeds"].get("held_out", 0).bit_length() < 128):
        raise ValueError("freeze the current generator and a held-out master seed")
    _paired_history(root, settings, "comparative", {"episodes": [], "origins": []})
    root.mkdir(mode=0o700)
    write(root / "draw-plan.json", settings)
    return {"draw_plan_digest": digest(settings), "result_kind": "qualification_preparation"}


def _read_comparison_draw_plan(root):
    root = Path(root)
    try:
        settings = read(root / "draw-plan.json")
    except FileNotFoundError as error:
        raise ValueError("qualifying comparison requires a prepared draw") from error
    if _comparison_use(settings) != "qualification" or "comparative_roster" in settings:
        raise ValueError("invalid pre-draw comparison plan")
    _qualifying_comparison_freeze(settings)
    freeze(settings)
    return settings


def comparison_draw_plan(root):
    root = Path(root)
    settings = _read_comparison_draw_plan(root)
    _paired_history(root, settings, "comparative", {"episodes": [], "origins": []})
    return settings


def register_comparison(root, *, settings, generator_record, b2_applicable):
    """Seal one complete generator-produced cohort before its result slot exists."""
    from .plant import GENERATOR, development_roster

    root = Path(root)
    use = _comparison_use(settings)
    qualifying = use == "qualification"
    split = "held_out" if qualifying else "development"
    count = 200 if qualifying else 100
    if "comparative_roster" in settings:
        raise ValueError("the roster comes from generation, not from the analysis packet")
    if qualifying:
        require_eligible_generators(settings["generator_versions"].values())
        if _read_comparison_draw_plan(root) != settings:
            raise ValueError("qualifying settings differ from the pre-draw plan")
    raw = Path(generator_record).read_bytes()
    source = parse_packet(raw)
    configuration = source["configuration"]
    all_generated = source["roster_source"]
    generated = [row for row in all_generated if row["split"] == split]
    if (source["version"] != GENERATOR or configuration["purpose"] != "comparative"
            or qualifying and configuration.get("draw_plan_digest") != digest(settings)
            or settings["generator_versions"].get("f-plant") != source["version"]
            or settings["generator_seeds"].get(split) != source["seed"]
            or configuration[split] != count or len(generated) != count
            or len(source["episodes"]) != len(all_generated)
            or [row["reference"]["episode"] for row in source["episodes"]] !=
            [row["episode"] for row in all_generated]
            or any(row["leak"]["void"] for row in source["episodes"])
            or any(row["void"] for row in all_generated)
            or any(row["reference"]["context_budget"] != settings["context_budget"]["reference_tokens"]
                   or row["reference"]["tokenizer"] != settings["reference_tokenizer"] for row in source["episodes"])):
        raise ValueError("comparison requires its complete, budget-matched generated cohort")
    record = {**settings, "comparative_roster": development_roster(generated, b2_applicable=b2_applicable)}
    freeze(record)
    registration = {"settings": record, "generator_digest": hashlib.sha256(raw).hexdigest(),
                    "registration_nonce": secrets.token_hex(16), "kind": "comparative"}
    if qualifying:
        _verify_held_out_roster(settings, generated)
        identities = _identities([{**row, "class": "recall"} for row in generated])
        registration.update(identities=identities, earlier_attempts=_paired_history(root, record, "comparative", identities))
    identity = digest(registration)
    if not qualifying:
        root.mkdir(mode=0o700)
    write(root / "registration.json", registration)
    return {"registration_digest": identity, "generator_digest": registration["generator_digest"],
            "result_kind": use, "qualification_allowed": qualifying}


def comparison_registration(root):
    root = Path(root)
    seal = read(root / "registration.json")
    qualifying = _comparison_use(seal["settings"]) == "qualification"
    if seal["kind"] != "comparative" or len(seal["settings"]["comparative_roster"]) != (200 if qualifying else 100):
        raise ValueError("unregistered comparative cohort")
    freeze(seal["settings"])
    if qualifying:
        plan = {key: value for key, value in seal["settings"].items() if key != "comparative_roster"}
        if _read_comparison_draw_plan(root) != plan:
            raise ValueError("comparison registration differs from the pre-draw plan")
        roster = seal["settings"]["comparative_roster"]
        _verify_held_out_roster(plan, [{key: value for key, value in row.items() if key != "b2_applicable"}
                                       for row in roster])
        identities = _identities([{**row, "class": "recall"} for row in roster])
        if (identities != seal["identities"] or
                _paired_history(root, seal["settings"], "comparative", identities) != seal["earlier_attempts"]):
            raise ValueError("comparative registration differs from its lineage")
    return seal


def submit_comparison(root, *, registration_digest, episodes, final_incomplete_reason=None):
    """Deposit an immutable packet produced under the preregistration."""
    from .analysis import _comparison_rows, comparison_gaps, incomplete_fields

    record = comparison_registration(root)
    use = record["settings"]["analysis_use"]
    packet = {"registration_digest": registration_digest, "episodes": episodes}
    closure = {}
    if final_incomplete_reason is not None:
        packet["final_incomplete_reason"] = final_incomplete_reason
    with _submission(root, "comparison", packet):
        if digest(record) != registration_digest:
            raise ValueError("results do not identify the preregistration")
        if final_incomplete_reason is None:
            _comparison_rows(episodes, record["settings"], qualifying=use == "qualification", require_complete=True)
        else:
            rows, missing = _comparison_rows(episodes, record["settings"], qualifying=use == "qualification")
            closure = incomplete_fields(final_incomplete_reason, comparison_gaps(rows, missing))
            packet.update(closure)
    write(Path(root) / "results.json", packet)
    return {"registration_digest": registration_digest, "rows_digest": digest(episodes),
            "result_kind": use, "qualification_allowed": use == "qualification" and not closure, **closure}


def _indicators(row, x_max):
    cls = row["class"]
    if cls not in CLASSES or row["language"] not in LANGUAGES:
        raise ValueError("unknown request class or language")

    def indicator(name):
        value = row[name]
        if type(value) is not bool:
            raise ValueError(f"indicator {name} must be boolean")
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
    values = []
    for row in rows:
        if _matching(row, claim):
            request = row["request"]
            try:
                value = _indicators(row, x_max)[claim["rate"]]
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(f"request {request}: {error}") from error
            values.append((request, value))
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


def _structural(rows, counted):
    failures, groups = [], {}
    for row in rows:
        checks = row.get("structural_checks")
        if not isinstance(checks, dict):
            raise ValueError(f"request {row['request']}: structural_checks must be an object")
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
            if not _number(metrics.get(name)) or not _number(metrics.get(name + "_limit")):
                raise ValueError(f"request {row['request']}: measured {name} and effective limit required")
        if metrics["context"] > metrics["context_limit"]:
            failures.append({"request": row["request"], "check": "returned_context_limit"})
        groups.setdefault((row["request"] in counted, row["class"], row["family"]), []).append(metrics)
    resource, supplementary = [], []
    for (in_roster, cls, family), group in sorted(groups.items()):
        for name in ("engine", "internal_tokens"):
            # Effective limits can vary with a request. Normalize each measurement
            # to its own cap before taking the p95. Zero cap plus positive use fails.
            ratios = [m[name] / m[name + "_limit"] for m in group if m[name + "_limit"] > 0]
            zero_limits = [m[name] for m in group if m[name + "_limit"] == 0]
            ratios.extend(0 for value in zero_limits if value == 0)
            impossible = any(zero_limits)
            p95 = float(np.quantile(ratios, 0.95)) if ratios else None
            panel = resource if in_roster else supplementary
            panel.append({"class": cls, "family": family, "measure": name,
                          "denominator": len(group), "p95_relative_to_cap": p95,
                          "passes": not impossible and p95 is not None and p95 <= 1})
    return failures, resource, supplementary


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
    unique_index(roster, lambda row: row.get("request"), "planned request")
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
    for row in unique_index(rows, lambda row: row.get("request"), "development request").values():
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
        _development_identities(development)
        state = {"schedule": schedule, "development": development, "development_digest": digest(development)}
        self.root.mkdir(mode=0o700)
        write(self.root / "lineage.json", state)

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
        frozen = plan["freeze"]
        _check_attempt(frozen)
        alpha = _level(base["schedule"], number)
        if frozen["attempt_number"] != number:
            raise ValueError("rate freeze attempt does not match its lineage")
        if history and frozen["study_lineage"] != history[0][0]["plan"]["freeze"]["study_lineage"]:
            raise ValueError("rate qualification cannot change its lineage identity")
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

    def assess(self, number, rows, *, final_incomplete_reason=None):
        base, history = self._prior()
        if number != len(history) or number < 1 or history[-1][1] is not None:
            raise ValueError("only the latest open attempt may be evaluated, once")
        plan, _ = history[-1]
        require_eligible_generators(plan["plan"]["freeze"]["generator_versions"].values())
        out_path = self.root / f"{number:08}.result.json"
        input_path = self.root / f"{number:08}.input.json"
        packet = rows if final_incomplete_reason is None else {
            "rows": rows, "final_incomplete_reason": final_incomplete_reason}
        with _submission(self.root, f"rate-{number:08}", packet) as raw:
            if input_path.exists():
                raise ValueError("attempt already received an input")
            if final_incomplete_reason is None:
                assessment = self._evaluate(plan, rows)
                canonical(assessment)
            else:
                assessment = self._evaluate(plan, rows, final_incomplete_reason=final_incomplete_reason)
                raw = canonical({**packet, "missing_results": assessment["missing_results"]})
        write_bytes(input_path, raw)
        receipt = {"attempt": number, "plan_digest": digest(plan),
                   "input_digest": hashlib.sha256(raw).hexdigest(),
                   "input_representation": "rows_json" if final_incomplete_reason is None else "final_incomplete_json"}
        write(self.root / f"{number:08}.receipt.json", receipt)
        report = {**receipt, "alpha": plan["alpha"], "accepted_classes": [],
                  "schedule": base["schedule"], "earlier_attempts": [{"attempt": earlier["attempt"], "alpha": earlier["alpha"],
                                        "status": earlier["status"], "result_digest": digest(earlier),
                                        "accepted_classes": earlier["accepted_classes"]}
                                       for _, earlier in history[:-1]]}
        evaluated = {**report, "items": rows, **assessment}
        write(out_path, evaluated)
        return evaluated

    @staticmethod
    def _evaluate(plan, rows, *, final_incomplete_reason=None):
        if not isinstance(rows, (list, tuple)):
            raise ValueError("provide rate requests as a sequence")
        roster = unique_index(plan["plan"]["roster"], lambda row: row.get("request"), "planned request")
        observed = unique_index(rows, lambda row: row.get("request"), "evaluated request")
        if final_incomplete_reason is None:
            if not roster.keys() <= observed.keys():
                raise ValueError(f"missing counted requests: {sorted(roster.keys() - observed.keys())}")
        else:
            from .analysis import incomplete_fields

            missing = [{"request": key, "reason": "missing_request"} for key in roster if key not in observed]
            incomplete = incomplete_fields(final_incomplete_reason, missing)
        counted, excluded = [], []
        for row in rows:
            if row["split"] != "held_out":
                raise ValueError(f"request {row['request']}: qualification evaluates held-out requests only")
            if row["request"] in roster:
                if any(row.get(field) != value for field, value in roster[row["request"]].items()):
                    raise ValueError(f"counted request {row['request']} differs from the preregistered roster")
                counted.append(row)
            else:
                excluded.append({"request": row["request"], "reason": "not_preregistered_for_count"})
        x_max = plan["plan"]["freeze"]["owner_values"]["x_max"]
        if final_incomplete_reason is not None:
            for row in counted:
                _indicators(row, x_max)
            failures, _, _ = _structural(rows, roster)
            return {**incomplete, "status": "inconclusive", "complete": False, "accepted_classes": [],
                    "structural_failures": failures, "count_exclusions": excluded}
        alpha = plan["alpha"]
        rates = [_measure(counted, claim, alpha, x_max) for claim in plan["requirements"]]
        languages = [_measure(counted, {**claim, "language": lang, "size": 0}, alpha, x_max)
                     for claim in plan["requirements"] if claim["language"] == "*" for lang in LANGUAGES]
        for result in languages:
            result.pop("passes")
            result.pop("result")
        failures, resource, supplementary = _structural(rows, roster)
        passes = all(rate["passes"] for rate in rates) and not failures and all(
            item["passes"] for item in resource)
        return {"status": "pass" if passes else "fail", "bounds": rates,
                "per_language_descriptive": languages, "structural_failures": failures,
                "resources": resource, "supplementary_resources": supplementary, "count_exclusions": excluded,
                "accepted_classes": plan["plan"]["class_set"] if passes else []}


def _data_identities(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for item in value.values() if isinstance(value, dict) else value:
            yield from _data_identities(item)


def _bench_freeze(settings):
    from .analysis import _fraction

    use = _comparison_use(settings)
    if use == "qualification":
        require_eligible_generators(_data_identities(settings))
        if not isinstance(settings.get("generator_versions"), dict):
            raise ValueError("identify the generators for qualifying bench data")
    _check_attempt(settings)
    for field in ("challenger", "incumbent"):
        configuration = settings[field]
        required = {"factors", "models", "tokenizer", "data"}
        if not isinstance(configuration, dict) or not required <= configuration.keys() or any(
                not configuration[key] for key in required):
            raise ValueError("freeze both complete bench configurations")
    for field in ("delta", "language_limit"):
        if not 0 < _fraction(settings[field]) < 1:
            raise ValueError("record the owner's bench margins")
    minimum = settings["minimum_relevant_units"]
    units = settings["roster"]
    if (type(minimum) is not int or not 0 < minimum <= len(units)
            or not settings["seeds"] or not settings["variant_history"] or not settings["owner_record"]
            or not _hash(settings["planning_digest"])):
        raise ValueError("bench freeze requires owner values, planning, seeds and variant history")
    if settings["latency_limits"] != {"warm_ms": 500, "cold_ms": 2000}:
        raise ValueError("bench latency limits must match the bound pilot profile")
    classes = settings["served_classes"]
    if not classes or len(set(classes)) != len(classes) or not set(classes) <= set(CLASSES):
        raise ValueError("freeze the served classes")
    split = "held_out" if use == "qualification" else "development"
    if use == "qualification" and (settings.get("bench_revision") != "1.10"
                                    or not _hash(settings.get("independence_evidence"))):
        raise ValueError("bind the ratified bench plan and evidence of independent units")
    episodes, queries = set(), set()
    for unit in units:
        if unit["split"] != split or unit["episode"] in episodes or not unit["queries"]:
            raise ValueError("invalid or duplicated bench unit")
        episodes.add(unit["episode"])
        for query in unit["queries"]:
            if (query["id"] in queries or query["language"] not in LANGUAGES
                    or query.get("kind") not in BENCH_QUERY_KINDS):
                raise ValueError("invalid or duplicated bench query, language or kind")
            queries.add(query["id"])
    return use


def register_bench(root, *, settings):
    root = Path(root)
    use = _bench_freeze(settings)
    registration = {"settings": settings, "kind": "bench", "registration_nonce": secrets.token_hex(16)}
    if use == "qualification":
        identities = _identities([{**unit, "class": "recall"} for unit in settings["roster"]])
        registration.update(identities=identities, earlier_attempts=_paired_history(root, settings, "bench", identities))
    identity = digest(registration)
    root.mkdir(mode=0o700)
    write(root / "registration.json", registration)
    return {"registration_digest": identity, "result_kind": use}


def bench_registration(root):
    root = Path(root)
    record = read(root / "registration.json")
    if record["kind"] != "bench":
        raise ValueError("expected bench registration")
    settings = record["settings"]
    if _bench_freeze(settings) == "qualification":
        identities = _identities([{**unit, "class": "recall"} for unit in settings["roster"]])
        if (identities != record["identities"] or
                _paired_history(root, settings, "bench", identities) != record["earlier_attempts"]):
            raise ValueError("bench registration differs from its lineage")
    return record


def submit_bench(root, *, registration_digest, units, latency, final_incomplete_reason=None):
    from .analysis import _bench_packet, bench_gaps, incomplete_fields

    record = bench_registration(root)
    packet = {"registration_digest": registration_digest, "units": units, "latency": latency}
    closure = {}
    if final_incomplete_reason is not None:
        packet["final_incomplete_reason"] = final_incomplete_reason
    with _submission(root, "bench", packet):
        if digest(record) != registration_digest:
            raise ValueError("results do not identify the bench preregistration")
        if final_incomplete_reason is None:
            _bench_packet(record["settings"], packet, require_complete=True)
        else:
            indexed = _bench_packet(record["settings"], packet, require_complete=False)
            closure = incomplete_fields(final_incomplete_reason, bench_gaps(record["settings"], indexed))
            packet.update(closure)
    write(Path(root) / "results.json", packet)
    return {"registration_digest": registration_digest, "result_kind": record["settings"]["analysis_use"], **closure}
