"""Original byte regions, section paths and windows for D4 §9.7."""
from __future__ import annotations

from array import array
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from itertools import chain
from operator import attrgetter
import re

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
    block: Block | None = None
    roots: tuple[Block, ...] = ()


def _structure(text):
    """Collect character regions and ordered heading starts."""
    blocks, hard = parse(text)
    bounds, headings = [], []
    start, owner, visible = 0, None, 0
    for block in hard:
        if block.start >= visible:
            visible = WHITE.match(text, visible).end()
        if block.start > start and visible < block.start:
            bounds.append((start, block.start, owner))
            start = block.start
        owner = block
        if block.kind == "heading":
            headings.append((block.start, block.level, block.label))
        else:
            stop = _through_blank_lines(text, block.end, len(text))
            bounds.append((start, stop, block))
            start, owner, visible = stop, None, stop
    if start < len(text):
        bounds.append((start, len(text), owner))

    regions, first = [], 0
    for lo, hi, owner in bounds:
        while first < len(blocks) and blocks[first].end <= lo:
            first += 1
        stop = first
        while stop < len(blocks) and blocks[stop].start < hi:
            stop += 1
        regions.append(Region(lo, hi, owner is not None and owner.kind == "fence",
                              owner, tuple(blocks[first:stop])))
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


def _windows(tokenizer, text, maximum, overlap):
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
        while tokenizer.count(text[start:end]) > maximum:
            end = starts[before - 1]
            before = bisect_left(starts, end, first, before)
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


def _block_runs(blocks, start, end):
    """Clip blocks to one region and attach the gaps to their predecessors."""
    pending = None
    for block in blocks:
        if block.end <= start or block.start >= end:
            continue
        if pending is not None:
            left, before = pending
            if left < block.start:
                yield left, block.start, before
            start = block.start
        pending = start, block
    if pending is not None:
        yield pending[0], end, pending[1]
    elif start < end:
        yield start, end, None


def _through_blank_lines(text, start, end):
    stop = WHITE.match(text, start, end).end()
    if stop == end:
        return end
    return max(start, text.rfind("\n", start, stop) + 1, text.rfind("\r", start, stop) + 1)


class _Counts:
    """Exact E5 counts over source slices, reusing whole interior lines.

    The pinned normalizer turns CR, LF and CRLF into a space and collapses
    adjacent spaces. Metaspace splits there before the Unigram model. Count
    each following line with that preceding newline, including when it starts
    with an added token. The shared space is one token if encoded on its own.
    """
    def __init__(self, tokenizer, text, region):
        self.count = tokenizer.count
        self.text = text
        self.region = region
        self.starts = None
        self.first_counts = {}

    def __call__(self, start, end):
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
        final = (self.prefix[last + 1] - self.prefix[last] + 1
                 if end == self.starts[last + 1]
                 else self.count("\n" + self.text[self.starts[last]:end]))
        return first + self.prefix[last] - self.prefix[boundary] + final - 1

    def _prefix(self):
        self.starts = [self.region.start]
        self.prefix = [0]
        source = self.text
        previous, contribution = None, 0
        for line in LINE.finditer(source, self.region.start, self.region.end):
            if line.start() == line.end():
                break
            part = line[0]
            if previous != part:
                contribution = self.count("\n" + part) - 1
            self.starts.append(line.end())
            self.prefix.append(self.prefix[-1] + contribution)
            previous = part


def _units(tokenizer, text, version, region, count):
    maximum = version.maximum
    start = region.start
    if region.block is not None:
        block = region.block
        stop = region.end if region.fence else _through_blank_lines(text, block.end, region.end)
        if (not region.fence and stop > block.end and count(start, stop) > maximum
                and count(start, block.end) <= maximum):
            # SC-CH-01: a Unicode blank line can consume tokens. Preserve a
            # fitting heading and the maximum when its following gap cannot join.
            stop = block.end
        runs = chain(((start, stop, block),), _block_runs(region.roots, stop, region.end))
    else:
        runs = _block_runs(region.roots, start, region.end)
    stack = [iter(runs)]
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
        kind = block.kind if block else "paragraph"
        if kind == "item":
            children = _inside(block.children, lo, hi)
            nested = [child for child in children if child.kind == "item"]
            if nested:
                stack.append(_item_runs(nested, lo, hi, children))
                continue
            if len(children) > 1 or (children and children[0].kind != "paragraph"):
                stack.append(iter(_block_runs(children, lo, hi)))
                continue
        elif kind == "item_text" and block.children:
            stack.append(iter(_block_runs(block.children, lo, hi)))
            continue
        piece = text[lo:hi]
        cuts = _sentences(piece) if kind not in {"table", "fence", "code"} else []
        if not cuts:
            cuts = [line.end() for line in LINE.finditer(piece) if line.end() < len(piece)]
        # Empty runs between units are owned by the previous unit.
        ends = [0]
        leading = WHITE.match(piece).end()
        for cut in cuts:
            if cut > max(leading, ends[-1]):
                ends.append(_through_blank_lines(piece, cut, len(piece)))
        if len(piece) > ends[-1]:
            ends.append(len(piece))
        for a, b in zip(ends, ends[1:]):
            if count(lo + a, lo + b) <= maximum:
                yield lo + a, lo + b, False
            else:
                for x, y in _windows(tokenizer, piece[a:b], maximum, version.overlap):
                    yield lo + a + x, lo + a + y, True


def _item_runs(nested, start, end, children):
    own = iter(children)
    child = next(own, None)
    for item in nested:
        edge = max(start, item.start)
        blocks = []
        while child is not None and child is not item:
            if child.end > start:
                blocks.append(child)
            child = next(own, None)
        if start < edge:
            yield start, edge, Block("item_text", start, edge, blocks)
        edge_end = min(item.end, end)
        if edge < edge_end:
            yield edge, edge_end, item
        start = max(edge, edge_end)
        child = next(own, None)
    if start < end:
        blocks = ([child] if child is not None else []) + list(own)
        yield start, end, Block("item_text", start, end, blocks)


def _pack(tokenizer, text, version, region):
    count = _Counts(tokenizer, text, region)
    if count(region.start, region.end) <= version.maximum:
        yield region.start, region.end
        return
    pending = None
    for start, end, window in _units(tokenizer, text, version, region, count):
        if pending is not None and (window or count(pending[0], end) > version.target):
            yield pending
            pending = None
        if window:
            yield start, end
        else:
            pending = (start if pending is None else pending[0], end)
    if pending is not None:
        yield pending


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
        ranges = (bounds for region in regions for bounds in _pack(tokenizer, text, version, region))
    ends = [span[2] for span in spans]
    path, next_heading = [], 0
    for number, (lo_char, hi_char) in enumerate(ranges):
        start, end = byte_at[lo_char], byte_at[hi_char]
        visible = byte_at[WHITE.match(text, lo_char, hi_char).end()]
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
    for start, end in _windows(tokenizer, text, version.maximum, version.overlap):
        yield byte_at[start], byte_at[end]


def _byte_offsets(text):
    offsets = array("I", [0])
    if text.isascii():
        return array("I", range(len(text) + 1))
    position = 0
    for char in text:
        position += len(char.encode("utf-8"))
        offsets.append(position)
    return offsets
