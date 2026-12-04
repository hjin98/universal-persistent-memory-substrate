"""F-STRUCT (evidence 1.81 §2.1, CH-1): fixed texts with their expected chunks.

The expectations were derived by hand from D4 0.79 §9.7, not by running a
chunker. Where a token count decides a boundary, the count was taken from the
pinned tokenizer directly (`Tokenizer.encode`, without special tokens) and the
arithmetic is in a comment. The long English texts use the words "one" to
"eight", each one token, so a window's bounds can be counted in words.

Every text is built from its expected version 2 chunks, in order.
"""

from __future__ import annotations

import dataclasses


@dataclasses.dataclass(frozen=True)
class Expected:
    byte_start: int
    byte_end: int
    region: int | None  # None under version 1, which has no regions
    heading_path: tuple[str, ...]
    spans: tuple[int, ...]


@dataclasses.dataclass(frozen=True)
class Fixture:
    name: str
    text: str
    frame: dict
    spans: list[tuple[int, int]]  # byte ranges, disjoint and covering the text
    v1: list[Expected]
    v2: list[Expected]


def size(text: str) -> int:
    return len(text.encode("utf-8"))


def words(count: int) -> str:
    """`count` words of one token each."""
    cycle = "one two three four five six seven eight".split()
    return " ".join(cycle[i % 8] for i in range(count))


def sentence(count: int) -> str:
    """One sentence of `count` + 1 tokens: the words and the full stop."""
    return "One" + words(count)[3:] + "."


FIXTURES: list[Fixture] = []


def add(name, pieces, v1=None, spans=None, speaker="owner", channel="notes"):
    """`pieces`: (chunk text, region, heading path[, covered spans]) in order.
    `spans`: the span texts' byte lengths, by default one span.
    `v1`: (start, end, heading path, span); by default one window for the text,
    in no section (the text is short and starts before or without a heading)."""
    text = "".join(piece[0] for piece in pieces)
    bounds, at = [], 0
    for length in spans or ([size(text)] if text else []):
        bounds.append((at, at + length))
        at += length
    assert at == size(text), name
    if v1 is None:
        v1 = [(0, size(text), (), 0)] if text else []
    v2, at = [], 0
    for chunk, region, path, *covered in pieces:
        v2.append(Expected(at, at + size(chunk), region, path,
                           covered[0] if covered else (0,)))
        at += size(chunk)
    FIXTURES.append(Fixture(
        name, text, {"channel": channel, "speaker": speaker}, bounds,
        [Expected(a, b, None, path, (span,)) for a, b, path, span in v1], v2))
    return FIXTURES[-1]


# ----------------------------------------------------------- short texts

# The evidence's own example. Two spans, so version 1 makes one window in each.
_intro, _detail = "# A\n\nIntroduction.\n\n", "## B\n\nDetail.\n"
add("subsection", [(_intro, 0, ("A",), (0,)), (_detail, 1, ("A", "B"), (1,))],
    spans=[size(_intro), size(_detail)],
    v1=[(0, size(_intro), ("A",), 0),
        (size(_intro), size(_intro + _detail), ("A", "B"), 1)])

# The same text in one span: version 1's window lies in A's section but not in
# B's, so its path is A.
add("subsection_one_span", [(_intro, 0, ("A",)), (_detail, 1, ("A", "B"))],
    v1=[(0, size(_intro + _detail), ("A",), 0)])

# Text before the first heading, a skipped level, a return to a higher level,
# and trailing whitespace, which belongs to the last chunk.
add("levels_preamble_trailing", [
    ("Text before any heading.\n\n", 0, ()),
    ("# Plan\n\nFirst part.\n\n", 1, ("Plan",)),
    ("### Deep\n\nMore.\n\n", 2, ("Plan", "Deep")),
    ("## Next\n\nAgain.\n", 3, ("Plan", "Next")),
    ("# Other\n\nLast.  \n\n \n", 4, ("Other",)),
])

# A short section holding a fenced code block: the fence is a region, a comment
# in it is no heading, and the text after it is a third region of the section.
# OPEN: the blank line after the fence (here it goes with the fence's chunk).
_fence = [
    ("## Setup\n\nRun this:\n\n", 0, ("Setup",)),
    ("```sh\n# not a heading\nmake all\n```\n\n", 1, ("Setup",)),
    ("Then check it.\n", 2, ("Setup",)),
]
add("section_with_fence", _fence,
    v1=[(0, size("".join(p[0] for p in _fence)), ("Setup",), 0)])

# A tilde fence that holds a backtick fence; two adjacent fences.
add("fences", [
    ("~~~\n```\n# no\n~~~\n", 0, ()),
    ("```\nb\n```\n", 1, ()),
])

