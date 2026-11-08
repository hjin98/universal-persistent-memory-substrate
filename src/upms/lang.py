"""Language tags for captured text (D4 0.36 §8.3; detector an initial default, §22).

Text is split into spans at **script** boundaries and at **language-run**
boundaries, then each span gets a BCP 47 language, an ISO 15924 script and a
confidence from a deterministic local detector (lingua); below 0.8 the tag is
``und`` (core §14.2). Spans are UTF-8 byte ranges that are disjoint and cover
the text. Detection never decides a typed value (core §5.9).

**Segmentation** (reading I-12):

* Script runs: Han, Latin, Hiragana, Katakana and other scripts; characters
  common to scripts (digits, punctuation, spaces) join the run they follow.
* Han runs next to kana (with only common characters between) form one
  Japanese-candidate cluster, detected as a whole, so kanji in Japanese text
  are not tagged Chinese.
* Runs of every alphabetic script (Latin, Cyrillic, Greek and the rest) are
  split into sentences (at ``.``, ``!`` or ``?`` followed by white space).
  Inside every sentence of two or more words, lingua's multi-language
  detection proposes run boundaries, each snapped to clause punctuation
  (``,``, ``;``, ``:``) within 25 characters or else to a word boundary, and
  kept when each side has at least three words, the two sides' top candidate
  languages differ and at least one side is confident; a clause boundary is also kept when the two sides' top
  candidates differ and both are confident. Every piece is then
  detected under the confidence rule below, and neighbouring pieces of one
  script and language are merged (F-I3-03, F-I4-07). A switch that neither
  rule finds (for example where one side is too short to be confident) stays
  inside one span, which is then tagged by the whole span's detection.

**Chinese script** (for D4 §9.1's routing of ``zh-Hans``): a Chinese run is
``Hans`` if it contains characters encodable in GB 2312 but not Big5 and none
of the reverse, ``Hant`` in the reverse case, and ``Hani`` (ambiguous) when it
has neither or both. Only ``Hans`` routes to the Chinese dictionary analyzer;
``Hant`` and ``Hani`` fall back to n-grams and are reported as degraded.

**Confidence**: lingua's confidence is relative to the languages compared.
The all-language detector picks the candidate; a pilot candidate (English,
Chinese) takes its confidence from a detector over the pilot languages only;
any other candidate keeps its all-language confidence. The fixed evaluation
set in ``tests/test_lang.py`` records the outcomes this rule gives.

**Determinism**: lingua's confidence values vary between calls on the same
text in about the 16th significant digit (observed 8 November 2026, lingua
2.2.0, all languages; probably parallel summation). Confidences are therefore
quantized to 6 decimals before they are stored or compared with the
threshold. Residual: a value within about 1e-16 of a quantization boundary can
still round either way (about one span in 10^9).
"""
from __future__ import annotations

import importlib.metadata
import re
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
    language: str          # BCP 47 primary language subtag, or "und"
    script: str            # ISO 15924, e.g. "Latn", "Hans", "Hant", "Hani", "Hira", "Zyyy"
    confidence: float | None


# ISO 15924 codes for scripts by the first word of their characters' Unicode names.
_NAMED_SCRIPTS = {
    "LATIN": "Latn", "CYRILLIC": "Cyrl", "GREEK": "Grek", "ARABIC": "Arab", "HEBREW": "Hebr",
    "HIRAGANA": "Hira", "KATAKANA": "Kana", "HANGUL": "Hang", "DEVANAGARI": "Deva", "THAI": "Thai",
    "ARMENIAN": "Armn", "GEORGIAN": "Geor", "BENGALI": "Beng", "TAMIL": "Taml", "TELUGU": "Telu",
    "KANNADA": "Knda", "MALAYALAM": "Mlym", "GUJARATI": "Gujr", "GURMUKHI": "Guru", "ORIYA": "Orya",
    "SINHALA": "Sinh", "LAO": "Laoo", "TIBETAN": "Tibt", "MYANMAR": "Mymr", "KHMER": "Khmr",
    "ETHIOPIC": "Ethi", "THAANA": "Thaa", "SYRIAC": "Syrc", "MONGOLIAN": "Mong", "CHEROKEE": "Cher",
    "BOPOMOFO": "Bopo", "YI": "Yiii", "CANADIAN": "Cans", "RUNIC": "Runr", "OGHAM": "Ogam",
}
_CJK = {"Hani", "Hira", "Kana"}
_SENTENCE_END = re.compile(r"[.!?。！？]\s*")


