"""Reference chunker: an independent oracle for D4 0.69 §9.7 (evidence 1.71 §2.2).

Written from the specification text alone, without reading the production
chunker. It imports nothing from `upms`. It favours obvious correctness over
speed. Positions are scalar (character) offsets inside this module and UTF-8
byte offsets in its output.

§9.7 does not fix every answer. Each choice this module makes is a field of
`Readings`; the default is the reading taken, the other value is an admissible
alternative. `OPEN_POINTS` lists those and the points without a switch.

After the first comparison with production two defects of this module were
corrected, both in `sentences` after a Chinese mark: whitespace there went with
the next sentence, and a combining character was cut from the mark. The
alternatives `plain_blocks` and `closers_after_cjk`'s Close class also date from
then; no default was changed to match production.
"""

from __future__ import annotations

import dataclasses
import re

import regex  # for the Unicode Sentence_Break property only

MAXIMUM = 256
TARGET = 200
OVERLAP = 32


@dataclasses.dataclass(frozen=True)
class Readings:
    # "every Markdown heading line": a line that is itself a heading (ATX, #).
    # True also takes setext headings (text underlined by === or ---).
    setext: bool = False
    # A heading or fence indented inside a list item is recognised relative to
    # that item, as Markdown does. False: only within three columns of the line.
    list_containers: bool = True
    # Blank lines after a fence go with the fence ("whitespace between units
    # belongs to the preceding chunk"). False: they begin the next region.
    blank_after_fence_to_fence: bool = True
    # The heading line is a block of its own. False: part of the next block.
    heading_is_block: bool = True
    # A list item holds its nested items. False: every item is its own unit.
    items_nest: bool = True
    # A line break inside a paragraph is a UAX #29 boundary (rule SB4).
    # False: soft line breaks are read as spaces.
    newline_ends_sentence: bool = True
    # "also after 。！？；": directly after. True: after closing marks too.
    closers_after_cjk: bool = False
    # "packed up to a target": a chunk never passes the target by packing.
    # True: packing goes on below the target and may overshoot to the maximum.
    overshoot: bool = False
    # The pieces of a split unit pack with their neighbours. True: only with
    # each other.
    split_units_pack_apart: bool = False
    # Whitespace at a window's cut goes with the token the tokenizer attributes
    # it to, so a window's own text has 256 tokens. True: with the preceding
    # window (a trailing space is one more token, so that window holds 255).
    window_space_precedes: bool = False
    # A window's own text, tokenized alone, also stays within the maximum.
    # False: only the count within the unit's tokenization is bounded.
    window_recount: bool = True
    # Blocks follow CommonMark. True: only §9.7's own words, line by line
    # (`plain_blocks`); items_nest and heading_is_block then have no effect.
    # Added after the comparison with production, as an alternative only.
    plain_blocks: bool = False


DEFAULT = Readings()

# Points where §9.7 does not determine one answer. "reading:" is what is done.
OPEN_POINTS = """
Markdown dialect: none is named. reading: CommonMark with GFM tables.
 1 setext headings. reading: not heading lines (Readings.setext).
 2 '#Title' without a space, '#######', '# T ##'. reading: not a heading, not a
   heading, title 'T' (CommonMark).
 3 headings and fences in list items (Readings.list_containers); on the marker's
   own line ('- # X', '- ```') or in a block quote. reading: not recognised.
 4 fences: backticks or tildes, at least 3, closed by at least as many of the
   same mark alone on a line, otherwise open to the end of the text. A backtick
   fence's info string holds no backtick (CommonMark).
 5 indented code is not a region (it is not fenced); its smaller units are lines.
 6 line ends are LF, CR and CRLF; U+2028, U+2029, U+0085, VT, FF are not.
   Sentence rules (UAX #29 SB4) do break after U+2028, U+2029 and U+0085.
 7 blank line: only Unicode White_Space. CommonMark: only spaces and tabs.
Regions
 8 blank lines between a fence and what follows
   (Readings.blank_after_fence_to_fence).
 9 whitespace before the first heading line: a region and a chunk of its own,
   which "no chunk crosses" a heading line and "cover every byte" together force.
10 the empty text: no chunk.
11 region numbers: from 0 in text order; under version 1, which has no regions,
   None.
Units
12 heading line as a unit (Readings.heading_is_block); nested items
   (Readings.items_nest).
13 sentence details (newline_ends_sentence, closers_after_cjk); which Unicode
   version; whether "for Chinese" depends on a language tag. reading: the four
   marks count in any text. Literally "also after" cuts a closing quote from its
   sentence; UAX #29's Close class would cut an opening bracket from its text.
14 graphemes (emoji sequences, combining marks) have no protection: a cut may
   fall between any two scalars where the tokenizer has a token boundary.
Packing
15 overshoot, split_units_pack_apart (Readings).
16 special tokens (<s>, </s>), the prefix and the header are not counted: "the
   chunk" is its text.
17 a chunk's count is that of its joined text, not a sum over units; trailing
   whitespace counts as the tokenizer counts it.
18 last-resort windows are chunks; a short last window takes no further units.
Windows
19 token boundaries need not fall on scalars (one scalar may give several
   tokens), and a window tokenized alone may count differently (window_recount).
20 whitespace at a cut (window_space_precedes).
21 whether version 1 covers whitespace and gives a whitespace-only span a
   window. reading: yes, the whole span is covered.
"""


