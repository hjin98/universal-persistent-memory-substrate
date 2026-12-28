"""Language tags for captured text (D4 0.38 §8.3; detector an initial default, §22).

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
  split into sentences (at ``.``, ``!`` or ``?`` before white space or the end; white space after it belongs to it). A
  sentence longer than ``SENTENCE_LENGTH`` characters, such as a JSON file,
  also ends at the last line end within that length, or if there is none at
  the last white space within it. A longer run without white space is one
  sentence, and only the detector sees it in pieces of that length. Every
  shorter sentence stays whole (F-P1-01: the work grows with the square of a
  sentence's or a word's length).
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

**Process and batches** (F-CT2-02): ``tag`` runs ``identify`` in a process of its own
(``language_worker``). ``identify`` hands lingua many sentences at a time. The sentences are
independent, so the result is that of one call for each; ``tests/reference_language.py`` keeps
that serial form.

**Chinese script** (for D4 §9.1's routing of Chinese text): a Chinese run is
``Hans`` if it contains characters encodable in GB 2312 but not Big5 and none
of the reverse, ``Hant`` in the reverse case, and ``Hani`` (ambiguous) when it
has neither or both. ``Hans`` and ``Hani`` route to the Chinese dictionary
analyzer; ``Hant`` falls back to n-grams and is reported as degraded.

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

import hashlib
import importlib.metadata
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

THRESHOLD = 0.8
PILOT = ("en", "zh")
BATCH_TEXTS = 4096                  # what one native call takes: the result does not depend on either
BATCH_CHARACTERS = 1 << 24
DETECTOR = "lingua-language-detector " + importlib.metadata.version("lingua-language-detector")


def binding():
    """Restore binds the processor rule as well as the detector binary."""
    return {**_detector_binding(), "version": version()}


@lru_cache(maxsize=1)
def _detector_binding():
    dist = importlib.metadata.distribution("lingua-language-detector")
    model = next(path for path in dist.files if path.parts[0] == "lingua" and path.suffix == ".so")
    with dist.locate_file(model).open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"identity": "upms.lang", "model_hash": digest, "endpoint": "local"}


@dataclass(frozen=True)
class TaggedSpan:
    byte_start: int
    byte_end: int
    language: str          # BCP 47 primary language subtag, or "und"
    script: str            # ISO 15924, e.g. "Latn", "Hans", "Hant", "Hani", "Hira", "Zyyy"
    confidence: float | None


_CJK = {"Hani", "Hira", "Kana"}
_SENTENCE_END = re.compile(r"(?:\.(?=\s|$)|!(?=\s|$)|\?(?=\s|$)|[。！？])\s*")
SENTENCE_LENGTH = 2000              # characters; a longer sentence is divided at line ends or white space
_PART = re.compile(rf"(?s:.{{0,{SENTENCE_LENGTH - 1}}}[\r\n]|.{{0,{SENTENCE_LENGTH - 1}}}\s|\S+)\s*")


def version():
    return (f"{DETECTOR}; I-12/v3 line-space-word/{SENTENCE_LENGTH} "
            f"threshold/{THRESHOLD} pilot/{','.join(PILOT)} {script_data_version()}")


@lru_cache(maxsize=1)
def _script_pattern():
    """One pattern with a named group per Unicode script, named by its ISO 15924 code, from the
    Unicode Script property data of the pinned ``regex`` package (F-I6-01)."""
    import regex
    import regex._regex_core as core
    codes: dict[int, str] = {}
    for name, value in core.PROPERTIES["SCRIPT"][1].items():
        if len(name) == 4 and name.isalpha():
            codes.setdefault(value, name.title())
    return regex.compile("|".join(f"(?P<{c}>\\p{{sc={c}}})" for _, c in sorted(codes.items())))


@lru_cache(maxsize=1 << 16)
def _script(ch: str) -> str:
    """The character's Unicode script as an ISO 15924 code (``Zyyy`` common, ``Zinh``
    inherited, ``Zzzz`` unknown). Inherited characters (combining marks) belong to the
    character they follow; common ones join the run they follow."""
    m = _script_pattern().match(ch)
    return m.lastgroup if m else "Zzzz"


def _iso(script: str) -> str:
    return script


def script_data_version() -> str:
    import regex
    return f"regex {regex.__version__} (Unicode Script property)"


def script_runs(text: str) -> list[tuple[int, int, str]]:
    """Character runs ``(start, end, script)``; common characters join the run they follow
    (or, at the start, the run they precede)."""
    runs: list[list] = []
    for i, ch in enumerate(text):
        s = _script(ch)
        if runs and (s in ("Zyyy", "Zinh", "Zzzz") or runs[-1][2] == s):
            runs[-1][1] = i + 1
        elif runs and runs[-1][2] == "Zyyy":
            runs[-1][1], runs[-1][2] = i + 1, s     # a leading common run joins the first script
        else:
            runs.append([i, i + 1, s])
    return [tuple(r) for r in runs]


def has_han(text: str) -> bool:
    return any(_script(ch) == "Hani" for ch in text)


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


def _batches(texts):
    """``texts`` in order, in lists that bound what one native call holds."""
    batch, size = [], 0
    for text in texts:
        if batch and (len(batch) == BATCH_TEXTS or size + len(text) > BATCH_CHARACTERS):
            yield batch
            batch, size = [], 0
        batch.append(text)
        size += len(text)
    if batch:
        yield batch


def _detect(texts):
    """For each text the detector's top candidate language and its confidence under the rule, before
    the threshold is applied; ``(None, None)`` for a text with no letters."""
    all_langs, pilot = _detectors()
    for batch in _batches(texts):
        found: list[tuple[str | None, float | None]] = [(None, None)] * len(batch)
        lettered = [n for n, text in enumerate(batch) if any(_script(c) not in ("Zyyy", "Zinh") for c in text)]
        in_pilot = []
        for n, values in zip(lettered, all_langs.compute_language_confidence_values_in_parallel(
                [batch[n] for n in lettered]), strict=True):
            if not values:
                continue
            top = values[0]
            code = top.language.iso_code_639_1.name.lower()
            if code in PILOT:
                in_pilot.append((n, code, top.language))
            else:
                found[n] = code, top.value
        for (n, code, language), values in zip(in_pilot, pilot.compute_language_confidence_values_in_parallel(
                [batch[n] for n, _, _ in in_pilot]), strict=True):
            found[n] = code, next((v.value for v in values if v.language == language), 0.0)
        for code, conf in found:                    # rounded: see "Determinism" in the module docstring
            yield code, None if conf is None else round(conf, 6)


def _shown(text: str, script: str) -> str:
    """What the detector gets of a segment. An alphabetic one of more than ``SENTENCE_LENGTH`` characters is
    a run without white space."""
    if len(text) <= SENTENCE_LENGTH or script in _CJK or script in ("Zyyy", "Zinh"):
        return text
    return " ".join(text[at:at + SENTENCE_LENGTH] for at in range(0, len(text), SENTENCE_LENGTH))


def _tagged(code: str | None, conf: float | None) -> tuple[str, float | None]:
    """BCP 47 primary tag and confidence for one candidate, by the rule in the module docstring."""
    if code is None:
        return "und", None
    return (code if conf >= THRESHOLD else "und"), conf


_CLAUSE_END = re.compile(r"[,;:]\s+")
SNAP_WINDOW = 25
MIN_PROPOSED_WORDS = 3          # a lingua-proposed cut needs this many words on each side


def _language_runs(text: str, sentences: list[tuple[int, int]]) -> list[list[tuple[int, int]]]:
    """Language runs inside each sentence of an alphabetic script (F-I3-03, F-I4-07).

    Every sentence of two or more words is examined. lingua's proposed run
    boundaries, snapped to clause punctuation within 25 characters or else to a
    word boundary, are kept when each side has at least three words, the two
    sides' top candidates differ and at least one side is confident; every clause boundary (``,``, ``;``, ``:``) is
    kept when the two sides' top candidates differ and both are confident. A
    single-language sentence is thus not cut at its commas or at a spurious
    proposal. No sentence's runs depend on another's, so each step takes all sentences together.
    """
    examined = {n: text[start:end] for n, (start, end) in enumerate(sentences)}
    for n, sentence in list(examined.items()):
        if len(sentence.split()) < 2:
            del examined[n]                      # one word holds one language
    all_langs, _ = _detectors()
    found = (runs for batch in _batches(examined.values())
             for runs in all_langs.detect_multiple_languages_in_parallel_of(batch))
    clauses = {n: [m.end() for m in _CLAUSE_END.finditer(sentence)] for n, sentence in examined.items()}
    cuts: dict[int, set[int]] = {n: set() for n in examined}
    proposed = [(n, cut) for (n, sentence), runs in zip(examined.items(), found, strict=True)
                for cut in dict.fromkeys(_snapped(sentence, [r.start_index for r in runs][1:], clauses[n]))]
    for n, cut in _distinct(examined, proposed, one_confident=True):
        cuts[n].add(cut)
    at_clauses = [(n, c) for n, sentence in examined.items() for c in clauses[n]
                  if c not in cuts[n] and 0 < c < len(sentence)]
    for n, cut in _distinct(examined, at_clauses, one_confident=False):
        cuts[n].add(cut)
    out = []
    for n, (start, end) in enumerate(sentences):
        bounds = [start, *(start + cut for cut in sorted(cuts.get(n, ()))), end]
        out.append(list(zip(bounds, bounds[1:])))
    return out


def _snapped(sentence: str, proposed: list[int], clauses: list[int]):
    """lingua's proposed boundaries, each at a clause or word boundary with enough words on both sides."""
    spaces = [i + 1 for i, ch in enumerate(sentence) if ch.isspace()] if proposed else []
    for b in proposed:
        near = [c for c in clauses if abs(c - b) <= SNAP_WINDOW] or spaces
        if not near:
            continue
        cut = min(near, key=lambda c: (abs(c - b), c))
        if 0 < cut < len(sentence) and min(len(sentence[:cut].split()), len(sentence[cut:].split())) >= MIN_PROPOSED_WORDS:
            yield cut


