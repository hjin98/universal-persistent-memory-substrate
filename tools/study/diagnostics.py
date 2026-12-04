"""Synthetic shortcut checks, scored part by part against the private key."""
from __future__ import annotations

from collections import Counter
import hashlib
import re

from . import plant
from .records import digest

CEILINGS = {"name_lookup": 0.75, "latest_mention": 0.75, "longest_passage": 0.55,
            "fixed_guess": 0.45, "keyword_captures": 0.75, "keyword_transcript": 0.75,
            "nearest_value": 0.75}
ABSENCE = "absence_and_abstention"
_FUNCTION_WORDS = frozenset("a an and as at be by can d did do for from had has have how i in is it ll m "
                           "of on or our re s t that the their this to use ve was what when where which "
                           "who will with you".split())
# Reviewer's keyword and hedge rules, including the bilingual alternatives.
VERB = re.compile(r"signed (?:choice|off)|closed the release review|gave my word|confirmed|accepted it|"
                  r"publish|rename landed|still outstanding|签下来|应下|缺的那项|本人也接|签字同意|"
                  r"正式定为|改名已上线|确认了|正式交给", re.I)
HEDGE = re.compile(r"discussion, nothing|my vote|suggestion|sandbox|rehearsal|local run|"
                   r"备选|要不试试|选项|沙箱|测试组|本地", re.I)
FIRST = re.compile(r"first[- ]sheet|最早的表格|第一份表", re.I)
_VALUES = sorted({value for kind in plant.KINDS.values() for forms in kind for value in forms},
                 key=lambda value: (-len(value), value))
VALUE = re.compile("|".join(re.escape(value) + r"(?:-\d{7})?" for value in _VALUES), re.I)


def content_words(text):
    latin = set(re.findall(r"[a-z]+(?:-[a-z]+)*|\d+", text.casefold())) - _FUNCTION_WORDS
    han = {run[i:i + 2] for run in re.findall(r"[\u3400-\u9fff]+", text)
           for i in range(len(run) - 1)}
    return latin | han


def _captures(public):
    """In chronological order, return a capture body and the visible dialogue exchange."""
    captures = []
    for session in public["sessions"]:
        turns = session["turns"]
        for first, second in zip(turns[::2], turns[1::2], strict=True):
            capture = first if first["capture_event"] else second
            text = first["text"] + " " + second["text"]
            captures.append((capture["text"], text.casefold(), content_words(text)))
    return captures


def _keyword(part, matching):
    if not matching:
        return None
    if FIRST.search(part["prompt"]):
        chosen = matching[0]
    else:
        chosen = next((text for text in reversed(matching) if VERB.search(text) and not HEDGE.search(text)),
                      matching[-1])
    value = VALUE.search(chosen)
    return value.group(0) if value else None


def _nearest(part, captures):
    words = content_words(part["prompt"])
    _, text, _ = max(captures, key=lambda row: len(words & row[2]))
    offsets = [m.start() for word in sorted(words) for m in re.finditer(re.escape(word), text)]
    if not offsets:
        return None
    choices = [(min(abs(m.start() - offset) for offset in offsets), m.group(0))
               for m in VALUE.finditer(text)]
    return min(choices)[1] if choices else None


def _scores(public, oracle):
    captures = _captures(public)
    for position, (question, key) in enumerate(zip(public["questions"], oracle["answers"], strict=True)):
        category = question["category"]
        choices = plant.KINDS[plant.CATEGORIES[category][0]]
        guess = choices[0 if question["language"] == "en" else 1][0]
        for part, expected in zip(question["parts"], key["parts"], strict=True):
            phrase = part["subject_phrase"].casefold()
            matches = [text for text, _, _ in captures if phrase in text.casefold()]
            transcript_matches = [text for text, joined, _ in captures if phrase in joined]
            passages = {"name_lookup": matches[0] if matches else None,
                        "latest_mention": matches[-1] if matches else None,
                        "longest_passage": max(matches, key=len) if matches else None}
            predictions = {"fixed_guess": guess, "keyword_captures": _keyword(part, matches),
                           "keyword_transcript": _keyword(part, transcript_matches),
                           "nearest_value": _nearest(part, captures)}
            absent = expected["value"] is None
            expected_value = None if absent else str(expected["value"]).casefold()
            scores = {name: text is None if absent else text is not None and expected_value in text.casefold()
                      for name, text in passages.items()}
            scores.update({name: (str(value).casefold() if value is not None else None) == expected_value
                           for name, value in predictions.items()})
            yield {"question_index": position, "part": part["part"], "category": category,
                   "subject_form": part["subject_form"], "language": public["language"], "absent": absent,
                   "scores": scores}