# Chinese punctuation in a region that fits: one chunk, however many sentences.
_zh = [("开头的话。\n\n", 0, ()),
       ("# 会议\n\n今天开会！谁来？我们都来；明天再说。\n\n", 1, ("会议",)),
       ("## 结论\n\n计划不变。\n", 2, ("会议", "结论"))]
add("chinese", _zh)

# Mixed text with a nested list and a table. Two spans: 0 is the Chinese list,
# 1 the English table; the second region covers a part of both.
_list = "# 发布 Release\n\n- 更新 the retrieval index\n  - 检查 `upms rebuild`\n- 通知大家\n\n"
_head = "## Table 表\n\n"
_table = "| 项 | Value |\n| --- | --- |\n| chunk | 256 |\n"
add("mixed_list_table", [
    (_list, 0, ("发布 Release",), (0,)),
    (_head + _table, 1, ("发布 Release", "Table 表"), (0, 1)),
], spans=[size(_list + _head), size(_table)],
    v1=[(0, size(_list + _head), ("发布 Release",), 0),
        (size(_list + _head), size(_list + _head + _table),
         ("发布 Release", "Table 表"), 1)])

# Two revisions with identical text and different speakers: the same chunks.
for _speaker in ("owner", "colleague"):
    add(f"same_text_{_speaker}", [("# Vote\n\nI agree with the plan.\n", 0, ("Vote",))],
        v1=[(0, size("# Vote\n\nI agree with the plan.\n"), ("Vote",), 0)],
        speaker=_speaker)

# CRLF line ends.
add("crlf", [("Before.\r\n\r\n", 0, ()), ("# A\r\n\r\nText.\r\n", 1, ("A",))])

# An underlined heading of two lines: both and the underline begin the region.
add("underlined_heading", [
    ("Before.\n\n", 0, ()),
    ("Release\nplan\n=======\n\nText.\n", 1, ("Release plan",)),
])

# A fence inside a list item, and one inside a quotation, are regions too. The
# item's text after its fence is in the region of what follows.
add("contained_fences", [
    ("- Run:\n\n", 0, ()),
    ("  ```sh\n  # no\n  make\n  ```\n\n", 1, ()),
    ("  Then wait.\n- Check.\n\n", 2, ()),
    ("> ~~~\n> # no\n> ~~~\n", 3, ()),
    ("> Done.\n", 4, ()),
])

# White space before the first heading belongs to the heading's region.
_space = " \n\n# A\n\nText.\n"
add("space_before_heading", [(_space, 0, ("A",))], v1=[(0, size(_space), ("A",), 0)])

# Markdown that only looks like, or hides, a heading (Astra's review, F-I16C3-01
# to -03 and -05). Each is one short text whose headings decide its regions.
add("invalid_definition", [("[x]: foo(\nHeading\n---\n", 0, ("[x]: foo( Heading",))],
    v1=[(0, 22, ("[x]: foo( Heading",), 0)])
add("valid_definition", [("[x]: foo(a)\n", 0, ()), ("Heading\n---\n", 1, ("Heading",))])
add("list_after_quote", [("> a\n", 0, ()), ("2. # B\ntext\n", 1, ("B",))])
add("no_list_in_paragraph", [("a\n2. # B\ntext\n", 0, ())])
add("next_item", [("1. a\n", 0, ()), ("2. # B\n", 1, ("B",))])
add("nul_is_text", [("a\n\0# B\nc\n", 0, ())])
add("other_digits", [("١. # B\ntext\n", 0, ())])
add("no_html_block", [("<div\u00a0x>\n", 0, ()), ("# B\n", 1, ("B",))])
add("control_is_text", [("\x1c\n", 0, ()), ("# A\n", 1, ("A",))])

# White space alone is still covered by a chunk; the empty text has none.
add("whitespace", [(" \n\n\t\n", 0, ())])
add("empty", [])

# ------------------------------------------------------------ long texts

# Packing to the target. Tokens: heading 2, paragraphs 91, 91, 91, 41, trailing
# whitespace 1. The region (317) exceeds 256. 2+91+91+1 = 185; with the third
# paragraph 276 > 200, so it starts the second chunk: 91+41+1 = 133.
# Version 1: token 224 begins at " one" after word 222 of the running text;
# the byte numbers are the tokenizer's offsets of tokens 224 and 256.
add("packing", [
    ("# Plan\n\n" + sentence(90) + "\n\n" + sentence(90) + "\n\n", 0, ("Plan",)),
    (sentence(90) + "\n\n" + sentence(40) + "\n", 0, ("Plan",)),
], v1=[(0, 1267, ("Plan",), 0), (1107, 1559, ("Plan",), 0)])

