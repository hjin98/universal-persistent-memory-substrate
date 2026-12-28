"""Original byte regions, section paths and windows for D4 §9.7."""
from __future__ import annotations

from array import array
from bisect import bisect_left, bisect_right
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import chain, pairwise
from operator import attrgetter
import re
from types import SimpleNamespace

import regex

from .chunk_markdown import Block, LINE, WHITE, parse
from .embedding import Version
from .errors import UpmsError

_PUNCTUATION = regex.compile(r"\p{Sentence_Break=ATerm}|\p{Sentence_Break=STerm}")
_IGNORED = regex.compile(r"[\p{Sentence_Break=Extend}\p{Sentence_Break=Format}]+")
_CHINESE = regex.compile(r"[。！？；]++")
_CHINESE_TRAIL = regex.compile(r"[\p{Pe}\p{Pf}\"']*+[^\S\r\n\x85\u2028\u2029]*+"
                               r"(?:\r\n|[\r\n\x85\u2028\u2029])?")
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
_LINE_END = re.compile(r"\r\n|\r|\n")
_TRAILING_WHITE = regex.compile(r"\p{White_Space}*+", regex.REVERSE)
_SENTENCE_REGEX_VERSION = "2026.9.29"  # Unicode 18.0.0
_SHORT_COUNT = 1024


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
    roots: tuple[Block, ...] = ()


def _structure(text):
    """Collect character regions and ordered heading starts."""
    blocks, hard = parse(text)
    bounds, headings = [], []
    start = 0
    for i, block in enumerate(hard):
        if not WHITE.fullmatch(text, start, block.start):
            bounds.append((start, block.start, None))
            start = block.start
        if block.kind == "heading":
            headings.append((block.start, block.level, block.label))
        else:
            limit = hard[i + 1].start if i + 1 < len(hard) else len(text)
            stop = _through_blank_lines(text, block.end, limit)
            bounds.append((start, stop, block))
            start = stop
    if start < len(text):
        bounds.append((start, len(text), None))

    regions, first = [], 0
    for lo, hi, fence in bounds:
        while first < len(blocks) and blocks[first].end <= lo:
            first += 1
        stop = first
        while stop < len(blocks) and blocks[stop].start < hi:
            stop += 1
        regions.append(Region(lo, hi, fence is not None, (fence,) if fence else tuple(blocks[first:stop])))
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
    ignored_runs = _IGNORED.finditer(text)
    first = next(ignored_runs, None)
    if first is None:
        return text, range(len(text) + 1)
    positions = []
    start = 0
    for ignored in chain((first,), ignored_runs):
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
    cuts = []
    start = 0
    for terminal in _CHINESE.finditer(significant):
        if terminal.start() < start:
            continue
        end = _CHINESE_TRAIL.match(significant, terminal.end()).end()
        cuts.extend(_uax_cuts(significant, start, terminal.start()))
        cuts.append(end)
        start = end
    cuts.extend(_uax_cuts(significant, start, len(significant)))
    return [offsets[cut] for cut in cuts if 0 < cut < len(significant)]


def _uax_cuts(text, start, end):
    """SB3–SB11 within a run between tailored breaks."""
    pending = iter(_PARAGRAPH_BREAK.finditer(text, start, end))
    para = next(pending, None)
    previous = start
    for match in _PUNCTUATION.finditer(text, start, end):
        begin, after = match.span()
        cut = _TRAIL.match(text, after, end).end()
        while para and para.end() <= cut:
            yield para.end()
            previous = para.end()
            para = next(pending, None)
        if cut <= previous or cut == end:
            continue
        if match[0] == "." or regex.fullmatch(r"\p{Sentence_Break=ATerm}", match[0]):
            if (_NUMBER.match(text, after, end)
                    or begin > start and _LETTER.fullmatch(text[begin - 1]) and _UPPER.match(text, after, end)
                    or _LOWER_AHEAD.match(text, cut, end)):
                continue
        if not _CONTINUE.match(text, cut, end):
            yield cut
            previous = cut
    while para:
        yield para.end()
        para = next(pending, None)


def _windows(tokenizer, text, maximum, overlap, body=None):
    if not text:
        return
    starts = array("I")
    ordered = True
    previous = 0
    for start, _ in tokenizer.offsets(text):
        ordered &= previous <= start
        starts.append(start)
        previous = start
    if not ordered:
        starts = array("I", sorted(starts))
    start = 0
    while start < len(text):
        first = bisect_left(starts, start)
        stop = first + maximum
        end = starts[stop] if stop < len(starts) else len(text)
        before = bisect_left(starts, end, first)
        piece = text[start:end]
        while tokenizer.count(body(piece) if body else piece) > maximum:
            end = starts[before - 1]
            before = bisect_left(starts, end, first, before)
            piece = text[start:end]
        yield start, end
        if end == len(text):
            return
        following = bisect_right(starts, start, first)
        first_after = starts[following] if following < len(starts) else len(text)
        restart = end if not overlap else starts[max(first, before - overlap)]
        start = max(first_after, restart)