@dataclasses.dataclass(frozen=True)
class Chunk:
    byte_start: int
    byte_end: int
    region: int | None
    heading_path: tuple[str, ...]
    spans: tuple[int, ...]  # numbers of the spans the chunk covers
    window: bool = False  # a last-resort window (version 2) or any window (1)


# --------------------------------------------------------------- tokens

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


# --------------------------------------------------------------- lines

@dataclasses.dataclass(frozen=True)
class Line:
    start: int
    end: int  # after its line end
    column: int  # of its first character that is not a space or tab
    body: str  # from that character, without trailing whitespace

    @property
    def blank(self) -> bool:
        return not self.body


def is_space(text: str) -> bool:
    return regex.fullmatch(r"\p{White_Space}*", text) is not None


def split_lines(text: str) -> list[Line]:
    lines = []
    for match in re.finditer(r"[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+", text):
        raw = match.group().rstrip("\r\n")
        column = 0
        for char in raw:
            if char == " ":
                column += 1
            elif char == "\t":
                column += 4 - column % 4
            else:
                break
        body = "" if is_space(raw) else raw.strip(" \t")
        lines.append(Line(match.start(), match.end(), column, body))
    return lines


# ------------------------------------------------------------ Markdown lines

def heading(body: str) -> tuple[int, str] | None:
    """The level and title of an ATX heading line."""
    match = re.fullmatch(r"(#{1,6})(?:[ \t]+(.*))?", body)
    if not match:
        return None
    title = re.sub(r"(?:^|[ \t]+)#+[ \t]*$", "", match.group(2) or "")
    return len(match.group(1)), title.strip(" \t")


def fence_opening(body: str) -> str | None:
    match = re.match(r"(`{3,})[^`]*$|(~{3,})", body)
    return match and (match.group(1) or match.group(2))


def closes(body: str, opening: str) -> bool:
    return len(body) >= len(opening) and set(body) == {opening[0]}


def list_marker(line: Line) -> int | None:
    """The column where a list item's content begins, if the line starts one."""
    if re.fullmatch(r"([-*_])(?:[ \t]*\1){2,}", line.body):
        return None  # a thematic break
    match = re.match(r"([-+*]|\d{1,9}[.)])([ \t]+|$)", line.body)
    if not match:
        return None
    space = len(match.group(2))
    return line.column + len(match.group(1)) + (space if 1 <= space <= 4 else 1)


def interrupts_paragraph(line: Line) -> bool:
    """Whether a list item may start directly below a paragraph's text."""
    if list_marker(line) is None:
        return False
    return re.match(r"([-+*]|1[.)])[ \t]+\S", line.body) is not None


def starts_table(line: Line, following: Line | None) -> bool:
    if following is None or "|" not in line.body:
        return False

    def cells(row: str) -> list[str]:
        row = re.sub(r"\\\|", "", row.strip())
        return row.removeprefix("|").removesuffix("|").split("|")

    rule = cells(following.body)
    return ("-" in following.body and len(rule) == len(cells(line.body))
            and all(re.fullmatch(r"\s*:?-+:?\s*", cell) for cell in rule))


# ------------------------------------------------------- regions and headings