def _distinct(sentences: dict[int, str], cuts: list[tuple[int, int]], *, one_confident: bool):
    """The ``cuts`` that separate two languages: the two sides' top candidates differ, and
    at least one side (lingua's proposals) or both sides (clause boundaries) are confident."""
    sides = _detect(side for n, cut in cuts for side in (sentences[n][:cut], sentences[n][cut:]))
    for cut, (lc, lconf), (rc, rconf) in zip(cuts, sides, sides):
        if lc is None or rc is None or lc == rc:
            continue
        confident = [conf >= THRESHOLD for conf in (lconf, rconf)]
        if any(confident) if one_confident else all(confident):
            yield cut


def _segments(text: str):
    """Detection segments ``(start, end, script runs inside)`` in order: CJK clusters with kana, the
    language runs of each sentence of an alphabetic script, and every other script run on its own."""
    segs, sentences = _undivided(text)
    for first in range(0, len(segs), BATCH_TEXTS):
        part = segs[first:first + BATCH_TEXTS]
        inside = [(start, end) for start, end, _ in part if (start, end) in sentences]
        divided = dict(zip(inside, _language_runs(text, inside), strict=True))
        yield [seg for start, end, runs in part for seg in (
            [(x, y, [(x, y, runs[0][2])]) for x, y in divided[start, end]] if (start, end) in divided
            else [(start, end, runs)])]


