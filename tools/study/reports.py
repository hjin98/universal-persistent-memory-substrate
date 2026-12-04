"""Human review sheets and component reports (Evidence §§6.6–6.9, D2 §10.7)."""
from __future__ import annotations

from collections import Counter

import numpy as np

from .analysis import RUBRIC, clopper_pearson
from .records import LANGUAGES, digest, stratified


def adjudication(row, *, values):
    """Retain two blind judgments and a visible resolution when they differ."""
    first, second = row["first"], row["second"]
    if not first["adjudicator"] or not second["adjudicator"] or first["adjudicator"] == second["adjudicator"]:
        raise ValueError("two distinct adjudicators are required")
    if any("value" not in record for record in (first, second)):
        raise ValueError("incomplete independent judgments")
    differs = first["value"] != second["value"]
    resolution = row.get("resolution")
    if differs and (not resolution or not resolution.get("adjudicator") or not resolution.get("reason")
                    or "value" not in resolution):
        raise ValueError("a disagreement needs a visible resolution")
    resolved = resolution["value"] if differs else first["value"]
    if values is not None and any(value not in values for value in (first["value"], second["value"], resolved)):
        raise ValueError("unexpected adjudication outcome")
    return {**row, "disagreed": differs, "resolved": resolved}


def _languages(rows):
    if any(row["language"] not in LANGUAGES for row in rows):
        raise ValueError("invalid pilot language")
    return [("all", rows), *((lang, [row for row in rows if row["language"] == lang]) for lang in LANGUAGES)]


def declaration_sample(writes, *, size, seed):
    eligible = [row for row in writes if row["split"] == "qualification" and row["mentions"]]
    sample = stratified(eligible, ("language",), size=size, seed=seed)
    # The reference makers see locations/context, never the declared target.
    sample["blind_sheet"] = [
        {"write": row["write"], "language": row["language"], "context": row["context"],
         "mentions": [{"id": item["id"], "text": item["text"]} for item in row["mentions"]]}
        for row in sample["items"]
    ]
    sample["source_digest"] = digest(writes)
    sample["exclusions"] = [{"write": row["write"], "reason": "no_declaration" if
                             row["split"] == "qualification" else "outside_qualification"}
                            for row in writes if row not in eligible]
    return sample


def declaration_report(sample, judgments, *, versions):
    judgment_by_item = {(row["write"], row["mention"]): row for row in judgments}
    expected = {(row["write"], mention["id"]) for row in sample["items"] for mention in row["mentions"]}
    if expected != judgment_by_item.keys() or len(judgment_by_item) != len(judgments):
        raise ValueError("declaration review differs from sampled mentions")
    items = []
    for row in sample["items"]:
        for mention in row["mentions"]:
            judged = adjudication(judgment_by_item[(row["write"], mention["id"])], values=None)
            outcome = ("ambiguous" if judged["resolved"] == "ambiguous" else
                       "correct" if judged["resolved"] == mention["declared"] else "wrong")
            items.append({**judged, "language": row["language"], "declared": mention["declared"],
                          "outcome": outcome})
    report = {}
    for language, group in _languages(items):
        counts = Counter(row["outcome"] for row in group)
        m = len(group) - counts["ambiguous"]
        differences = sum(row["disagreed"] for row in group)
        report[language] = {"counts": {name: counts[name] for name in ("correct", "wrong", "ambiguous")},
                            "all_mentions": len(group), "wrong_denominator": m,
                            "wrong_upper_95": clopper_pearson(counts["wrong"], m, 0.05, "upper"),
                            "disagreements": differences,
                            "disagreement_rate": differences / len(group) if group else None}
    return {"versions": versions, "breakdown": report, "items": items,
            "sample_digest": digest(sample), "judgments_digest": digest(judgments)}


def judge_sample(questions, *, seed):
    held = [row for row in questions if row["split"] == "held_out"]
    forced = [row for row in held if row["consequential_authorization_or_attribution"]]
    other = [row for row in held if not row["consequential_authorization_or_attribution"]]
    sample = stratified(other, ("language", "category"), fraction=0.2, seed=seed)
    sample["forced"] = forced
    sample["source_digest"] = digest(questions)
    # Keep model judgments in custody and produce a separate allowlisted view.
    sample["blind_sheet"] = [{key: row[key] for key in ("item", "language", "category", "material")}
                             for row in [*forced, *sample["items"]]]
    return sample