def structure(text: str, readings: Readings):
    """The text's regions [(start, end, is_fence)] and headings
    [(start, level, title)]."""
    lines = split_lines(text)
    cuts: dict[int, str] = {0: "text"}
    headings = []
    containers: list[int] = []  # content columns of the open list items
    opening, base = None, 0
    for number, line in enumerate(lines):
        if opening:
            if line.column - base <= 3 and closes(line.body, opening):
                opening = None
                cuts[line.end] = "text"
            continue
        if line.blank:
            continue
        while containers and line.column < containers[-1]:
            containers.pop()
        base = containers[-1] if containers and readings.list_containers else 0
        if line.column - base <= 3:
            opening = fence_opening(line.body)
            if opening:
                cuts[line.start] = "fence"
                continue
            found = heading(line.body)
            if not found and readings.setext and number + 1 < len(lines):
                below = lines[number + 1]
                if (re.fullmatch(r"=+|-+", below.body) and below.column <= 3
                        and list_marker(line) is None):
                    found = (1 if "=" in below.body else 2), line.body
            if found:
                cuts[line.start] = "heading"
                headings.append((line.start, *found))
                continue
        content = list_marker(line)
        if content is not None and line.column - base <= 3:
            containers.append(content)
    starts = sorted(start for start in cuts if start < len(text))
    regions: list[tuple[int, int, bool]] = []
    for start, end in zip(starts, starts[1:] + [len(text)]):
        if (readings.blank_after_fence_to_fence and regions and regions[-1][2]
                and cuts[start] == "text"):
            # "whitespace between units belongs to the preceding chunk"
            after = start
            for line in lines:
                if line.start == after and line.blank and line.end <= end:
                    after = line.end
            regions[-1] = (regions[-1][0], after, True)
            start = after
        if start < end:
            regions.append((start, end, cuts.get(start) == "fence"))
    return regions, headings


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
    kind: str  # heading, paragraph, table, code, item
    lines: list[Line]
    content: int = 0  # an item's content column


def blocks(lines: list[Line], base: int = 0) -> list[Block]:
    """The blocks of a run of lines. Blank lines stay with the block before
    them; leading blank lines go with the first block."""
    found: list[Block] = []
    pending: list[Line] = []
    at = 0
    while at < len(lines):
        line = lines[at]
        if line.blank:
            (found[-1].lines if found else pending).append(line)
            at += 1
            continue
        indent = line.column - base
        content = list_marker(line) if indent <= 3 else None
        until = at + 1
        if indent <= 3 and heading(line.body):
            block = Block("heading", [])
        elif indent >= 4:
            block = Block("code", [])
            while until < len(lines) and not lines[until].blank \
                    and lines[until].column - base >= 4:
                until += 1
        elif content is not None:
            block = Block("item", [], content)
            while until < len(lines):
                below = lines[until]
                lazy = (not lines[until - 1].blank and list_marker(below) is None
                        and heading(below.body) is None)
                if not (below.blank or below.column >= content or lazy):
                    break
                until += 1
        elif starts_table(line, lines[at + 1] if at + 1 < len(lines) else None):
            block = Block("table", [])
            while until < len(lines) and not lines[until].blank \
                    and list_marker(lines[until]) is None:
                until += 1
        else:
            block = Block("paragraph", [])
            while until < len(lines) and not lines[until].blank \
                    and not interrupts_paragraph(lines[until]) \
                    and not starts_table(lines[until], lines[until + 1]
                                         if until + 1 < len(lines) else None):
                until += 1
        block.lines = pending + lines[at:until]
        pending = []
        found.append(block)
        at = until
    if pending:
        found.append(Block("paragraph", pending))
    return found


def plain_blocks(lines: list[Line]) -> list[Block]:
    """"A table, a list item, a paragraph ended by a blank line", line by line:
    a line with a list marker begins an item, at any depth; a line after a blank
    line begins a block; a table runs while its lines hold a pipe."""
    found: list[Block] = []
    pending: list[Line] = []
    gap = True
    for number, line in enumerate(lines):
        if line.blank:
            (found[-1].lines if found else pending).append(line)
            gap = True
            continue
        in_table = not gap and found[-1].kind == "table"
        rule = lines[number + 1].body if number + 1 < len(lines) else ""
        table = "|" in line.body and re.fullmatch(
            r"\|?[ \t]*:?-+:?[ \t]*(\|[ \t]*:?-+:?[ \t]*)*\|?", rule) and "|" in rule
        item = re.match(r"([-+*]|\d{1,9}[.)])[ \t]", line.body)
        if gap or (in_table and "|" not in line.body) or (
                not in_table and (item or table)):
            found.append(Block("table" if table else "paragraph", pending))
            pending = []
        found[-1].lines.append(line)
        gap = False
    return found or [Block("paragraph", pending)]