def _script(ch: str) -> str:
    """The character's script: ``Hani`` for Han; an ISO 15924 code where the table has one;
    otherwise ``Zzzz:<NAME>``, keyed by the first word of its Unicode name, so that two
    scripts the table lacks are still told apart (F-I5-04). ``Zyyy`` for characters common
    to scripts (digits, punctuation, symbols, spaces) and ``Zinh`` for combining marks,
    which belong to the character they follow."""
    cp = ord(ch)
    if (0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF or 0x20000 <= cp <= 0x2EBEF
            or 0xF900 <= cp <= 0xFAFF):
        return "Hani"
    cat = unicodedata.category(ch)
    if cat[0] == "M":
        return "Zinh"
    if cat[0] == "L":
        word = unicodedata.name(ch, "").split(" ")[0]
        if word in ("MODIFIER", ""):
            return "Zyyy"
        return _NAMED_SCRIPTS.get(word, "Zzzz:" + word)
    return "Zyyy"


def _iso(script: str) -> str:
    """The ISO 15924 code recorded on a span: ``Zzzz`` for scripts outside the table."""
    return "Zzzz" if script.startswith("Zzzz:") else script


def script_runs(text: str) -> list[tuple[int, int, str]]:
    """Character runs ``(start, end, script)``; common characters join the run they follow
    (or, at the start, the run they precede)."""
    runs: list[list] = []
    for i, ch in enumerate(text):
        s = _script(ch)
        if runs and (s in ("Zyyy", "Zinh") or runs[-1][2] == s):
            runs[-1][1] = i + 1
        elif runs and runs[-1][2] == "Zyyy":
            runs[-1][1], runs[-1][2] = i + 1, s     # a leading common run joins the first script
        else:
            runs.append([i, i + 1, s])
    return [tuple(r) for r in runs]


def chinese_script(text: str) -> str:
    """Hans, Hant or Hani (ambiguous), by GB 2312 / Big5 encodability of the Han characters."""
    simplified = traditional = 0
    for ch in text:
        if _script(ch) != "Hani":
            continue
        gb = _encodes(ch, "gb2312")
        big5 = _encodes(ch, "big5")
        simplified += gb and not big5
        traditional += big5 and not gb
    if simplified and not traditional:
        return "Hans"
    if traditional and not simplified:
        return "Hant"
    return "Hani"


def _encodes(ch: str, codec: str) -> bool:
    try:
        ch.encode(codec)
        return True
    except UnicodeEncodeError:
        return False


@lru_cache(maxsize=1)
def _detectors():
    from lingua import Language, LanguageDetectorBuilder
    return (LanguageDetectorBuilder.from_all_languages().build(),
            LanguageDetectorBuilder.from_languages(Language.ENGLISH, Language.CHINESE).build())


def candidate(text: str) -> tuple[str | None, float | None]:
    """The detector's top candidate language and its confidence under the rule, before the
    threshold is applied; ``(None, None)`` for text with no letters."""
    tag_, conf = _detect(text)
    return tag_, conf


def detect(text: str) -> tuple[str, float | None]:
    """BCP 47 primary tag and confidence for one segment, by the rule in the module docstring."""
    code, conf = _detect(text)
    if code is None:
        return "und", None
    return (code if conf >= THRESHOLD else "und"), conf


def _detect(text: str) -> tuple[str | None, float | None]:
    if not any(_script(c) not in ("Zyyy", "Zinh") for c in text):
        return None, None
    all_langs, pilot = _detectors()
    values = all_langs.compute_language_confidence_values(text)
    if not values:
        return None, None
    top = values[0]
    code = top.language.iso_code_639_1.name.lower()
    if code in PILOT:
        conf = next((v.value for v in pilot.compute_language_confidence_values(text)
                     if v.language == top.language), 0.0)
    else:
        conf = top.value
    conf = round(conf, 6)                       # see "Determinism" in the module docstring
    return code, conf


_CLAUSE_END = re.compile(r"[,;:]\s+")
SNAP_WINDOW = 25
MIN_PROPOSED_WORDS = 3          # a lingua-proposed cut needs this many words on each side


