"""The language identifier as it was before F-CT2-02: one text at a time, one native call after another.

A frozen copy of the segmentation and of the confidence rule (reading I-12) from commit d0a90b4. The
repair had to keep every span, boundary and confidence, so this is the expected result for ``lang.identify``,
which takes the same steps in batches. One rule is newer: ``_parts`` divides a sentence of more than 2000
characters (F-P1-01), written out here character by character. ``tag`` shows the detector a longer run
without white space with a space after every 2000 characters. Shared with the product, and unchanged by the repair: the characters'
scripts, ``script_runs``, ``chinese_script``, the detectors and the thresholds. ``tests/test_lang.py`` states
the outcomes themselves."""
from __future__ import annotations

from upms.lang import (MIN_PROPOSED_WORDS, PILOT, SNAP_WINDOW, THRESHOLD, TaggedSpan, _CJK, _CLAUSE_END,
                       _SENTENCE_END, _detectors, _script, chinese_script, script_runs)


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
    lc, lconf = _detect(left)
    rc, rconf = _detect(right)
    if lc is None or rc is None or lc == rc:
        return False
    confident = [x is not None and x >= THRESHOLD for x in (lconf, rconf)]
    return any(confident) if one_confident else all(confident)


def _parts(text: str, start: int, end: int):
    """A sentence of more than 2000 characters also ends at the last line end within them, else at the last
    white space within them, else at the first after them. The white space that follows stays with it."""
    while end - start > 2000:
        first = range(start, start + 2000)
        ends = [i for i in first if text[i] in "\r\n"] or [i for i in first if text[i].isspace()]
        cut = ends[-1] + 1 if ends else next((i for i in range(start + 2000, end) if text[i].isspace()), end)
        while cut < end and text[cut].isspace():
            cut += 1
        yield start, cut
        start = cut
    if start < end:
        yield start, end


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
            for a, b in [part for a, b in sentences for part in _parts(text, a, b)]:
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
        shown = text[start:end]
        if len(shown) > 2000 and runs[0][2] not in ("Hani", "Hira", "Kana", "Zyyy", "Zinh"):
            shown = "".join(c + " " * (i % 2000 == 0 and i < len(shown)) for i, c in enumerate(shown, 1))
        lang, conf = detect(shown)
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
        out.append(TaggedSpan(byte, byte + n, lang, script, conf))
        byte += n
    return out