def item_blocks(block: Block) -> list[Block]:
    """The blocks inside a list item; its marker stays with the first one."""
    position = next(i for i, line in enumerate(block.lines) if not line.blank)
    first = block.lines[position]
    body = re.sub(r"^([-+*]|\d{1,9}[.)])[ \t]*", "", first.body)
    inner = dataclasses.replace(first, column=block.content, body=body)
    return blocks(block.lines[:position] + [inner] + block.lines[position + 1:],
                  block.content)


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


def sentences(text: str, readings: Readings) -> list[int]:
    """Sentence starts in a paragraph, the first (0) included."""
    if readings.newline_ends_sentence:
        uax = sentence_boundaries(text)
    else:
        uax = sentence_boundaries(re.sub(r"[\r\n]", " ", text))
    cuts = {0, *uax}
    # SB5 keeps combining and format characters with the mark before them, and
    # whitespace between units belongs to the preceding one.
    # The alternative takes UAX #29's Close class, as its rule SB9 does; that
    # class also holds opening brackets and quotes.
    closers = r"\p{Sentence_Break=Close}*" if readings.closers_after_cjk else ""
    after = (r"[。！？；][\p{Sentence_Break=Extend}\p{Sentence_Break=Format}]*"
             + closers + r"\p{White_Space}*")
    for mark in regex.finditer(after, text):
        cuts -= set(range(mark.start() + 1, mark.end()))
        cuts.add(mark.end())
    starts: list[int] = []
    ordered = sorted(cut for cut in cuts if cut < len(text))
    for start, end in zip(ordered, ordered[1:] + [len(text)]):
        # Whitespace between units belongs to the preceding one.
        if start == 0 or not is_space(text[start:end]):
            starts.append(start)
    return starts


# ----------------------------------------------------------------- windows

def windows(text: str, start: int, end: int, tokens: Tokens,
            readings: Readings) -> list[tuple[int, int]]:
    """Windows of at most 256 tokens over [start, end), overlapping by 32."""
    unit = text[start:end]
    offsets = tokens.offsets(unit)

    def place(token: int) -> int:
        """Where the text of this token begins."""
        if token == 0:
            return 0
        if token == len(offsets):
            return len(unit)
        position, stop = offsets[token]
        while (readings.window_space_precedes and position < stop
                and is_space(unit[position])):
            position += 1
        return position

    result = []
    first = 0
    while True:
        last = min(first + MAXIMUM, len(offsets))
        while readings.window_recount and \
                tokens.count(unit[place(first):place(last)]) > MAXIMUM:
            last -= 1
        result.append((start + place(first), start + place(last)))
        if last == len(offsets):
            return result
        assert last - OVERLAP > first, "a window must advance"
        first = last - OVERLAP


# ----------------------------------------------------------------- packing

@dataclasses.dataclass
class Unit:
    start: int
    end: int
    window: bool = False
    group: int = -1  # the top-level block this piece was split from


def tile(starts: list[int], end: int) -> list[tuple[int, int]]:
    return list(zip(starts, starts[1:] + [end]))


def split_block(text: str, block: Block, start: int, end: int, tokens: Tokens,
                readings: Readings) -> list[Unit]:
    """A block, or its next smaller units if it is above the maximum."""
    if tokens.count(text[start:end]) <= MAXIMUM:
        return [Unit(start, end)]
    if block.kind == "item":
        inner = item_blocks(block)
        if len(inner) > 1:
            return split_all(text, inner, start, end, tokens, readings)
        return split_block(text, inner[0], start, end, tokens, readings)
    if block.kind in ("table", "code"):
        pieces = [line.start for line in block.lines]
    else:
        pieces = [start + cut for cut in sentences(text[start:end], readings)]
        if len(pieces) == 1:  # "text with no sentence boundary"
            pieces = [line.start for line in block.lines]
    pieces[0] = start
    units = []
    for left, right in merge_blank(text, tile(pieces, end)):
        if tokens.count(text[left:right]) <= MAXIMUM:
            units.append(Unit(left, right))
        else:
            units += [Unit(a, b, True)
                      for a, b in windows(text, left, right, tokens, readings)]
    return units


