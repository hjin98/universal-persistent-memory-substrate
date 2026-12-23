"""Block structure of CommonMark 0.31.2 with the tables of GFM 0.29, for the
reference chunker (D4 0.79 §9.7; evidence 1.81 §2.2).

Written from the two specifications. It finds only what chunking needs: which
lines are headings, fences, tables, list items and other blocks. Inline content
is not parsed. A block is known by the line where it starts; a heading and a
fence also by the line where they end.
"""

from __future__ import annotations

import dataclasses
import re

import regex  # for nested parentheses

BLANKS = " \t\0"  # "\0" pads a tab to its stop
NUL = "\udc00"  # stands for a "\0" of the text, which has no lone surrogate


@dataclasses.dataclass
class Node:
    kind: str  # document quote item | paragraph heading fence code table html break
    first: int  # its first line
    last: int = -1  # after its last line (headings and fences)
    level: int = 0
    title: str = ""
    children: list["Node"] = dataclasses.field(default_factory=list)
    width: int = 0  # an item: columns its lines are indented by
    # While a leaf is open: a fence's opening marks, an HTML block's end pattern,
    # a paragraph's lines, a fence's own indentation.
    marks: str = ""
    until: str = ""
    lines: list[str] = dataclasses.field(default_factory=list)
    defined: int = 0  # a paragraph's first lines already taken as link definitions


def split_lines(text: str) -> list[tuple[int, int]]:
    """Lines as character ranges, line ends (LF, CR, CRLF) included."""
    return [m.span() for m in re.finditer(r"[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+", text)]


def _expand(line: str) -> str:
    out = ""
    line = line.replace("\0", NUL)
    for part in re.split("(\t)", line):
        out += part if part != "\t" else "\0" * (3 - len(out) % 4) + "\t"
    return out


def _blank(text: str) -> bool:
    return not text.strip(BLANKS)


def _indent(text: str) -> int:
    return len(text) - len(text.lstrip(BLANKS))


def _clean(text: str) -> str:
    return text.replace("\0", "").strip(" \t").replace(NUL, "\0")


_S = "[ \t\0]"
_ATX = re.compile(rf"(#{{1,6}})(?:{_S}+(.*))?$")
_FENCE = re.compile(r"(`{3,})[^`]*$|(~{3,})")
_BREAK = re.compile(rf"([-*_])(?:{_S}*\1){{2,}}{_S}*$")
_SETEXT = re.compile(rf"(=+|-+){_S}*$")
_ITEM = re.compile(rf"([-+*]|([0-9]{{1,9}})[.)])(?={_S}|$)")
_T = "[ \t\v\f\0]"  # GFM's tables also allow these
_DELIMITERS = re.compile(rf"\|?{_T}*:?-+:?{_T}*(?:\|{_T}*:?-+:?{_T}*)*\|?{_T}*$")

_TAGS = ("address article aside base basefont blockquote body caption center col colgroup dd "
         "details dialog dir div dl dt fieldset figcaption figure footer form frame frameset h1 h2 "
         "h3 h4 h5 h6 head header hr html iframe legend li link main menu menuitem nav noframes ol "
         "optgroup option p param search section summary table tbody td tfoot th thead title tr "
         "track ul").split()
_ATTRIBUTE = (r"(?:[ \t]+[a-zA-Z_:][a-zA-Z0-9_.:-]*"
              r"(?:[ \t]*=[ \t]*(?:[^ \t\"'=<>`]+|'[^']*'|\"[^\"]*\"))?)")
