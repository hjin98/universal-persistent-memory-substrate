"""Original byte regions, section paths and windows for D4 §9.7."""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
import re

import regex

from .embedding import Version
from .errors import UpmsError

_ATX = re.compile(r" {0,3}(#{1,6})(?:[ \t]+(.*)|$)")
_SETEXT = re.compile(r" {0,3}(=+|-+)[ \t]*$")
_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
_LIST = re.compile(r"[ \t]*(?:[-+*]|\d{1,9}[.)])[ \t]+")
_TABLE = re.compile(r"[ \t]*\|?[ \t]*:?-{1,}:?[ \t]*(?:\|[ \t]*:?-{1,}:?[ \t]*)+\|?[ \t]*$")
_LINE = re.compile(r"[^\r\n]*(?:\r\n|\r|\n|$)")
_PUNCTUATION = regex.compile(r"\p{Sentence_Break=ATerm}|\p{Sentence_Break=STerm}|[。！？；]")
_IGNORED = regex.compile(r"[\p{Sentence_Break=Extend}\p{Sentence_Break=Format}]+")
_TRAIL = regex.compile(r"\p{Sentence_Break=Close}*\p{Sentence_Break=Sp}*"
                       r"(?:\r\n|[\r\n\u0085\u2028\u2029])?")
_LOWER_AHEAD = regex.compile(r"[^\p{Sentence_Break=OLetter}\p{Sentence_Break=Upper}"
                             r"\p{Sentence_Break=Lower}\p{Sentence_Break=Sep}\r\n"
                             r"\p{Sentence_Break=ATerm}\p{Sentence_Break=STerm}]*\p{Sentence_Break=Lower}")
_UPPER = regex.compile(r"\p{Sentence_Break=Upper}")
_LETTER = regex.compile(r"[\p{Sentence_Break=Upper}\p{Sentence_Break=Lower}]")
_NUMBER = regex.compile(r"\p{Sentence_Break=Numeric}")
_CONTINUE = regex.compile(r"[\p{Sentence_Break=SContinue}\p{Sentence_Break=ATerm}\p{Sentence_Break=STerm}]")
_PARAGRAPH_BREAK = re.compile(r"\r\n|[\r\n\u0085\u2028\u2029]")
_PARAGRAPH_CHARACTERS = frozenset("\r\n\u0085\u2028\u2029")
_SENTENCE_REGEX_VERSION = "2026.9.29"  # Unicode 18.0.0


@dataclass(frozen=True)
class Heading:
    level: int
    text: str
    start: int
    end: int


@dataclass(frozen=True)
class Chunk:
    number: int
    start: int
    end: int
    spans: tuple[tuple[int, int, int], ...]  # span number and clipped original byte range
    region: int
    headings: tuple[Heading, ...]


@dataclass(frozen=True)
class Region:
    start: int
    end: int
    fence: bool = False


def _lines(text):
    return [match for match in _LINE.finditer(text) if match.start() != match.end()]


def _structure(text):
    """Collect disjoint character regions and ordered heading starts."""
    lines = _lines(text)
    regions, headings = [], []
    start, i = 0, 0
    while i < len(lines):
        line = lines[i]
        body = line[0].rstrip("\r\n")
        fence = _FENCE.fullmatch(body)
        if fence and (fence[1][0] == "~" or "`" not in fence[2]):
            close = re.compile(rf" {{0,3}}{fence[1][0]}{{{len(fence[1])},}}[ \t]*$")
            pos = line.start()
            if start < pos:
                regions.append(Region(start, pos))
            i += 1
            while i < len(lines) and not close.fullmatch(lines[i][0].rstrip("\r\n")):
                i += 1
            start = lines[min(i, len(lines) - 1)].end()
            regions.append(Region(pos, start, True))
        else:
            heading = _ATX.fullmatch(body)
            underline = (_SETEXT.fullmatch(lines[i + 1][0].rstrip("\r\n"))
                         if i + 1 < len(lines) and body.strip() and not _LIST.match(body)
                         and not _SETEXT.fullmatch(body) and not body.startswith(("    ", "\t")) else None)
            if heading or underline:
                pos = line.start()
                if start < pos:
                    regions.append(Region(start, pos))
                start = pos
                if heading:
                    label = re.sub(r"[ \t]+#+[ \t]*$", "", heading[2] or "").strip()
                    headings.append((pos, len(heading[1]), label))
                else:
                    # A setext heading covers the last text line above the underline.
                    headings.append((pos, 1 if underline[1][0] == "=" else 2, body.strip()))
                    i += 1
        i += 1
    if start < len(text):
        regions.append(Region(start, len(text)))
    return regions, headings