def merge_blank(text: str, ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged: list[tuple[int, int]] = []
    for left, right in ranges:
        if merged and is_space(text[left:right]):
            merged[-1] = (merged[-1][0], right)
        else:
            merged.append((left, right))
    return merged


def flatten(found: list[Block]) -> list[Block]:
    """Every nested item as a block beside its parent (items_nest=False)."""
    result = []
    for block in found:
        if block.kind != "item":
            result.append(block)
            continue
        inner = item_blocks(block)
        nested = next((i for i, b in enumerate(inner) if b.kind == "item"), None)
        if nested is None:
            result.append(block)
        else:
            own = [line for b in inner[:nested] for line in b.lines]
            result += [Block("paragraph", own), *flatten(inner[nested:])]
    return result


def split_all(text, found, start, end, tokens, readings) -> list[Unit]:
    starts = [block.lines[0].start for block in found]
    starts[0] = start
    units = []
    for number, (block, (left, right)) in enumerate(zip(found, tile(starts, end))):
        pieces = split_block(text, block, left, right, tokens, readings)
        for piece in pieces:
            piece.group = number if len(pieces) > 1 else -1
        units += pieces
    return units


def pack(text: str, units: list[Unit], tokens: Tokens,
         readings: Readings) -> list[Unit]:
    chunks: list[Unit] = []
    for unit in units:
        last = chunks[-1] if chunks else None
        if last and not last.window and not unit.window \
                and not (readings.split_units_pack_apart and last.group != unit.group):
            joined = tokens.count(text[last.start:unit.end])
            if joined <= TARGET or (
                    readings.overshoot and joined <= MAXIMUM
                    and tokens.count(text[last.start:last.end]) < TARGET):
                last.end = unit.end
                continue
        chunks.append(dataclasses.replace(unit))
    return chunks


def region_chunks(text, start, end, fence, tokens, readings) -> list[Unit]:
    if tokens.count(text[start:end]) <= MAXIMUM:
        return [Unit(start, end)]  # "A region that fits the maximum is one chunk"
    lines = [line for line in split_lines(text) if start <= line.start < end]
    if fence:
        found = [Block("code", lines)]
    elif readings.plain_blocks:
        found = plain_blocks(lines)
    else:
        found = blocks(lines)
        if not readings.items_nest:
            found = flatten(found)
        if (not readings.heading_is_block and len(found) > 1
                and found[0].kind == "heading"):
            found[1].lines = found[0].lines + found[1].lines
            del found[0]
    return pack(text, split_all(text, found, start, end, tokens, readings),
                tokens, readings)


# ------------------------------------------------------------- entry point

def reference_chunks(text: str, version: int, tokens: Tokens,
                     spans: list[tuple[int, int]] | None = None,
                     readings: Readings = DEFAULT) -> list[Chunk]:
    """The chunks of one revision's text (or one record field).

    `spans` are the revision's spans as byte ranges; by default one span covers
    the text."""
    byte_at = [0]
    for char in text:
        byte_at.append(byte_at[-1] + len(char.encode("utf-8")))
    char_at = {byte: i for i, byte in enumerate(byte_at)}
    if spans is None:
        spans = [(0, byte_at[-1])] if text else []
    regions, headings = structure(text, readings)

    ranges: list[tuple[int, int, int | None, bool]] = []
    if version == 1:
        for left, right in spans:
            if left < right:
                ranges += [(a, b, None, True) for a, b in windows(
                    text, char_at[left], char_at[right], tokens, readings)]
    elif version == 2:
        for number, (start, end, fence) in enumerate(regions):
            ranges += [(unit.start, unit.end, number, unit.window) for unit in
                       region_chunks(text, start, end, fence, tokens, readings)]
    else:
        raise ValueError(f"embedding version {version} is not specified")

    result = []
    for start, end, region, window in ranges:
        low, high = byte_at[start], byte_at[end]
        covered = tuple(number for number, (left, right) in enumerate(spans)
                        if left < high and low < right)
        path = heading_path(start, end, headings, len(text))
        result.append(Chunk(low, high, region, path, covered, window))
    return result