def measure(pairs):
    denominators, hits = Counter(), Counter()
    episodes = 0
    items = []
    population = hashlib.sha256()
    for public, oracle in pairs:
        episodes += 1
        episode_digest = digest([public, oracle])
        population.update(bytes.fromhex(episode_digest))
        for item in _scores(public, oracle):
            cell = item["category"], item["language"], item["subject_form"]
            denominators[cell] += 1
            for name, hit in item["scores"].items():
                hits[(*cell, name)] += hit
            items.append({"episode_digest": episode_digest, **item})
    cells = []
    for (category, language, form), denominator in sorted(denominators.items()):
        for name, default in CEILINGS.items():
            limit = 1.0 if category == ABSENCE else default
            numerator = hits[category, language, form, name]
            cells.append({"category": category, "language": language, "subject_form": form,
                          "heuristic": name, "correct": numerator, "n": denominator, "ceiling": limit,
                          "passes": numerator / denominator <= limit})
    return {"episodes": episodes, "population_digest": population.hexdigest(), "cells": cells, "items": items}


SHORTCUT_VERSION = "shortcuts/3"
SHORTCUTS = ("name_lookup", "latest_mention", "longest_passage", "nearest_value", "fixed_guess", "always_absent")
SHORTCUT_CEILING = 75
SHORTCUT_CELL_MINIMUM = 20


def _shortcut_question(question, events, budget, name):
    """Choose evidence under one whole-question budget, without private answers."""
    remaining = budget
    released = set()
    answers = []
    for part in question["parts"]:
        phrase = part["subject_phrase"].casefold()
        field = part["field_phrase"].casefold()
        prompt_words = content_words(part["prompt"])
        matching = [event for event in events if phrase in event["text"]]
        if name == "latest_mention":
            matching.reverse()
        elif name == "longest_passage":
            matching.sort(key=lambda event: -event["tokens"])
        elif name == "nearest_value":
            matching.sort(key=lambda event: -len(prompt_words & event["words"]))

        evidence = None if name == "always_absent" else next(
            (event for event in matching if event["id"] in released or event["tokens"] <= remaining), None)
        if evidence is None:
            answers.append({"value": None, "citation": None})
            continue
        if evidence["id"] not in released:
            remaining -= evidence["tokens"]
            released.add(evidence["id"])
        values = list(VALUE.finditer(evidence["text"]))
        if name == "fixed_guess":
            kind = plant.CATEGORIES[question["category"]][0]
            value = plant.KINDS[kind][question["language"] != "en"][0].casefold()
        elif name == "nearest_value" and values:
            # Nearest to the requested field, falling back to the subject name.
            anchor = evidence["text"].find(field)
            if anchor < 0:
                anchor = evidence["text"].find(phrase)
            value = min(values, key=lambda match: abs(match.start() - anchor)).group()
        else:
            value = values[0].group() if values else None
        answers.append({"value": value, "citation": evidence["id"]})
    return answers, budget - remaining


def _shortcut_cells(denominators, hits, *, descriptive=False):
    cells = []
    for category in plant.CATEGORIES:
        for language in plant.LANGUAGES:
            n = denominators[category, language]
            for name in SHORTCUTS:
                correct = hits[category, language, name]
                exempt = name == "always_absent" and category == ABSENCE
                deciding = not descriptive and n >= SHORTCUT_CELL_MINIMUM and not exempt
                above = 100 * correct > SHORTCUT_CEILING * n
                cells.append({"category": category, "language": language, "heuristic": name, "n": n,
                              "correct": correct, "ceiling_percent": SHORTCUT_CEILING, "exempt": exempt,
                              "decides": deciding, "over_ceiling": above, "blocks": deciding and above})
    return cells