def _inside(blocks, start, end):
    """Select only siblings that intersect a region cut through an item."""
    first = bisect_right(blocks, start, key=attrgetter("end"))
    last = bisect_left(blocks, end, first, key=attrgetter("start"))
    return blocks[first:last]


def _through_blank_lines(text, start, end):
    stop = WHITE.match(text, start, end).end()
    if stop == end:
        return end
    return max(start, text.rfind("\n", start, stop) + 1, text.rfind("\r", start, stop) + 1)


def _runs(text, start, end, candidates):
    """Clip units, leaving white space unclaimed and keeping uncovered marker runs."""
    previous = start
    for lo, hi, block in candidates:
        lo, hi = max(start, lo), min(end, hi)
        if lo >= hi:
            continue
        if block is None or block.kind not in {"heading", "fence"}:
            if text[lo].isspace() and (lo := _through_blank_lines(text, lo, hi)) == hi:
                continue
            if (hi - lo > 1 and text[hi - 1].isspace() and text[hi - 2].isspace()
                    and (line := _LINE_END.search(text, _TRAILING_WHITE.match(text, lo, hi).start(), hi))):
                hi = line.end()
        if previous < lo and not WHITE.fullmatch(text, previous, lo):
            yield _through_blank_lines(text, previous, lo), lo, None
        yield lo, hi, block
        previous = hi
    if previous < end and not WHITE.fullmatch(text, previous, end):
        yield _through_blank_lines(text, previous, end), end, None


class _Counts:
    """Exact E5 counts over source slices, reusing whole interior lines.

    The pinned normalizer turns CR, LF and CRLF into a space and collapses
    adjacent spaces. Metaspace splits there before the Unigram model. Count
    each following line with that preceding newline, including when it starts
    with an added token. The shared space is one token if encoded on its own.
    """
    def __init__(self, tokenizer, text, region, version):
        self.count = tokenizer.count
        self.text = text
        self.region = region
        self.version = version
        self.starts = None
        self.first_counts = {}

    def __call__(self, start, end):
        start, end = self.version.body_bounds(self.text, start, end)
        if end - start < 4096:
            return self.count(self.text[start:end])
        if self.starts is None:
            self._prefix()
        boundary = bisect_right(self.starts, start)
        last = bisect_left(self.starts, end) - 1
        if boundary > last:
            return self.count(self.text[start:end])
        first_end = self.starts[boundary]
        first = self.first_counts.get(start)
        if first is None:
            first = self.count(self.text[start:first_end])
            if start == self.starts[boundary - 1]:
                self.first_counts[start] = first
        if end == self.starts[last + 1]:
            final = self.prefix[last + 1] - self.prefix[last] + 1
        else:
            final = self.count("\n" + self.text[self.starts[last]:end])
        return first + self.prefix[last] - self.prefix[boundary] + final - 1

    def _prefix(self):
        self.starts = [self.region.start]
        self.prefix = [0]
        source = self.text
        _, end = self.version.body_bounds(source, self.region.start, self.region.end)
        previous, contribution = None, 0
        for line in LINE.finditer(source, self.region.start, end):
            if line.start() == line.end():
                break
            part = line[0]
            if previous != part:
                contribution = self.count("\n" + part) - 1
            self.starts.append(line.end())
            self.prefix.append(self.prefix[-1] + contribution)
            previous = part


def _units(text, region, count, maximum):
    stack = [_runs(text, region.start, region.end, _blocks(region.roots))]
    oversized = region.start, region.end
    while stack:
        run = next(stack[-1], None)
        if run is None:
            stack.pop()
            continue
        lo, hi, block = run
        if oversized != (lo, hi) and count(lo, hi) <= maximum:
            yield lo, hi, False
            continue
        oversized = lo, hi
        # Same-line markers can nest thousands of items over the same bytes.
        while (block and len(block.children) == 1 and (child := block.children[0]).kind == "item"
               and child.start <= lo and hi <= child.end):
            block = child
        kind = block.kind if block else "markers"
        if block and block.children:
            children = _inside(block.children, lo, hi)
            if children and (kind == "item_text" or len(children) > 1
                             or children[0].kind != "paragraph"
                             or children[0].start > lo or children[0].end < hi):
                stack.append(_runs(text, lo, hi, _blocks(children, lo, hi)))
                continue
        piece = text[lo:hi]
        cuts = _sentences(piece) if kind in {"paragraph", "heading", "html", "item"} else []
        cuts = cuts or (line.end() for line in LINE.finditer(piece) if line.end() < len(piece))
        ends = [lo, *(lo + cut for cut in cuts), hi]
        for a, b, _ in _runs(text, lo, hi, ((a, b, None) for a, b in zip(ends, ends[1:]))):
            yield a, b, count(a, b) > maximum