def _sections(headings, byte_at):
    ends = [byte_at[-1]] * len(headings)
    stack = []
    for i, (start, level, _) in enumerate(headings):
        while stack and headings[stack[-1]][1] >= level:
            ends[stack.pop()] = byte_at[start]
        stack.append(i)
    return tuple(Heading(level, label, byte_at[start], end)
                 for (start, level, label), end in zip(headings, ends))


def _sentence_characters(text):
    """Apply UAX #29 SB5 with the Unicode 18.0.0 properties from pinned regex 2026.9.29."""
    positions = []
    start = 0
    for ignored in _IGNORED.finditer(text):
        begin, end = ignored.span()
        positions.extend(range(start, begin))
        if begin == 0 or text[begin - 1] in _PARAGRAPH_CHARACTERS:
            positions.append(begin)
        start = end
    positions.extend(range(start, len(text)))
    return "".join(text[i] for i in positions), [*positions, len(text)]


def _sentences(text):
    """Unicode sentence boundaries with the specified Chinese terminal tailoring."""
    significant, offsets = _sentence_characters(text)
    # SB3 keeps CRLF together. SB4 makes a single line wrap a boundary.
    cuts = {match.end() for match in _PARAGRAPH_BREAK.finditer(significant)}
    for match in _PUNCTUATION.finditer(significant):
        begin, end = match.span()
        mark = match[0]
        cut = _TRAIL.match(significant, end).end()
        if mark in "。！？；" or cut in cuts:
            cuts.add(cut)
            continue
        at = regex.fullmatch(r"\p{Sentence_Break=ATerm}", mark)
        if at and (_NUMBER.match(significant, end) or
                   begin and _LETTER.fullmatch(significant[begin - 1]) and _UPPER.match(significant, end)):
            continue
        if _CONTINUE.match(significant, cut) or at and _LOWER_AHEAD.match(significant, cut):
            continue
        cuts.add(cut)
    return [offsets[cut] for cut in sorted(cuts - {0, len(significant)})]


def _blocks(text):
    """Block extents follow list items, table rows as a group, and blank-line paragraphs."""
    lines = _lines(text)
    start = 0
    kind = None
    gap = False
    for i, line in enumerate(lines):
        body = line[0].rstrip("\r\n")
        list_item = _LIST.match(body)
        table = ("|" in body and i + 1 < len(lines)
                 and _TABLE.fullmatch(lines[i + 1][0].rstrip("\r\n")))
        if not body.strip():
            gap = kind is not None
            continue
        if kind == "table" and "|" in body and not gap:
            continue
        if (gap or kind == "table" or list_item or table) and line.start() > start:
            yield start, line.start(), kind == "table"
            start = line.start()
        if gap:
            kind = None
        gap = False
        if table:
            kind = "table"
        elif list_item:
            kind = "list"
        elif kind != "list":
            kind = "paragraph"
    if start < len(text):
        yield start, len(text), kind == "table"