def shortcut_verdict_cells(items):
    """Describe the same whole-question outcomes by oracle verdict."""
    counts, hits = Counter(), Counter()
    for item in items:
        verdict = item["verdict"]
        if verdict not in {"present", "absent"}:
            raise ValueError("whole-question verdict must be present or absent")
        key = verdict, item["category"], item["language"]
        counts[key] += 1
        for name, outcome in item["outcomes"].items():
            hits[(*key, name)] += outcome["completed"]
    return [
        {"verdict": verdict, **cell}
        for verdict in ("present", "absent")
        for cell in _shortcut_cells(Counter({key[1:]: n for key, n in counts.items() if key[0] == verdict}),
                                    Counter({key[1:]: n for key, n in hits.items() if key[0] == verdict}),
                                    descriptive=True)
    ]


def shortcut_check(pairs, *, context_budget, tokenizer_path, attempt_level=None):
    """Evidence 1.79 §6.6, using capture text and whole-question completion."""
    from .analysis import METHOD, _exact, _fraction
    from upms.refsize import ReferenceTokens

    alpha = None if attempt_level is None else _fraction(attempt_level)
    if alpha is not None and not 0 < alpha <= _fraction("1/20"):
        raise ValueError("invalid paired attempt level")

    if type(context_budget) is not int or context_budget <= 0:
        raise ValueError("a reference-token context budget is required")
    tokenizer = ReferenceTokens(tokenizer_path)
    denominators, hits = Counter(), Counter()
    items, episode_digests, versions, banks = [], [], set(), set()
    for public, oracle in pairs:
        if public["split"] != "development" or oracle["split"] != "development":
            raise ValueError("shortcuts are measured on development episodes only")
        if oracle.get("context_budget") != context_budget or oracle.get("tokenizer") != tokenizer.identity:
            raise ValueError("diagnostic budget and tokenizer must match the generator")
        versions.add(oracle["version"])
        banks.add(oracle["phrase_bank"])
        episode_digest = digest([public, oracle])
        episode_digests.append(episode_digest)
        events = [{"id": event["id"], "text": text.casefold(), "tokens": tokenizer.count(text),
                   "words": content_words(text)}
                  for event in public["events"] if (text := event["arguments"]["text"])]
        for question, key in zip(public["questions"], oracle["answers"], strict=True):
            if question["id"] != key["question"]:
                raise ValueError("question and private key identities differ")
            category, language = question["category"], public["language"]
            denominators[category, language] += 1
            outcomes = {}
            for name in SHORTCUTS:
                predictions, used = _shortcut_question(question, events, context_budget, name)
                parts = []
                for observed, expected in zip(predictions, key["parts"], strict=True):
                    value, citation = observed["value"], observed["citation"]
                    if expected["value"] is None:
                        correct = value is None
                    else:
                        correct = value == str(expected["value"]).casefold() and any(
                            all(citation == span["event"] for span in bundle) for bundle in expected["bundles"])
                    parts.append(correct)
                completed = all(parts)
                hits[category, language, name] += completed
                outcomes[name] = {"completed": completed, "parts": parts, "context_tokens": used,
                                  "predictions": predictions}
            items.append({"episode_digest": episode_digest, "question": question["id"],
                          "category": category, "language": language, "verdict": key["verdict"],
                          "outcomes": outcomes})
    if len(versions) != 1 or len(banks) != 1:
        raise ValueError("measure a single nonempty generator version at a time")
    cells = _shortcut_cells(denominators, hits)
    return {"method": METHOD, "alpha": None if alpha is None else _exact(alpha),
            "generator": versions.pop(), "phrase_bank": banks.pop(), "shortcuts": SHORTCUT_VERSION,
            "context_budget": context_budget, "tokenizer": tokenizer.identity,
            "episode_digests": episode_digests, "population_digest": digest(episode_digests),
            "cells": cells, "verdict_cells": shortcut_verdict_cells(items), "items": items,
            "passes": not any(cell["blocks"] for cell in cells)}