def _blocks(children, start=None, end=None):
    if start is None or not any(child.kind == "item" for child in children):
        yield from ((child.start, child.end, child) for child in children)
        return
    own = []
    for child in children:
        if child.kind == "item":
            if start < child.start:
                yield start, child.start, Block("item_text", start, child.start, own)
            yield child.start, child.end, child
            start, own = child.end, []
        else:
            own.append(child)
    if start < end:
        yield start, end, Block("item_text", start, end, own)


def _pack(tokenizer, text, version, region):
    count = _Counts(tokenizer, text, region, version)
    if count(region.start, region.end) <= version.maximum:
        yield region.start, region.end
        return
    pending = None
    start = region.start
    units = chain(_units(text, region, count, version.maximum), ((region.end, region.end, False),))
    for (lo, hi, window), (stop, _, _) in pairwise(units):
        if pending is not None and (window or count(pending[0], hi) > version.target):
            yield pending
            pending = None
        if window:
            yield from _body_windows(tokenizer, text, version, lo, hi, start, stop)
        else:
            pending = (start if pending is None else pending[0], stop)
        start = stop
    if pending is not None:
        yield pending


def checkpoint_chunks(tokenizer, raw, spans, version):
    """Give the structural parser only contiguous retained bytes, restarting it at every omission."""
    number, first = 0, 0
    spans = tuple(spans)
    for end, (_, _, hi) in enumerate(spans, 1):
        if end < len(spans) and spans[end][1] == hi:
            continue
        lo = spans[first][1]
        local = [(n, a - lo, b - lo) for n, a, b in spans[first:end]]
        for piece in split(tokenizer, raw[lo:hi], local, version):
            yield replace(piece, number=number, start=piece.start + lo, end=piece.end + lo,
                          spans=tuple((n, a + lo, b + lo) for n, a, b in piece.spans))
            number += 1
        first = end


def split(tokenizer, raw: bytes, spans, version: Version):
    """Yield chunks for one revision or field. Spans use original UTF-8 byte offsets."""
    if version.chunker != "span_windows" and regex.__version__ != _SENTENCE_REGEX_VERSION:
        raise UpmsError("processor_ineligible", reason="embedding_sentence_rules")
    text = raw.decode("utf-8")
    byte_at = _byte_offsets(text)
    regions, headings = _structure(text)
    sections = _sections(headings, byte_at)
    spans = tuple(spans)
    region_ends = [byte_at[r.end] for r in regions]
    if version.chunker == "span_windows":
        span_chars = ((bisect_left(byte_at, lo), bisect_left(byte_at, hi)) for _, lo, hi in spans)
        ranges = ((begin + lo, begin + hi) for begin, end in span_chars if begin < end
                  for lo, hi in _windows(tokenizer, text[begin:end], version.maximum, version.overlap))
    else:
        count = tokenizer.count
        short = lru_cache(maxsize=256)(count)
        tokens = SimpleNamespace(count=lambda piece: short(piece) if len(piece) < _SHORT_COUNT else count(piece),
                                 offsets=tokenizer.offsets)
        ranges = (bounds for region in regions for bounds in _pack(tokens, text, version, region))
    ends = [span[2] for span in spans]
    path, next_heading = [], 0
    for number, (lo_char, hi_char) in enumerate(ranges):
        start, end = byte_at[lo_char], byte_at[hi_char]
        visible = WHITE.match(text, lo_char, hi_char).end()
        visible = byte_at[lo_char if visible == hi_char else visible]
        while next_heading < len(sections) and sections[next_heading].start <= visible:
            section = sections[next_heading]
            while path and path[-1].end <= section.start:
                path.pop()
            path.append(section)
            next_heading += 1
        citations = []
        for i in range(bisect_right(ends, start), len(spans)):
            n, lo, hi = spans[i]
            if lo >= end:
                break
            if lo < hi:
                citations.append((n, max(lo, start), min(hi, end)))
        yield Chunk(number, start, end, tuple(citations), bisect_right(region_ends, start),
                    tuple(h for h in path if end <= h.end))


def byte_windows(tokenizer, raw, version):
    text = raw.decode("utf-8")
    byte_at = _byte_offsets(text)
    for start, end in _body_windows(tokenizer, text, version, 0, len(text), 0, len(text)):
        yield byte_at[start], byte_at[end]


def _body_windows(tokenizer, text, version, lo, hi, start, end):
    lo, hi = version.body_bounds(text, lo, hi)
    for a, b in _windows(tokenizer, text[lo:hi], version.maximum, version.overlap, version.body):
        yield lo + a if a else start, lo + b if lo + b < hi else end


def _byte_offsets(text):
    offsets = array("I", [0])
    if text.isascii():
        return array("I", range(len(text) + 1))
    position = 0
    for char in text:
        position += len(char.encode("utf-8"))
        offsets.append(position)
    return offsets