def _language_runs(text: str, start: int, end: int) -> list[tuple[int, int]]:
    """Language runs inside one sentence of an alphabetic script (F-I3-03, F-I4-07).

    Every sentence of two or more words is examined. lingua's proposed run
    boundaries, snapped to clause punctuation within 25 characters or else to a
    word boundary, are kept when each side has at least three words, the two
    sides' top candidates differ and at least one side is confident; every clause boundary (``,``, ``;``, ``:``) is
    kept when the two sides' top candidates differ and both are confident. A
    single-language sentence is thus not cut at its commas or at a spurious
    proposal.
    """
    sentence = text[start:end]
    if len(sentence.split()) < 2:
        return [(start, end)]                    # one word holds one language
    all_langs, _ = _detectors()
    proposed = [r.start_index for r in all_langs.detect_multiple_languages_of(sentence)][1:]
    clauses = [m.end() for m in _CLAUSE_END.finditer(sentence)]
    cuts = set()
    for b in proposed:
        near = [c for c in clauses if abs(c - b) <= SNAP_WINDOW]
        if near:
            cut = min(near, key=lambda c: (abs(c - b), c))
        else:
            spaces = [i + 1 for i, ch in enumerate(sentence) if ch.isspace()]
            if not spaces:
                continue
            cut = min(spaces, key=lambda c: (abs(c - b), c))
        if 0 < cut < len(sentence) and min(len(sentence[:cut].split()), len(sentence[cut:].split())) >= MIN_PROPOSED_WORDS \
                and _distinct(sentence[:cut], sentence[cut:], one_confident=True):
            cuts.add(cut)
    for c in clauses:
        if c in cuts or not 0 < c < len(sentence):
            continue
        if _distinct(sentence[:c], sentence[c:], one_confident=False):
            cuts.add(c)
    bounds = [0, *sorted(cuts), len(sentence)]
    return [(start + a, start + b) for a, b in zip(bounds, bounds[1:]) if b > a]


def _distinct(left: str, right: str, *, one_confident: bool) -> bool:
    """Whether a boundary separates two languages: the two sides' top candidates differ, and
    at least one side (lingua's proposals) or both sides (clause boundaries) are confident."""
    lc, lconf = candidate(left)
    rc, rconf = candidate(right)
    if lc is None or rc is None or lc == rc:
        return False
    confident = [x is not None and x >= THRESHOLD for x in (lconf, rconf)]
    return any(confident) if one_confident else all(confident)


def _segments(text: str) -> list[tuple[int, int, list[tuple[int, int, str]]]]:
    """Detection segments ``(start, end, script runs inside)``: CJK clusters with kana, Latin
    sentences, and every other script run on its own."""
    runs = script_runs(text)
    segs: list[tuple[int, int, list]] = []
    i = 0
    while i < len(runs):
        start, end, script = runs[i]
        if script in _CJK:
            j = i
            while j + 1 < len(runs) and runs[j + 1][2] in _CJK:
                j += 1
            cluster = runs[i:j + 1]
            if any(r[2] in ("Hira", "Kana") for r in cluster):
                segs.append((cluster[0][0], cluster[-1][1], cluster))      # one Japanese candidate
            else:
                segs.extend((r[0], r[1], [r]) for r in cluster)
            i = j + 1
            continue
        if script not in ("Zyyy", "Zinh"):           # every alphabetic script (F-I4-07, F-I5-04)
            pos = start
            sentences = []
            for m in _SENTENCE_END.finditer(text, start, end):
                sentences.append((pos, m.end()))
                pos = m.end()
            if pos < end:
                sentences.append((pos, end))
            for a, b in sentences:
                for x, y in _language_runs(text, a, b):
                    segs.append((x, y, [(x, y, script)]))
        else:
            segs.append((start, end, [runs[i]]))
        i += 1
    return segs


def tag(text: str) -> list[TaggedSpan]:
    """Disjoint spans covering ``text`` (UTF-8 byte offsets), each with its tag."""
    pieces: list[tuple[int, int, str, str, float | None]] = []   # char start, end, lang, script, conf
    for start, end, runs in _segments(text):
        lang, conf = detect(text[start:end])
        for rs, re_, script in runs:
            if script == "Hani" and lang == "zh":
                script = chinese_script(text[rs:re_])
            last = pieces[-1] if pieces else None
            if last and last[1] == rs and last[2] == lang and last[3] == script \
                    and script not in ("Hani", "Hans", "Hant", "Hira", "Kana"):
                # neighbouring pieces of one alphabetic script in one language form one run
                merged_conf = None if last[4] is None or conf is None else min(last[4], conf)
                pieces[-1] = (last[0], re_, lang, script, merged_conf)
            else:
                pieces.append((rs, re_, lang, script, conf))
    out, byte = [], 0
    for cs, ce, lang, script, conf in pieces:
        n = len(text[cs:ce].encode("utf-8"))
        out.append(TaggedSpan(byte, byte + n, lang, _iso(script), conf))
        byte += n
    return out