def judge_report(sample, judgments, *, owner_limit, versions):
    if not 0 <= owner_limit <= 1:
        raise ValueError("invalid frozen agreement limit")
    refs = {(row["item"], row["part"]): adjudication(row, values=RUBRIC) for row in judgments}
    items = []
    for row in [*sample["forced"], *sample["items"]]:
        if not row["model_scores"] or not set(row["model_scores"].values()) <= RUBRIC:
            raise ValueError("invalid model rubric scores")
        for part, model in row["model_scores"].items():
            reference = refs[(row["item"], part)]
            items.append({**reference, "model": model, "language": row["language"],
                          "agreement": reference["resolved"] == model})
    if len(items) != len(refs) or len(refs) != len(judgments):
        raise ValueError("judge review differs from sampled parts")
    results = {}
    for language, group in _languages(items):
        numerator = sum(row["agreement"] for row in group)
        disagreements = sum(row["disagreed"] for row in group)
        results[language] = {"agreements": numerator, "disagreements": disagreements,
                             "denominator": len(group), "agreement": numerator / len(group) if group else None,
                             "adjudicator_disagreement_rate": disagreements / len(group) if group else None}
    agreement = results["all"]["agreement"]
    return {"versions": versions, "owner_limit": owner_limit, "breakdown": results,
            "judge_usable": agreement is not None and agreement >= owner_limit, "items": items,
            "sample_digest": digest(sample), "judgments_digest": digest(judgments)}


def retrieval_sample(episodes, *, size, seed):
    eligible = [row for row in episodes if row["split"] == "held_out" and 0 < len(row["spans"]) <= 2000]
    sample = stratified(eligible, ("language",), size=size, seed=seed)
    sample["blind_sheet"] = [{key: row[key] for key in
                              ("episode", "language", "spans", "questions", "planted_reference")}
                             for row in sample["items"]]
    sample["source_digest"] = digest(episodes)
    sample["exclusions"] = [{"episode": row["episode"], "reason": "not_bounded" if
                             row["split"] == "held_out" else "outside_held_out"}
                            for row in episodes if row not in eligible]
    return sample


def retrieval_report(sample, judgments, executions, *, reference_matcher, versions):
    """Exhaustive relevance by question. Reference matcher executes the saved exact plan."""
    judged = {(row["question"], row["span"]): row for row in judgments}
    observed = {row["question"]: row for row in executions}
    if len(judged) != len(judgments) or len(observed) != len(executions):
        raise ValueError("duplicate retrieval evidence")
    items, statements = [], []
    for episode in sample["items"]:
        spans = episode["spans"]
        if not 0 < len(spans) <= 2000 or episode["split"] != "held_out":
            raise ValueError("relevance corpus must be held out and bounded")
        for question in episode["questions"]:
            key = question["id"]
            answer = observed.pop(key)
            reference = [adjudication(judged.pop((key, span)), values=(True, False)) for span in sorted(spans)]
            relevant = {row["span"] for row in reference if row["resolved"] is True}
            # The reference matcher receives only the recorded plan and eligible originals.
            matched = set(reference_matcher(answer["exact_plan"], spans))
            exact = set(answer["within_budget_exact"])
            proposals = set(answer["within_budget_similarity_only"])
            if not matched | exact | proposals <= spans.keys() or exact & proposals:
                raise ValueError("out-of-corpus span or overlapping retrieval groups")
            if answer["stage"] != "pre_pagination_within_budget":
                raise ValueError("retrieval evidence is not the required pre-pagination stage")
            items.append({"question": key, "language": episode["language"], "class": question["class"],
                          "reference": reference, "execution": answer, "relevant": len(relevant),
                          "plan_fidelity_matches": len(relevant & matched),
                          "R_pass_exact": len(relevant & exact),
                          "R_pass_with_similarity": len(relevant & (exact | proposals)),
                          "disagreements": sum(row["disagreed"] for row in reference),
                          "judged_spans": len(reference), "reference_exact": sorted(matched)})
            for statement in answer["statements"]:
                if not statement["adjudicator"] or type(statement["supported"]) is not bool:
                    raise ValueError("a statement needs a support judgment")
                if not set(statement["citations"]) <= spans.keys():
                    raise ValueError("unknown cited span")
                # Uncited statements remain explicit structural failures and unsupported statements.
                statements.append({**statement, "question": key, "class": question["class"],
                                   "language": episode["language"],
                                   "grounding_failure": not statement["citations"],
                                   "supported": bool(statement["citations"]) and statement["supported"]})
    if judged or observed:
        raise ValueError("retrieval rows were outside the sampled question/span inventory")
    breakdown = {}
    for language, group in _languages(items):
        denom = sum(row["relevant"] for row in group)
        disagreement_count = sum(row["disagreements"] for row in group)
        judged_spans = sum(row["judged_spans"] for row in group)
        by_class = {}
        for cls in sorted({row["class"] for row in group}):
            claims = [row for row in statements if row["class"] == cls and
                      (language == "all" or row["language"] == language)]
            cited = [row for row in claims if not row["grounding_failure"]]
            unsupported = sum(not row["supported"] for row in cited)
            by_class[cls] = {"unsupported": unsupported, "denominator": len(cited),
                             "rate": unsupported / len(cited) if cited else None,
                             "uncited": len(claims) - len(cited)}
        totals = {measure: sum(row[measure] for row in group)
                  for measure in ("plan_fidelity_matches", "R_pass_exact", "R_pass_with_similarity")}
        breakdown[language] = {"counts": totals, "denominator": denom, "unit": "span_per_question",
                               "rates": {key: value / denom if denom else None for key, value in totals.items()},
                               "disagreements": disagreement_count, "judged_spans": judged_spans,
                               "disagreement_rate": disagreement_count / judged_spans if judged_spans else None,
                               "supported_answer_error": by_class}
    return {"versions": versions, "breakdown": breakdown, "items": items, "statements": statements,
            "sample_digest": digest(sample), "judgments_digest": digest(judgments),
            "executions_digest": digest(executions)}


