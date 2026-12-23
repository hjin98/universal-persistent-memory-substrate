"""Reference chunker: an independent oracle for D4 0.79 §9.7 (evidence 1.81 §2.2).

With D4 0.85's Amendment 1. Written from the specification text alone, without reading the production
chunker. It imports nothing from `upms`. It favours obvious correctness over
speed. Positions are scalar (character) offsets inside this module and UTF-8
byte offsets in its output.

It was first written from D4 0.69, where 21 points were open. D4 0.70 to 0.74 and
0.79 state them; `READINGS` lists what this module still had to choose.
"""

from __future__ import annotations

import bisect
import dataclasses
import re
import sys

import regex  # for Unicode properties only

from . import reference_markdown as markdown

MAXIMUM = 256
TARGET = 200
OVERLAP = 32

READINGS = """
1 The empty text has no chunk. Version 1 has no regions: None.
2 Unicode 18.0.0 (Amendment 1) comes from the pinned `regex` module.
"""


@dataclasses.dataclass(frozen=True)
class Chunk:
    byte_start: int
    byte_end: int
    region: int | None
    heading_path: tuple[str, ...]
    spans: tuple[int, ...]  # numbers of the spans the chunk covers
    window: bool = False  # a last-resort window (version 2) or any window (1)


class Tokens:
    """The embedding version's tokenizer, without special tokens."""

    def __init__(self, tokenizer):
        self._tokenizer = tokenizer
        self._counts: dict[str, int] = {}

    def offsets(self, text: str) -> list[tuple[int, int]]:
        return self._tokenizer.encode(text, add_special_tokens=False).offsets

    def count(self, text: str) -> int:
        if text not in self._counts:
            self._counts[text] = len(self.offsets(text))
        return self._counts[text]


class BodyTokens(Tokens):
    """Version 2 counts the tokens of a text's body (Amendment 1)."""

    def count(self, text: str) -> int:
        low, high = body(text)
        return super().count(text[low:high])


def is_space(text: str) -> bool:
    return regex.fullmatch(r"\p{White_Space}*", text) is not None


def body(text: str) -> tuple[int, int]:
    """The text without white space at its two ends."""
    low = regex.match(r"\p{White_Space}*", text).end()
    high = len(text)
    while high > low and is_space(text[high - 1]):
        high -= 1
    return low, high


# ------------------------------------------------------- regions and headings

@dataclasses.dataclass
class Structure:
    document: markdown.Node
    starts: list[int]  # of every line, and the text's length
    regions: list[tuple[int, int, bool]]  # start, end, whether it is a fence
    headings: list[tuple[int, int, str]]  # start, level, title


def structure(text: str) -> Structure:
    document = markdown.parse(text)
    starts = [start for start, _ in markdown.split_lines(text)] + [len(text)]
    headings, after_fence = [], []
    cuts: dict[int, bool] = {}  # where a region begins: is it a fence?

    def visit(node):
        for child in node.children:
            if child.kind == "heading":
                cuts[starts[child.first]] = False
                headings.append((starts[child.first], child.level, child.title))
            elif child.kind == "fence":
                cuts[starts[child.first]] = True
                after_fence.append(child.last)
            visit(child)

    visit(document)
    for line in [0, *after_fence]:  # text that no heading or fence begins
        while line < len(starts) - 1 and starts[line] not in cuts \
                and is_space(text[starts[line]:starts[line + 1]]):
            line += 1  # white space belongs to the region before it, a heading's lines do not
        if starts[line] < len(text):
            cuts.setdefault(starts[line], False)
    ordered = sorted(cuts)
    begins = [0, *ordered[1:]] if text else []  # or to the first region
    regions = [(start, end, cuts.get(at, False)) for start, end, at in
               zip(begins, begins[1:] + [len(text)], ordered or [0])]
    return Structure(document, starts, regions, sorted(headings))


def heading_path(start: int, end: int, headings, length: int) -> tuple[str, ...]:
    """The headings whose sections contain [start, end)."""
    path = []
    for number, (begin, level, title) in enumerate(headings):
        finish = length
        for later_begin, later_level, _ in headings[number + 1:]:
            if later_level <= level:
                finish = later_begin
                break
        if begin <= start and end <= finish:
            path.append(title)
    return tuple(path)


# ------------------------------------------------------------------ units

@dataclasses.dataclass
class Block:
    """A block, or the part of it inside one region: its whole source lines."""
    kind: str
    start: int
    end: int
    children: list["Block"]


def without_quotes(nodes: list[markdown.Node]) -> list[markdown.Node]:
    """The blocks, with those in a quotation in its place."""
    return [inner for node in nodes for inner in
            (without_quotes(node.children) if node.kind == "quote" else [node])]