_HTML = [  # the start condition, the end condition ("" is a blank line)
    (re.compile(r"<(?:script|pre|textarea|style)(?:[ \t]|>|$)", re.I | re.A),
     r"(?ai)</(?:script|pre|textarea|style)>"),
    (re.compile(r"<!--"), r"-->"),
    (re.compile(r"<\?"), r"\?>"),
    (re.compile(r"<![A-Za-z]"), r">"),
    (re.compile(r"<!\[CDATA\["), r"\]\]>"),
    (re.compile(rf"</?(?:{'|'.join(_TAGS)})(?:[ \t]|/?>|$)", re.I | re.A), ""),
]
_HTML_7 = re.compile(rf"(?!(?i:<(?:pre|script|style|textarea)(?![a-zA-Z0-9-])))"
                     rf"(?:<[a-zA-Z][a-zA-Z0-9-]*{_ATTRIBUTE}*[ \t]*/?>"
                     r"|</[a-zA-Z][a-zA-Z0-9-]*[ \t]*>)[ \t]*$")

_DEFINITION = regex.compile(
    r"[ \t]*\[(?![ \t\n]*\])(?P<label>(?:\\.|[^\\\[\]])+)\]:[ \t]*\n?[ \t]*"
    r"(?:<(?:\\[^\n]|[^\\<>\n])*>"  # a destination: in angle brackets, or with balanced parentheses
    r"|(?!<)(?P<bare>(?:\\[!-~]|\\|[^\\()\x00-\x20\x7f]|\((?&bare)?\))+))"
    r"(?:(?:[ \t]+|[ \t]*\n[ \t]*)(?:\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\)))?"
    r"[ \t]*(?:\n|$)", regex.S)


def _definitions(lines: list[str]) -> int:
    """How many of a paragraph's first lines are link reference definitions."""
    text, at = "\n".join(line.replace("\0", "") for line in lines), 0
    while (match := _DEFINITION.match(text, at)) and len(match["label"]) <= 999:
        at = match.end()
    return len(lines) if at >= len(text) else text.count("\n", 0, at)


def _cells(row: str) -> int:
    """A row's cells; one pipe alone has none, and is no row."""
    row = _clean(row).rstrip(" \t\v\f").replace("\\|", "x")  # an escaped pipe is content
    return 0 if row == "|" else row.removeprefix("|").removesuffix("|").count("|") + 1


def _html(text: str, in_paragraph: bool) -> str | None:
    text = text.replace("\0", "")
    for start, end in _HTML:
        if start.match(text):
            return end
    return "" if not in_paragraph and _HTML_7.match(text) else None