def coordination_sample(episodes, *, size, seed):
    """Sample an independently checked subset of acts. Capture counts use the census."""
    rows = [{"episode": episode["episode"], "language": episode["language"], "kind": act["kind"],
             "reference": act, "observed": episode["observed"]}
            for episode in episodes for act in episode["reference"]]
    return stratified(rows, ("language", "kind"), size=size, seed=seed)


def coordination_report(episodes, *, versions):
    """Judge links are one-to-one and retain the full confusion counts."""
    results = []
    allowed = {"decision", "commitment", "blocker", "ownership_claim", "interface_agreement"}
    for episode in episodes:
        acts = {row["id"]: row for row in episode["reference"]}
        records = {row["id"]: row for row in episode["observed"]}
        if (len(acts) != len(episode["reference"]) or len(records) != len(episode["observed"])
                or any(row["kind"] not in allowed for row in acts.values())):
            raise ValueError("invalid coordination reference or observations")
        links, reviews, used = {}, {}, set()
        for pair in episode["matches"]:
            act, observed = pair["act"], pair["record"]
            if (act not in acts or observed not in records or act in links or observed in used
                    or type(pair["value_matches"]) is not bool or not pair["adjudicator"]):
                raise ValueError("invalid coordination link")
            used.add(observed)
            links[act] = pair
        for item in episode["second_review"]:
            act = item["act"]
            if act not in acts or act in reviews:
                raise ValueError("second review is outside the reference act inventory")
            reviewed = adjudication(item, values=None)
            for decision in (reviewed["first"]["value"], reviewed["second"]["value"], reviewed["resolved"]):
                if decision is not None and (decision["record"] not in records
                                             or type(decision["value_matches"]) is not bool):
                    raise ValueError("second review contains an invalid link")
            first = links.get(act)
            expected = {key: first[key] for key in ("record", "value_matches")} if first else None
            if reviewed["first"]["value"] != expected:
                raise ValueError("first review differs from the census assessment")
            reviews[act] = reviewed
        for act, review in reviews.items():
            if review["resolved"] is None:
                links.pop(act, None)
            else:
                links[act] = {"act": act, **review["resolved"], "adjudicator": (
                    review["resolution"]["adjudicator"] if review["disagreed"] else
                    review["first"]["adjudicator"])}
        used = {pair["record"] for pair in links.values()}
        if reviews and len(used) != len(links):
            raise ValueError("resolved links must stay one-to-one")
        for act, ref in acts.items():
            pair = links.get(act)
            record = records[pair["record"]] if pair else None
            outcome = "not_captured"
            if record is not None:
                if ref["kind"] != record["kind"] or not pair["value_matches"]:
                    outcome = "wrong_value_or_kind"
                elif ref["key"] != record["key"]:
                    outcome = "different_or_new_key"
                else:
                    outcome = "right_key"
            results.append({"episode": episode["episode"], "language": episode["language"], "kind": ref["kind"],
                            "reference": ref, "record": record, "match": pair, "outcome": outcome,
                            "second_review": reviews.get(act)})
        for identity in sorted(records.keys() - used):
            record = records[identity]
            results.append({"episode": episode["episode"], "language": episode["language"], "kind": record["kind"],
                            "reference": None, "record": record, "match": None, "outcome": "spurious"})
    breakdown = {}
    for lang, group in _languages(results):
        kinds = {}
        for kind in sorted(allowed | {row["kind"] for row in group}):
            counts = Counter(row["outcome"] for row in group if row["kind"] == kind)
            n = sum(counts.values()) - counts["spurious"]
            captured = counts["right_key"] + counts["different_or_new_key"]
            reviewed = [row["second_review"] for row in group if row["kind"] == kind and row.get("second_review")]
            disagreements = sum(row["disagreed"] for row in reviewed)
            kinds[kind] = {"counts": {name: counts[name] for name in (
                "right_key", "different_or_new_key", "wrong_value_or_kind", "not_captured", "spurious")},
                           "captured": captured, "denominator": n, "capture_rate": captured / n if n else None,
                           "second_review_denominator": len(reviewed), "disagreements": disagreements,
                           "disagreement_rate": disagreements / len(reviewed) if reviewed else None}
        breakdown[lang] = kinds
    return {"versions": versions, "items": results, "breakdown": breakdown,
            "episodes": episodes, "input_digest": digest(episodes)}


