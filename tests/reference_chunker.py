"""Reference chunker: an independent oracle for D4 0.77 §9.7 (evidence 1.79 §2.2).

Written from the specification text alone, without reading the production
chunker. It imports nothing from `upms`. It favours obvious correctness over
speed. Positions are scalar (character) offsets inside this module and UTF-8
byte offsets in its output.

It was first written from D4 0.69, where 21 points were open. D4 0.70 to 0.74
settled most of them; `READINGS` lists what this module still had to choose.
"""

from __future__ import annotations

import bisect
import dataclasses
import re

import regex  # for Unicode properties only

from . import reference_markdown as markdown

MAXIMUM = 256
TARGET = 200
OVERLAP = 32

READINGS = """
Where D4 0.77 §9.7 does not state the answer in so many words:
 1 White space is Unicode White_Space. White space after a region is whole lines
   of it; the indentation of a line with text stays with that line.
 2 A heading, a thematic break, an HTML block and a paragraph are blocks beside
   tables and list items. A quotation is none: its blocks are.
 3 A block that a heading or a fence divides is a smaller block in each region.
 4 A list item's own text is each run of its blocks between nested items.
 5 "Lines inside a code block" holds for indented code too.
 6 A line end inside a paragraph is a sentence boundary (UAX #29, rule SB4).
 7 Marks in a row (？！) end one sentence. Closing marks are General_Category Pe
   and Pf and the straight quotation marks.
 8 Packing never passes the target, and the pieces of a split unit pack with
   their neighbours. Windows are chunks and take no further units.
 9 "The chunk" is its text: special tokens, prefix and header are not counted.
10 A heading path holds each title's source text, inline marks and entities as
   written, without the heading's own marks; the lines of an underlined heading
   are joined by one space. D4 does not say which (SC-I16C3-01).
11 White space that a region or window begins with does not take the chunk out of
   the section it opens.
12 The empty text has no chunk. Version 1 has no regions: None.
13 A heading or HTML block above the maximum is split as a paragraph is. Link
   reference definitions are part of their paragraph's text.
14 Unicode properties are those of the installed `regex` module.
15 A line that does not continue its quotation or list item may start any list
   ("> a", "2. b"): new blocks are looked for before lazy continuation text, as in
   CommonMark's parsing strategy (its appendix).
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


def is_space(text: str) -> bool:
    return regex.fullmatch(r"\p{White_Space}*", text) is not None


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
        while line < len(starts) - 1 and is_space(text[starts[line]:starts[line + 1]]):
            line += 1  # white space belongs to the region before it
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
    """A block, or the part of it inside one region."""
    kind: str
    start: int
    end: int
    children: list["Block"]


def join_space(text: str, ranges: list[tuple]) -> list[list]:
    """Ranges of white space only are joined to the one before, or to the first."""
    joined: list[list] = []
    for low, high, *rest in ranges:
        if joined and is_space(text[low:high]):
            joined[-1][1] = high
        elif joined and is_space(text[joined[-1][0]:joined[-1][1]]):
            joined[-1][1:] = [high, *rest]
        else:
            joined.append([low, high, *rest])
    return joined


def without_quotes(nodes: list[markdown.Node]) -> list[markdown.Node]:
    return [inner for node in nodes for inner in
            (without_quotes(node.children) if node.kind == "quote" and node.children else [node])]


def blocks(text: str, nodes: list[markdown.Node], start: int, end: int,
           starts: list[int]) -> list[Block]:
    """The parts of the nodes in [start, end). Each runs to the start of the next
    one, so that the white space after a block is in it."""
    nodes = without_quotes(nodes)
    places = [starts[node.first] for node in nodes]
    ranges = [(max(start, low), min(end, high), node)
              for low, high, node in zip(places, places[1:] + [end], nodes)]
    ranges = [part for part in ranges if part[0] < part[1]]
    if ranges:
        ranges[0] = (start, *ranges[0][1:])
    return [Block(node.kind, low, high, blocks(text, node.children, low, high, starts))
            for low, high, node in join_space(text, ranges)]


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
    cuts = {0, *sentence_boundaries(text)}
    # After a Chinese mark too, where UAX #29 would end the sentence: after closing
    # marks, spaces and a line end, each with the characters SB5 ignores.
    ignored = r"[\p{Sentence_Break=Extend}\p{Sentence_Break=Format}]*"
    after = (rf"(?:[。！？；]{ignored})+(?:[\p{{Pe}}\p{{Pf}}\"']{ignored})*"
             rf"(?:\p{{Sentence_Break=Sp}}{ignored})*(?:\r\n|[\r\n\u0085\u2028\u2029])?")
    for mark in regex.finditer(after, text):
        cuts -= set(range(mark.start() + 1, mark.end()))
        cuts.add(mark.end())
    return sorted(cut for cut in cuts if cut < len(text))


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


def split_text(text: str, block: Block, starts: list[int], tokens: Tokens) -> list[Unit]:
    """A block with no smaller blocks, as sentences or lines, then windows."""
    lines = [at for at in starts if block.start < at < block.end]
    pieces = [] if block.kind in ("table", "code", "fence") else \
        [block.start + cut for cut in sentences(text[block.start:block.end]) if cut]
    cuts = [block.start, *(pieces or lines)]
    units = [Unit(low, high) for low, high in
             join_space(text, zip(cuts, cuts[1:] + [block.end]))]
    result = []
    for unit in units:
        if tokens.count(text[unit.start:unit.end]) <= MAXIMUM:
            result.append(unit)
        else:
            result += [Unit(unit.start + low, unit.start + high, True)
                       for low, high in windows(text[unit.start:unit.end], tokens)]
    return result


def split(text: str, block: Block, starts: list[int], tokens: Tokens) -> list[Unit]:
    """The block, or its next smaller units if it is above the maximum."""
    if tokens.count(text[block.start:block.end]) <= MAXIMUM:
        return [Unit(block.start, block.end)]
    inner = block.children
    if block.kind == "item" and any(child.kind == "item" for child in inner):
        grouped: list[Block] = []  # the item's own text, and its nested items
        for child in inner:
            if child.kind != "item" and grouped and grouped[-1].kind == "own":
                grouped[-1].end = child.end
                grouped[-1].children.append(child)
            elif child.kind != "item":
                grouped.append(Block("own", child.start, child.end, [child]))
            else:
                grouped.append(child)
        inner = grouped
    if inner:
        return [unit for child in inner for unit in split(text, child, starts, tokens)]
    return split_text(text, block, starts, tokens)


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
    parts = (blocks(text, parsed.document.children, start, end, parsed.starts)
             or [Block("paragraph", start, end, [])])  # white space or definitions only
    units = [unit for part in parts for unit in split(text, part, parsed.starts, tokens)]
    return pack(text, units, tokens)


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
    parsed = structure(text)

    ranges: list[tuple[int, int, int | None, bool]] = []
    if version == 1:
        for left, right in spans:
            low, high = char_at[left], char_at[right]
            ranges += [(low + a, low + b, None, True) for a, b in windows(text[low:high], tokens)]
    elif version == 2:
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
        visible = start + regex.match(r"\p{White_Space}*", text[start:end]).end()
        path = heading_path(visible, end, parsed.headings, len(text))
        result.append(Chunk(low, high, region, path, covered, window))
    return result