def parse(text: str) -> Node:
    """The document's tree of blocks."""
    document = Node("document", 0)
    stack = [document]  # the open containers
    leaf: Node | None = None  # the open leaf of the innermost one

    def close():
        nonlocal leaf
        if leaf is not None and leaf.last < 0:
            leaf.last = number
        leaf = None

    def leave():
        """Close the containers that the line does not continue."""
        nonlocal stack
        for node in stack[matched:]:
            node.last = number
        stack = stack[:matched]

    number = -1
    for number, (low, high) in enumerate(split_lines(text)):
        line = _expand(text[low:high].rstrip("\r\n"))
        # 1. Which open containers does the line continue?
        matched, rest = 1, line
        for node in stack[1:]:
            indent = _indent(rest)
            if node.kind == "quote":
                if indent > 3 or rest[indent:indent + 1] != ">":
                    break
                rest = rest[indent + 1:]
                rest = rest[1:] if rest[:1] and rest[0] in BLANKS else rest
            elif _blank(rest):
                if not node.children and leaf is None:
                    break  # an item begins with at most one blank line
                rest = ""
            elif indent >= node.width:
                rest = rest[node.width:]
            else:
                break
            matched += 1
        inside = matched == len(stack)
        if inside and leaf is not None and leaf.kind == "fence":
            mark = _clean(rest)
            if _indent(rest) <= 3 and len(mark) >= len(leaf.marks) and set(mark) == {leaf.marks[0]}:
                leaf.last = number + 1
                leaf = None
            continue
        if inside and leaf is not None and leaf.kind == "html":
            if leaf.until and re.search(leaf.until, rest) or not leaf.until and _blank(rest):
                leaf.last = number + bool(leaf.until)
                leaf = None
            continue

        # 2. Does the line start new blocks?
        started = False

        def enter(node: Node):
            """Close what the line does not continue, and add the new block."""
            nonlocal leaf, started
            if not started:
                close()
                leave()
                started = True
            stack[-1].children.append(node)

        while not _blank(rest):
            indent = _indent(rest)
            body = rest[indent:]
            paragraph = leaf if inside and not started and leaf is not None \
                and leaf.kind == "paragraph" else None
            if indent > 3:
                if not (leaf is not None and leaf.kind == "paragraph" and not started):
                    if not (inside and leaf is not None and leaf.kind == "code" and not started):
                        enter(leaf_node := Node("code", number, number + 1))
                        leaf = leaf_node
                    leaf.last = number + 1 if leaf.kind == "code" else leaf.last
                break
            if body[0] == ">":
                enter(quote := Node("quote", number))
                stack.append(quote)
                rest = body[1:]
                rest = rest[1:] if rest[:1] and rest[0] in BLANKS else rest
                continue
            if found := _ATX.match(body):
                title = re.sub(rf"(?:^|{_S}+)#+{_S}*$", "", found.group(2) or "")
                enter(Node("heading", number, number + 1, len(found.group(1)), _clean(title)))
                break
            if found := _FENCE.match(body):
                enter(leaf_node := Node("fence", number, marks=found.group(1) or found.group(2)))
                leaf = leaf_node
                break
            end = _html(body, leaf is not None and leaf.kind == "paragraph" and not started)
            if end is not None:
                enter(leaf_node := Node("html", number, until=end))
                leaf = leaf_node
                if end and re.search(end, body):
                    leaf.last, leaf = number + 1, None
                break
            if paragraph and (found := _SETEXT.match(body)):
                count = _definitions(paragraph.lines)
                paragraph.defined += count
                del paragraph.lines[:count]
                if paragraph.lines:  # else the line underlines nothing
                    title = " ".join(map(_clean, paragraph.lines))
                    node = Node("heading", paragraph.first + paragraph.defined, number + 1,
                                1 if found.group(1)[0] == "=" else 2, title)
                    paragraph.last = node.first
                    if not paragraph.defined:
                        stack[-1].children.remove(paragraph)
                    stack[-1].children.append(node)
                    leaf, started = None, True
                    break
            if _BREAK.match(body):
                enter(Node("break", number, number + 1))
                break
            found = _ITEM.match(body)
            if found and not (paragraph and (_blank(body[found.end():])
                                             or found.group(2) and int(found.group(2)) != 1)):
                after = body[found.end():]
                gap = _indent(after)
                gap = gap if 1 <= gap <= 4 and not _blank(after) else 1
                enter(item := Node("item", number, width=indent + found.end() + gap))
                stack.append(item)
                rest = after[gap:]
                continue
            if paragraph and paragraph.lines and _DELIMITERS.match(body) \
                    and _cells(body) == _cells(paragraph.lines[-1]):
                paragraph.last = number - 1
                if len(paragraph.lines) == 1 and not paragraph.defined:
                    stack[-1].children.remove(paragraph)
                stack[-1].children.append(leaf_node := Node("table", number - 1))
                leaf, started = leaf_node, True
                break
            break

        # 3. The text that remains.
        if started and not _blank(rest) and stack[-1].first == number \
                and stack[-1].kind in ("quote", "item") and not stack[-1].children:
            stack[-1].children.append(leaf := Node("paragraph", number, lines=[rest]))
        elif started:
            continue
        elif _blank(rest):
            # A blank line closes a paragraph and a table, and every container it
            # does not continue (a quotation, or an item that is still empty).
            if not inside or leaf is not None and leaf.kind != "code":
                close()
            leave()
        elif leaf is not None and leaf.kind == "paragraph":
            leaf.lines.append(rest)  # also a lazy continuation line
        elif inside and leaf is not None and leaf.kind in ("table", "code") \
                and (_cells(rest) if leaf.kind == "table" else _indent(rest) > 3):
            pass
        else:
            close()
            leave()
            stack[-1].children.append(leaf := Node("paragraph", number, lines=[rest]))
    number += 1
    close()
    matched = 0
    leave()
    return document