def _summary(values):
    known = [value for value in values if value != "unknown"]
    return {"known": len(known), "unknown": len(values) - len(known),
            "median": float(np.median(known)) if known else "unknown",
            "p95": float(np.quantile(known, 0.95)) if known else "unknown"}


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError("token and event counts are nonnegative integers")
    return value


def context_report(tasks, sessions, *, versions):
    """Count each release once, plus one first-task push. Account for setup separately."""
    session_map = {(row["condition"], row["session"]): row for row in sessions}
    if len(session_map) != len(sessions):
        raise ValueError("duplicate session setup record")
    for session in sessions:
        _count(session["S"])
    seen_tasks, seen_first, seen_releases, comparisons = set(), set(), set(), {}
    units, groups = [], {}
    for row in tasks:
        session_key = (row["condition"], row["session"])
        task_key = row["condition"], row["task"]
        if task_key in seen_tasks or session_key not in session_map:
            raise ValueError("duplicate task or missing session setup")
        seen_tasks.add(task_key)
        session = session_map[session_key]
        release = row["releases"]
        session_first = row["task"] == session["first_task"]
        if session_first:
            seen_first.add(session_key)
        if release == "unknown":
            total, model_total = "unknown", "unknown"
        else:
            stream = list(release)
            if session_first and session["push"] is not None:
                stream.append(session["push"])
            total, model_total = 0, 0
            for item in stream:
                release_key = (*session_key, item["release"])
                if release_key in seen_releases:
                    raise ValueError("a context release is charged twice")
                seen_releases.add(release_key)
                total += sum(_count(item[key]) for key in ("C_ref", "G_ref", "E_ref"))
                model = item["model_tokens"]
                model_total = ("unknown" if model == "unknown" or model_total == "unknown"
                               else model_total + _count(model))
        for name in ("n_call", "n_comp"):
            if row[name] != "unknown":
                _count(row[name])
        matching = {key: row[key] for key in ("class", "family", "language", "budget")}
        if row["task"] in comparisons and comparisons[row["task"]] != matching:
            raise ValueError("comparison conditions must use the same task and budget")
        comparisons[row["task"]] = matching
        unit = {"source": row, "X": total, "X_mod": model_total}
        units.append(unit)
        key = tuple(row[name] for name in ("condition", "class", "family", "language", "mode", "runtime"))
        groups.setdefault(key, []).append(unit)
    if seen_first != session_map.keys():
        raise ValueError("missing session first task")
    breakdown = [{"group": key, "X": _summary([row["X"] for row in group]),
                  "n_call": _summary([row["source"]["n_call"] for row in group]),
                  "n_comp": _summary([row["source"]["n_comp"] for row in group])}
                 for key, group in sorted(groups.items())]
    return {"versions": versions, "tasks": units, "setup_by_session": sessions, "breakdown": breakdown,
            "inputs": {"tasks": digest(tasks), "sessions": digest(sessions)}}