def blocks(text: str, nodes: list[markdown.Node], start: int, end: int,
           starts: list[int]) -> list[Block]:
    """The parts of the nodes in [start, end), and between them, as one block each,
    the lines that belong to none (a list marker or quotation markers alone)."""
    parts = [Block(node.kind, max(start, starts[node.first]), min(end, starts[node.last]), [])
             for node in without_quotes(nodes)]
    for part, node in zip(parts, without_quotes(nodes)):
        if part.start < part.end:
            part.children = blocks(text, node.children, part.start, part.end, starts) \
                if node.children else []
    return with_rest(text, [part for part in parts if part.start < part.end], start, end)


def with_rest(text: str, parts: list[Block], start: int, end: int) -> list[Block]:
    """The parts that are not white space, and what lies between them and is not.
    Each begins with its first line that is not white space."""
    result, at = [], start
    parts = [part for part in parts if not is_space(text[part.start:part.end])]
    for part in [*parts, Block("end", end, end, [])]:
        if at < part.start and not is_space(text[at:part.start]):
            result.append(Block("rest", at, part.start, []))
        result.append(part)
        at = part.end
    for part in result:
        while line := regex.compile(r"\p{White_Space}*?(?:\r\n|\r|\n)").match(text, part.start, part.end):
            part.start = line.end()
    return result[:-1]


# -------------------------------------------------------------- sentences

_CLASSES = ("CR", "LF", "Sep", "Extend", "Format", "Sp", "Lower", "Upper",
            "OLetter", "Numeric", "ATerm", "SContinue", "STerm", "Close")
_CLASS_OF = [(name, regex.compile(r"\p{Sentence_Break=%s}" % name))
             for name in _CLASSES]


def sentence_class(char: str) -> str:
    for name, pattern in _CLASS_OF:
        if pattern.match(char):
            return name
    return "Other"


def sentence_boundaries(text: str) -> list[int]:
    """UAX #29 sentence boundaries strictly inside the text, rule by rule."""
    classes = [sentence_class(char) for char in text]
    separators = ("CR", "LF", "Sep")
    terminators = ("ATerm", "STerm")
    # SB5: Extend and Format are ignored after anything but a separator.
    kept = [i for i, name in enumerate(classes)
            if not (name in ("Extend", "Format") and i
                    and classes[i - 1] not in separators)]
    names = [classes[i] for i in kept]
    result = []
    for at in range(1, len(kept)):
        before, after = names[at - 1], names[at]
        if before == "CR" and after == "LF":  # SB3
            continue
        if before in separators:  # SB4
            result.append(kept[at])
            continue
        # Find SATerm Close* Sp* ending just before this position.
        back = at - 1
        spaces = 0
        while back >= 0 and names[back] == "Sp":
            back, spaces = back - 1, spaces + 1
        closes_seen = 0
        while back >= 0 and names[back] == "Close":
            back, closes_seen = back - 1, closes_seen + 1
        if back < 0 or names[back] not in terminators:
            continue  # SB998
        if names[back] == "ATerm":
            if not spaces and not closes_seen:
                if after == "Numeric":  # SB6
                    continue
                if after == "Upper" and back and names[back - 1] in ("Upper", "Lower"):
                    continue  # SB7
            ahead = at  # SB8
            while ahead < len(names) and names[ahead] not in (
                    "OLetter", "Upper", "Lower", *separators, *terminators):
                ahead += 1
            if ahead < len(names) and names[ahead] == "Lower":
                continue
        if after in ("SContinue", *terminators):  # SB8a
            continue
        if not spaces and after == "Close":  # SB9
            continue
        if after == "Sp" or after in separators:  # SB9, SB10
            continue
        result.append(kept[at])  # SB11
    return result


def sentences(text: str) -> list[int]:
    """Sentence starts in a paragraph, the first (0) included."""
    # A Chinese sentence ends after its marks with the closing marks, spaces and line
    # end behind them, each with the characters SB5 ignores. UAX #29 then divides
    # what lies between.
    ignored = r"[\p{Sentence_Break=Extend}\p{Sentence_Break=Format}]*"
    end = (rf"(?:[。！？；]{ignored})+(?:[\p{{Pe}}\p{{Pf}}\"']{ignored})*"
           rf"(?:\p{{Sentence_Break=Sp}}{ignored})*(?:\r\n|[\r\n\u0085\u2028\u2029])?")
    starts, begin = [], 0
    for low, high in [mark.span() for mark in regex.finditer(end, text)] + [(len(text), len(text))]:
        starts += [begin, *(begin + cut for cut in sentence_boundaries(text[begin:high])
                            if begin + cut <= low)]
        begin = high
    return sorted({start for start in starts if start < len(text)})


# ----------------------------------------------------------------- windows

def windows(text: str, tokens: Tokens) -> list[tuple[int, int]]:
    """§9.7 item 3's window rule, step by step, over a text to be cut."""
    if not text:
        return []
    sources = sorted(start for start, _ in tokens.offsets(text))
    boundaries = sorted({0, *sources, len(text)})

    def begun(low: int, high: int) -> int:
        """How many tokens' sources begin in [low, high)."""
        return bisect.bisect_left(sources, high) - bisect.bisect_left(sources, low)

    result = []
    first = 0  # the window's beginning, as a number of a boundary
    while True:
        begin = boundaries[first]
        last = max(n for n in range(first + 1, len(boundaries))
                   if begun(begin, boundaries[n]) <= MAXIMUM)
        while tokens.count(text[begin:boundaries[last]]) > MAXIMUM:
            last -= 1
        result.append((begin, boundaries[last]))
        if last == len(boundaries) - 1:
            return result
        first = max(first + 1, max((n for n in range(last)
                                    if begun(boundaries[n], boundaries[last]) >= OVERLAP), default=0))


