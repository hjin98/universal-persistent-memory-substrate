"""Language tags for captured text (D4 0.36 §8.3; detector an initial default, §22).

Text is split into spans at script boundaries (Han, Latin, other scripts);
characters common to scripts (digits, punctuation, spaces) join the run they
follow. Each span gets a BCP 47 tag and a script from a deterministic local
detector (lingua), with its confidence; below 0.8 the tag is ``und`` (core
§14.2). Spans are UTF-8 byte ranges that are disjoint and cover the text.

**The confidence rule** (reading I-12 in README.md). lingua's confidence is
relative to the languages it compares. Over all of its languages, a plain
English sentence scores about 0.6, so the 0.8 threshold would tag most English
``und``; over the pilot languages alone, French text is called English with
high confidence. So: the all-language detector picks the candidate; a pilot
candidate (English, Chinese) takes its confidence from the pilot-only
detector; any other candidate keeps its all-language confidence. Detection
never decides a typed value (core §5.9).

Not done here: splitting runs of one script by language (a Latin run mixing
English and French gets one tag, ``und`` when neither is confident), and
telling Traditional from Simplified Chinese (both are tagged ``zh`` with script
``Hani``).
"""
from __future__ import annotations

import importlib.metadata
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

THRESHOLD = 0.8
PILOT = ("en", "zh")
DETECTOR = "lingua-language-detector " + importlib.metadata.version("lingua-language-detector")


@dataclass(frozen=True)
class TaggedSpan:
    byte_start: int
    byte_end: int
    language: str          # BCP 47 primary tag, or "und"
    script: str            # ISO 15924: "Latn", "Hani", a few others, "Zzzz", or "Zyyy" (common only)
    confidence: float | None


_NAMED_SCRIPTS = {"CYRILLIC": "Cyrl", "GREEK": "Grek", "ARABIC": "Arab", "HEBREW": "Hebr",
                  "HIRAGANA": "Hira", "KATAKANA": "Kana", "HANGUL": "Hang", "DEVANAGARI": "Deva",
                  "THAI": "Thai", "ARMENIAN": "Armn", "GEORGIAN": "Geor"}


def _script(ch: str) -> str:
    """ISO 15924 code of a character: Hani, Latn, a few others by name, Zzzz, or Zyyy (common)."""
    cp = ord(ch)
    if (0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF or 0x20000 <= cp <= 0x2EBEF
            or 0xF900 <= cp <= 0xFAFF):
        return "Hani"
    if unicodedata.category(ch)[0] in "LM":
        name = unicodedata.name(ch, "")
        if name.startswith("LATIN"):
            return "Latn"
        return _NAMED_SCRIPTS.get(name.split(" ")[0], "Zzzz")
    return "Zyyy"          # common: digits, punctuation, symbols, spaces


def script_runs(text: str) -> list[tuple[int, int, str]]:
    """Character runs ``(start, end, script)``; common characters join the run they follow
    (or, at the start, the run they precede)."""
    runs: list[list] = []
    for i, ch in enumerate(text):
        s = _script(ch)
        if runs and (s == "Zyyy" or runs[-1][2] == s):
            runs[-1][1] = i + 1
        elif runs and runs[-1][2] == "Zyyy":
            runs[-1][1], runs[-1][2] = i + 1, s     # a leading common run joins the first script
        else:
            runs.append([i, i + 1, s])
    return [tuple(r) for r in runs]


@lru_cache(maxsize=1)
def _detectors():
    from lingua import Language, LanguageDetectorBuilder
    return (LanguageDetectorBuilder.from_all_languages().build(),
            LanguageDetectorBuilder.from_languages(Language.ENGLISH, Language.CHINESE).build())


def detect(text: str) -> tuple[str, float | None]:
    """BCP 47 primary tag and confidence for one run, by the rule in the module docstring."""
    if not any(_script(c) != "Zyyy" for c in text):
        return "und", None
    all_langs, pilot = _detectors()
    values = all_langs.compute_language_confidence_values(text)
    if not values:
        return "und", None
    top = values[0]
    code = top.language.iso_code_639_1.name.lower()
    if code in PILOT:
        conf = next((v.value for v in pilot.compute_language_confidence_values(text)
                     if v.language == top.language), 0.0)
    else:
        conf = top.value
    return (code if conf >= THRESHOLD else "und"), conf


def tag(text: str) -> list[TaggedSpan]:
    """Disjoint spans covering ``text`` (UTF-8 byte offsets), each with its tag."""
    out, byte = [], 0
    for start, end, script in script_runs(text):
        run = text[start:end]
        n = len(run.encode("utf-8"))
        lang, conf = detect(run)
        out.append(TaggedSpan(byte, byte + n, lang, script, conf))
        byte += n
    return out