# A unit between the target and the maximum is not split. Tokens: 61, 231, 21
# (each +1 for trailing whitespace); 61+231 > 256 and 231+21 > 200.
add("unit_above_target", [
    (sentence(60) + "\n\n", 0, ()),
    (sentence(230) + "\n\n", 0, ()),
    (sentence(20) + "\n", 0, ()),
], v1=[(0, 1274, (), 0), (1114, 1551, (), 0)])


def _with_windows(name, before, long_text, after, v1, region=0):
    """A unit of one-token words above 256 tokens between two short units:
    windows of tokens 0-255 and 224-end. A window begins at the space the
    tokenizer gives to its first token."""
    built = add(name, [(before + long_text + after, region, ())], v1=v1)
    start, end = size(before), size(before + long_text)
    cuts = [(0, start), (start, start + size(words(256))),
            (start + size(words(224)), end), (end, size(built.text))]
    built.v2[:] = [Expected(a, b, region, (), (0,)) for a, b in cuts]


# A sentence of 301 tokens (302 with its trailing space).
_with_windows("long_sentence", "We saw it. ", sentence(300) + " ",
              "The dog ran to the old house.\n",
              v1=[(0, 1269, (), 0), (1109, 1541, (), 0)])

# A code line of 300 tokens (301 with its line end). The lines around it are
# units of the same region and pack with each other only on their own side.
_with_windows("long_code_line", "```\nx = 1\n", words(300) + "\n",
              "y = 2\n```\n",
              v1=[(0, 1263, (), 0), (1103, 1519, (), 0)])

# A table above the maximum is split into lines. By the tokenizer the heading,
# the two head lines and 22 rows are 195 tokens, with a 23rd row 203.
_row = "| one | two |\n"
add("long_table", [
    ("## Data\n\n| a | b |\n| --- | --- |\n" + _row * 22, 0, ("Data",)),
    (_row * 18, 0, ("Data",)),
], v1=[(0, 450, ("Data",), 0), (394, 593, ("Data",), 0)])

# Nested lists. The first two items with their nested item are 162 tokens each,
# together above 200. The third item is above 256 (284), so it is split into its
# text and nested items of 61 each: 183, and with the last (101) above 200.
_item = "- " + words(80) + "\n  - " + words(80) + "\n"
add("nested_list", [
    (_item, 0, ()),
    (_item, 0, ()),
    ("- " + words(60) + "\n  - " + words(60) + "\n  - " + words(60) + "\n", 0, ()),
    ("  - " + words(100) + "\n", 0, ()),
], v1=[(0, 1270, (), 0), (1111, 2383, (), 0), (2223, 3022, (), 0)])

# A Chinese paragraph of 80 sentences ended by all four marks. By the tokenizer
# the heading and 46 sentences are 199 tokens, 47 are 203; the other 34 are 145.
_marks = ["我们今天开会。", "他们明天来！", "你看见了吗？", "这是一个新的计划；"]
_spoken = [_marks[i % 4] for i in range(80)]
add("chinese_long", [
    ("# 计划\n\n" + "".join(_spoken[:46]), 0, ("计划",)),
    ("".join(_spoken[46:]) + "\n", 0, ("计划",)),
], v1=[(0, 1261, ("计划",), 0), (1102, 1691, ("计划",), 0)])

# A one-column table above the maximum is split into lines, although its rows hold
# sentences. The two head lines are 11 tokens and a row 87: with two rows 183,
# with three 269; two rows alone are 173.
_row = "| " + sentence(40) + " " + sentence(40) + " |\n"
add("one_column_table", [
    ("| a |\n| --- |\n" + _row * 2, 0, ()),
    (_row * 2, 0, ()),
], v1=[(0, 1182, (), 0), (1027, 1638, (), 0)])

# A closing quotation mark after a sentence's last mark stays with the sentence.
# 33 sentences are 199 tokens, 34 are 205; the other 27 are 163.
_quoted = "他说“今天开会。”"
add("chinese_quotes", [(_quoted * 33, 0, ()), (_quoted * 27, 0, ())], v1=[(0, 1149, (), 0), (1005, 1620, (), 0)])

# CH-1's window fixtures. A `㌕` is three tokens and a text of them one more, so a
# boundary token falls inside a character. 85 of them are 256 tokens; 11 are the
# fewest that hold 32.


def _square(name, lead, cuts):
    built = add(name, [(lead + "㌕" * 300, 0, ())], v1=[])
    at = [size(built.text[:cut]) for pair in cuts for cut in pair]
    for low, high in zip(at[::2], at[1::2]):
        built.v1.append(Expected(low, high, None, (), (0,)))
    built.v2[:] = [dataclasses.replace(window, region=0) for window in built.v1]


_square("windows", "", [(0, 85), (74, 159), (148, 233), (222, 300)])
_square("windows_after_spaces", "   ", [(0, 88), (77, 162), (151, 236), (225, 303)])