def _windows(tokenizer, text, maximum, overlap):
    offsets = tokenizer.offsets(text)
    start = 0
    token = 0
    while token + maximum < len(offsets):
        stop = token + maximum
        end = offsets[stop][0]
        # Tokenizer offsets may share a code point or omit whitespace.
        # Recheck the independently encoded slice at the byte boundary.
        while end > start and tokenizer.count(text[start:end]) > maximum:
            end -= 1
        if end <= start:
            raise ValueError("embedding tokenizer cannot window a code point")
        yield start, end
        token = stop - overlap
        while token < stop and offsets[token][0] <= start:
            token += 1
        # Normalization can emit several tokens from one Unicode scalar.
        # Keep the underlying scalar intact when the overlap lands inside it.
        start = min(end, offsets[token][0])
    if start < len(text):
        if tokenizer.count(text[start:]) > maximum:
            # A stand-alone slice may tokenize differently at its first word.
            yield from ((start + a, start + b) for a, b in _windows(tokenizer, text[start:], maximum, overlap))
        else:
            yield start, len(text)


def _units(tokenizer, text, version, fence):
    maximum = version.maximum
    blocks = [(0, len(text), True)] if fence else _blocks(text)
    for start, end, line_units in blocks:
        block = text[start:end]
        if tokenizer.count(block) <= maximum:
            yield start, end, False
            continue
        cuts = [] if line_units else _sentences(block)
        if not cuts:
            cuts = [line.end() for line in _lines(block)[:-1]]
        starts = [0, *cuts]
        for lo, hi in zip(starts, [*cuts, len(block)]):
            unit = block[lo:hi]
            if tokenizer.count(unit) <= maximum:
                yield start + lo, start + hi, False
            else:
                for a, b in _windows(tokenizer, unit, maximum, version.overlap):
                    yield start + lo + a, start + lo + b, True


def _pack(tokenizer, text, version, region):
    piece = text[region.start:region.end]
    if tokenizer.count(piece) <= version.maximum:
        yield region.start, region.end
        return
    pending = None
    for start, end, window in _units(tokenizer, piece, version, region.fence):
        if pending is not None and (window or tokenizer.count(piece[pending[0]:end]) > version.target):
            yield region.start + pending[0], region.start + pending[1]
            pending = None
        if window:
            yield region.start + start, region.start + end
        else:
            pending = (start if pending is None else pending[0], end)
    if pending is not None:
        yield region.start + pending[0], region.start + pending[1]


def split(tokenizer, raw: bytes, spans, version: Version):
    """Yield chunks for one revision or field. Spans use original UTF-8 byte offsets."""
    if version.chunker != "span_windows" and regex.__version__ != _SENTENCE_REGEX_VERSION:
        raise UpmsError("processor_ineligible", reason="embedding_sentence_rules")
    text = raw.decode("utf-8")
    byte_at = [0]
    for char in text:
        byte_at.append(byte_at[-1] + len(char.encode("utf-8")))
    regions, headings = _structure(text)
    sections = _sections(headings, byte_at)
    spans = tuple(spans)
    region_ends = [byte_at[r.end] for r in regions]
    if version.chunker == "span_windows":
        ranges = ((begin + lo, begin + hi) for _, begin, end in spans if begin < end
                  for lo, hi in _byte_windows(tokenizer, raw[begin:end], version))
    else:
        ranges = ((byte_at[lo], byte_at[hi]) for region in regions
                  for lo, hi in _pack(tokenizer, text, version, region))
    ends = [span[2] for span in spans]
    for number, (start, end) in enumerate(ranges):
        citations = []
        for i in range(bisect_right(ends, start), len(spans)):
            n, lo, hi = spans[i]
            if lo >= end:
                break
            if lo < hi:
                citations.append((n, max(lo, start), min(hi, end)))
        yield Chunk(number, start, end, tuple(citations), bisect_right(region_ends, start),
                    tuple(h for h in sections if h.start <= start and end <= h.end))


def _byte_windows(tokenizer, raw, version):
    text = raw.decode("utf-8")
    byte_at = [0]
    for char in text:
        byte_at.append(byte_at[-1] + len(char.encode("utf-8")))
    for start, end in _windows(tokenizer, text, version.maximum, version.overlap):
        yield byte_at[start], byte_at[end]
