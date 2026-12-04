"""Synthetic generator checks using only question text and captured passages.

A passage heuristic gets optimistic credit when one selected passage contains
every keyed value. This scores the evidence it could use, independent of prose
generation or an answer model. Absent questions are credited only on abstention.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import re

from . import plant
from .records import digest

# Set before measuring any repair variant. Individual nonempty category/language
# cells, with 100% allowed for the deliberately absent category.
CEILINGS = {"name_lookup": 0.75, "latest_mention": 0.75, "longest_passage": 0.55, "fixed_guess": 0.45}
ABSENCE = "absence_and_abstention"
_FUNCTION_WORDS = frozenset("a an and as at be by can d did do for from had has have how i in is it ll m "
                           "of on or our re s t that the their this to use ve was what when where which "
                           "who will with you".split())


def content_words(text):
    latin = set(re.findall(r"[a-z]+(?:-[a-z]+)*|\d+", text.casefold())) - _FUNCTION_WORDS
    han = {run[i:i + 2] for run in re.findall(r"[\u3400-\u9fff]+", text)
           for i in range(len(run) - 1)}
    return latin | han


def _matches(question, passages):
    prompt = question["text"].casefold()
    # Exact subject labels are recognized from the question, with a lexical
    # fallback for descriptions. The candidate passages are in transcript order.
    labeled = re.findall(r"「([^」]+)」|“([^”]+)”", prompt)
    if labeled:
        labels = [next(word for word in pair if word) for pair in labeled]
        return [text for text, _ in passages if any(label in text.casefold() for label in labels)]
    words = content_words(prompt)
    ranked = [(text, len(words & index)) for text, index in passages]
    best = max((overlap for _, overlap in ranked), default=0)
    return [text for text, overlap in ranked if overlap == best] if best else []


def _scores(public, oracle):
    passages = [(event["arguments"]["text"], content_words(event["arguments"]["text"]))
                for event in public["events"]]
    for question, key in zip(public["questions"], oracle["answers"], strict=True):
        matches = _matches(question, passages)
        category = question["category"]
        kind = plant.CATEGORIES[category][0]
        choices = plant.KINDS[kind]
        guess = choices[-2 if question["language"] == "en" else -1][0]
        candidates = {"name_lookup": matches[0] if matches else None,
                      "latest_mention": matches[-1] if matches else None,
                      "longest_passage": max(matches, key=len) if matches else None}
        values = [p["value"] for p in key["parts"]]
        absent = key["verdict"] == "absent"
        scores = {name: passage is None if absent else passage is not None and
                  all(str(value).casefold() in passage.casefold() for value in values)
                  for name, passage in candidates.items()}
        scores["fixed_guess"] = not absent and all(value == guess for value in values)
        yield category, public["language"], absent, scores


def measure(pairs):
    denominators, hits = Counter(), Counter()
    episodes = 0
    items = []
    population = hashlib.sha256()
    for public, oracle in pairs:
        episodes += 1
        episode_digest = digest([public, oracle])
        population.update(bytes.fromhex(episode_digest))
        for position, (category, language, absent, scores) in enumerate(_scores(public, oracle)):
            for stratum in (language, "all"):
                key = category, stratum
                denominators[key] += 1
                for name, hit in scores.items():
                    hits[(*key, name)] += hit
            items.append({"episode_digest": episode_digest, "question_index": position,
                          "category": category, "language": language, "absent": absent, "scores": scores})
    cells = []
    for (category, language), denominator in sorted(denominators.items()):
        for name, default in CEILINGS.items():
            limit = 1.0 if category == ABSENCE else default
            numerator = hits[category, language, name]
            cells.append({"category": category, "language": language, "heuristic": name,
                          "correct": numerator, "n": denominator, "ceiling": limit,
                          "passes": numerator / denominator <= limit})
    return {"episodes": episodes, "population_digest": population.hexdigest(),
            "cells": cells, "items": items}