# A closing mark after a combining one stays with the sentence (F-I16C3-04). 39
# sentences are 196 tokens, 40 are 201.
_closers = "甲；”\u0301”"
add("chinese_closers", [(_closers * 39, 0, ()), (_closers * 39, 0, ()), (_closers * 2, 0, ())],
    v1=[(0, 714, (), 0), (625, 1120, (), 0)])

# A window that counts more than 256 tokens alone ends one boundary earlier. Every
# character is one token of the whole text. The second window would be the
# characters [224, 480), 257 tokens alone; [224, 479) is 256. The third begins 32
# tokens before 479. Three characters are five bytes.
_short = "x1中" * 173
_built = add("shortened_window", [(_short, 0, ())],
             v1=[(0, 426, (), 0), (372, 797, (), 0), (745, 865, (), 0)])
_built.v2[:] = [dataclasses.replace(window, region=0) for window in _built.v1]

# An opening bracket after a sentence belongs to the next one. The first sentence and
# 32 of the bracketed ones are 196 tokens, with one more 202.
_bracketed = "（是）今天开会。"
add("chinese_brackets", [("今天开会。" + _bracketed * 32, 0, ()), (_bracketed * 13, 0, ())],
    v1=[(0, 1026, (), 0), (897, 1095, (), 0)])

# A heading's text in the path is its source: inline marks, escapes and entities stay.
add("heading_source", [("# *A* \\# &amp; `b` ##\nX\n", 0, ("*A* \\# &amp; `b`",))],
    v1=[(0, 24, ("*A* \\# &amp; `b`",), 0)])

# A line that can start a list is no table's second row (F-078-01): the item holds a
# heading, or a fence.
add("list_before_table", [("a | b\n- | -\n", 0, ()), ("    # H\n", 1, ("H",))])
add("list_before_table_fence", [("a | b\n- | -\n", 0, ()), ("    ```\n    x\n    ```\n", 1, ())])

# An escaped pipe is a cell's content, also in the first or the last cell (F-079-01): the
# table is followed by a thematic break, not underlined as a heading.
for _name, _row in (("first", "\\| | OR"), ("last", "a | \\|"), ("outside", "| \\| | OR |")):
    add(f"escaped_pipe_{_name}", [(_row + "\n--- | ---\npipe | either\n---\n", 0, ())])

# Outside pipes are optional in each row, so a one-column table's header may have none
# (F-079-R3-01). Without any pipe, `---` underlines a heading, and `:--` is a table.
for _name, _rows in (("english", "Status\n| --- |\nReady\n"), ("chinese", "状态\n| :-- |\n就绪\n"),
                     ("aligned", "Status\n:--\nReady\n")):
    add(f"bare_header_{_name}", [(_rows + "---\n", 0, ())])
add("bare_heading", [("Status\n---\nReady\n", 0, ("Status",))], v1=[(0, 17, ("Status",), 0)])

# A link definition is no table's header (F-079-R4-01): `-- ` continues the paragraph,
# which is then underlined.
_notice = "Build passed; see [log].\n\n[log]: /build/42\n"
add("definition_before_signature", [(_notice, 0, ()), ("-- \nCI bot\n---\nNext deployment: staging.\n", 1, ("-- CI bot",))])

# A line that looks like a definition is a table's header all the same, until an
# underline has taken it as a definition (F-079-R5-01).
for _name, _rule in (("pipes", "| --- |"), ("colon", ":---")):
    add(f"definition_as_header_{_name}", [(f"[r]: /u\n{_rule}\nReady\n---\n", 0, ())])
add("definition_as_header_item", [("- [r]: /u\n  | --- |\n  Ready\n\n  ---\n", 0, ())])
add("definition_as_header_quote", [("> [r]: /u\n> | --- |\n> Ready\n> ---\n", 0, ())])
add("definition_taken", [("[r]: /u\n---\n===\n", 0, ())])
add("definition_then_item_text", [("[r]: /u\n", 0, ()), ("2. Task\n===\n", 1, ("2. Task",))])

# Structures on which other parsers differ; the answers are those of CommonMark 0.31.2
# and D4 §9.7, as Astra's fifth review lists them.
for _number, _pieces in enumerate((
        [("> ```\n", 0, ()), ("x\n", 1, ())],
        [("- A | B\n  --- | ---\n", 0, ())],
        [("p\na | b\n--- | ---\n---\n", 0, ())],
        [("> p\n<span>\n", 0, ()), ("# H\n", 1, ("H",))],
        [("-\n\n\t# H\n", 0, ())],
        [("p\n--- | ---\na | b\n--- | ---\n---\n", 0, ())],
        [("[r]: /u\n", 0, ()), ("T\n===\n", 1, ("T",))])):
    add(f"parsers_differ_{_number}", _pieces)