def _undivided(text: str) -> tuple[list[tuple[int, int, list]], set[tuple[int, int]]]:
    """The segments before language runs are looked for, and which of them are sentences."""
    runs = script_runs(text)
    segs: list[tuple[int, int, list]] = []
    sentences: set[tuple[int, int]] = set()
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
            ends = [m.end() for m in _SENTENCE_END.finditer(text, start, end)]
            for stop in ends if ends and ends[-1] == end else [*ends, end]:
                while pos < stop:
                    cut = stop if stop - pos <= SENTENCE_LENGTH else _PART.match(text, pos, stop).end()
                    sentences.add((pos, cut))
                    segs.append((pos, cut, [(pos, cut, script)]))
                    pos = cut
        else:
            segs.append((start, end, [runs[i]]))
        i += 1
    return segs, sentences


def tag(text: str, *, seconds: float | None = None, until_mixed: bool = False) -> list[TaggedSpan]:
    """Disjoint spans covering ``text`` (UTF-8 byte offsets), each with its tag, from a process of
    their own (``language_worker``). ``until_mixed`` may end after the first spans that differ."""
    from . import language_worker
    return language_worker.call(text, seconds, until_mixed)


def identify(text: str, until_mixed: bool = False) -> list[TaggedSpan]:
    """``tag`` in this process. Its native calls hold the interpreter lock for seconds at a time, so
    only the language worker runs it (F-CT2-02)."""
    pieces: list[tuple[int, int, str, str, float | None]] = []   # char start, end, lang, script, conf
    for segments in _segments(text):
        found = _detect(_shown(text[start:end], runs[0][2]) for start, end, runs in segments)
        for (_, _, runs), candidate in zip(segments, found, strict=True):
            lang, conf = _tagged(*candidate)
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
        if until_mixed and len({piece[2:4] for piece in pieces}) > 1:
            break
    out, byte = [], 0
    for cs, ce, lang, script, conf in pieces:
        n = len(text[cs:ce].encode("utf-8"))
        out.append(TaggedSpan(byte, byte + n, lang, _iso(script), conf))
        byte += n
    return out