# ----------------------------------------------------------------- packing

@dataclasses.dataclass
class Unit:
    start: int
    end: int
    window: bool = False


def smaller(text: str, block: Block, starts: list[int]) -> list[Block]:
    """The next smaller units of a block."""
    if block.kind == "item" and any(child.kind == "item" for child in block.children):
        # The nested items, and each run of the item's own text between them.
        result = with_rest(text, [child for child in block.children if child.kind == "item"],
                           block.start, block.end)
        for part in result:
            if part.kind == "rest":
                part.children = [child for child in block.children
                                 if part.start <= child.start < part.end]
        return result
    if block.children:
        return block.children
    if block.kind == "piece":
        return []
    low, high = block.start, block.end
    cuts = [] if block.kind in ("table", "code", "fence", "rest") else \
        [low + cut for cut in sentences(text[low:high]) if cut]
    cuts = [low, *(cuts or [at for at in starts if low < at < high]), high]
    return [Block("piece", a, b, []) for a, b in zip(cuts, cuts[1:]) if not is_space(text[a:b])]


def split(text: str, block: Block, starts: list[int], tokens: Tokens) -> list[Unit]:
    """The block, or its next smaller units if it is above the maximum."""
    if tokens.count(text[block.start:block.end]) <= MAXIMUM:
        return [Unit(block.start, block.end)]
    if parts := smaller(text, block, starts):
        return [unit for part in parts for unit in split(text, part, starts, tokens)]
    low, high = body(text[block.start:block.end])
    low, high = block.start + low, block.start + high
    result = [Unit(low + a, low + b, True) for a, b in windows(text[low:high], tokens)]
    result[0].start, result[-1].end = block.start, block.end
    return result


def pack(text: str, units: list[Unit], tokens: Tokens) -> list[Unit]:
    chunks: list[Unit] = []
    for unit in units:
        last = chunks[-1] if chunks else None
        if last and not last.window and not unit.window \
                and tokens.count(text[last.start:unit.end]) <= TARGET:
            last.end = unit.end
        else:
            chunks.append(dataclasses.replace(unit))
    return chunks


def region_chunks(text: str, start: int, end: int, parsed: Structure,
                  tokens: Tokens) -> list[Unit]:
    if tokens.count(text[start:end]) <= MAXIMUM:
        return [Unit(start, end)]  # "A region that fits the maximum is one chunk"
    parts = blocks(text, parsed.document.children, start, end, parsed.starts)
    chunks = pack(text, [unit for part in parts
                         for unit in split(text, part, parsed.starts, tokens)], tokens)
    # White space between units belongs to the chunk before it, or to the first.
    chunks[0].start = start
    for chunk, after in zip(chunks, [*chunks[1:], Unit(end, end)]):
        chunk.end = max(chunk.end, after.start)
    return chunks


# ------------------------------------------------------------- entry point

def reference_chunks(text: str, version: int, tokens: Tokens,
                     spans: list[tuple[int, int]] | None = None) -> list[Chunk]:
    """The chunks of one revision's text (or one record field).

    `spans` are the revision's spans as byte ranges; by default one span covers
    the text."""
    byte_at = [0]
    for char in text:
        byte_at.append(byte_at[-1] + len(char.encode("utf-8")))
    char_at = {byte: i for i, byte in enumerate(byte_at)}
    if spans is None:
        spans = [(0, byte_at[-1])] if text else []
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 8 * len(text) + 1000))  # for deep nesting
    parsed = structure(text)

    ranges: list[tuple[int, int, int | None, bool]] = []
    if version == 1:
        for left, right in spans:
            low, high = char_at[left], char_at[right]
            ranges += [(low + a, low + b, None, True) for a, b in windows(text[low:high], tokens)]
    elif version == 2:
        tokens = BodyTokens(tokens._tokenizer)
        for number, (start, end, _) in enumerate(parsed.regions):
            ranges += [(unit.start, unit.end, number, unit.window) for unit in
                       region_chunks(text, start, end, parsed, tokens)]
    else:
        raise ValueError(f"embedding version {version} is not specified")

    result = []
    for start, end, region, window in ranges:
        low, high = byte_at[start], byte_at[end]
        covered = tuple(number for number, (left, right) in enumerate(spans)
                        if left < high and low < right)
        first = start if is_space(text[start:end]) else \
            start + regex.match(r"\p{White_Space}*", text[start:end]).end()
        path = heading_path(first, end, parsed.headings, len(text))
        result.append(Chunk(low, high, region, path, covered, window))
    return result
