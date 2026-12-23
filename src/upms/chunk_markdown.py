"""Source ranges from CommonMark 0.31.2 block parsing and GFM 0.29 tables.

Only block syntax is interpreted. The cursor uses tab stops for indentation,
but every position used by the chunker refers to the original source.
"""
from bisect import bisect_left
from dataclasses import dataclass, field
import re

import regex

LINE = re.compile(r"[^\r\n]*(?:\r\n|\r|\n|$)")
WHITE = regex.compile(r"\p{White_Space}*+")
_ATX = re.compile(r"(#{1,6})(?=[ \t]|$)")
_ATX_CLOSE = re.compile(r"(?:^|[ \t])#+[ \t]*$")
_SETEXT = re.compile(r"(=++|-++)[ \t]*+\Z")
_THEMATIC_TAIL = {mark: regex.compile(r"[" + re.escape(mark) + r" \t]*\Z", regex.REVERSE)
                  for mark in "*-_"}
_FENCE = re.compile(r"`{3,}+|~{3,}+")
_ITEM = re.compile(r"(?:[-+*]|([0-9]{1,9})[.)])(?=[ \t]|$)")
_CELL = re.compile(r":?-++:?\Z")
_TABLE_SPACE = " \t\v\f"
_HTML_RAW = re.compile(r"<(?:pre|script|style|textarea)(?=[ \t>]|$)", re.I | re.ASCII)
_HTML_TAG = re.compile(
    r"</?(?:address|article|aside|base|basefont|blockquote|body|caption|center|col|"
    r"colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|"
    r"form|frame|frameset|h[1-6]|head|header|hr|html|iframe|legend|li|link|main|"
    r"menu|menuitem|nav|noframes|ol|optgroup|option|p|param|search|section|summary|"
    r"table|tbody|td|tfoot|th|thead|title|tr|track|ul)(?=[ \t]|/?>|$)", re.I | re.ASCII)
_HTML_COMPLETE = re.compile(
    r"</[A-Za-z][A-Za-z0-9-]*+[ \t]*+>[ \t]*+\Z|"
    r"<[A-Za-z][A-Za-z0-9-]*+"
    r"(?:[ \t]++[A-Za-z_:][A-Za-z0-9_.:-]*+"
    r"(?:[ \t]*=[ \t]*+(?:\"[^\"]*+\"|'[^']*+'|[^ \t\"'=<>\x60]++))?)*+"
    r"[ \t]*+/?>[ \t]*+\Z")
_HTML_RAW_OPEN = re.compile(r"<(?:pre|script|style|textarea)/>", re.I | re.ASCII)
_HTML_RAW_END = re.compile(r"</(?:pre|script|style|textarea)>", re.I | re.ASCII)
_DECLARATION = re.compile(r"<![A-Za-z]")
_LABEL = re.compile(r"\[((?:\\[\[\]\\]|[^\[\]\\]|\\(?![\[\]\\])){1,999})\]:")
_PAD = re.compile(r"[ \t]*+(?:\n[ \t]*+)?")
_ESCAPED = re.compile(r"\\[!-/:-@\[-`{-~]")
_ANGLE = re.compile(r"<(?:\\[<>\\]|[^<>\n\\]|\\(?![<>\\]))*+>")
_TITLE = {
    '"': re.compile(r'"(?:\\["\\]|[^"\\]|\\(?!["\\]))*+"'),
    "'": re.compile(r"'(?:\\['\\]|[^'\\]|\\(?!['\\]))*+'"),
    "(": re.compile(r"\((?:\\[()\\]|[^()\\]|\\(?![()\\]))*+\)"),
}
_EOL = re.compile(r"[ \t]*(?:\n|\Z)")


@dataclass(slots=True)
class Block:
    kind: str
    start: int
    end: int
    children: list = field(default_factory=list)
    level: int = 0
    label: str = ""
    has_quote: bool = False

    def has_content(self):
        return self.children or self.has_quote


def _definition(source, start):
    """Return the end of one leading link definition, if complete."""
    left = _PAD.match(source, start).end()
    label = _LABEL.match(source, left)
    if not label or len(label[1]) > 999 or not label[1].strip(" \t\n"):
        return start
    pos = _PAD.match(source, label.end()).end()
    if pos == len(source):
        return start
    if source[pos] == "<":
        dest = _ANGLE.match(source, pos)
        if not dest:
            return start
        end = dest.end()
    else:
        end, depth = pos, 0
        while end < len(source) and ord(source[end]) > 32 and source[end] != "\x7f":
            escaped = _ESCAPED.match(source, end)
            if escaped:
                end = escaped.end()
                continue
            char = source[end]
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth < 0:
                    return start
            end += 1
        if end == pos or depth:
            return start
    fallback = _EOL.match(source, end)
    title = _PAD.match(source, end).end()
    if title > end and title < len(source) and source[title] in _TITLE:
        match = _TITLE[source[title]].match(source, title)
        if match and (tail := _EOL.match(source, match.end())):
            return tail.end()
    return fallback.end() if fallback else start


def _cells(source, start, end):
    """Cell extents, ignoring optional outer pipes and escaped pipes."""
    if source[start:end].rstrip(_TABLE_SPACE) == "|":
        return []
    cells = []
    left, pos = start, start
    while pos < end:
        char = source[pos]
        if char == "\\" and pos + 1 < end and source[pos + 1] in "\\|":
            pos += 2
            continue
        if char == "|":
            cells.append((left, pos))
            left = pos + 1
        pos += 1
    cells.append((left, end))
    if source[start:start + 1] == "|":
        cells.pop(0)
    if len(cells) > 1 and not source[slice(*cells[-1])].strip(_TABLE_SPACE):
        cells.pop()
    return cells


def _table(header, source, start):
    if not (source[start] in "|:-\v\f" and ("|" in source or ":" in source or source.endswith(("\v", "\f")))):
        return False
    ends = _cells(source, start, len(source))
    return (bool(ends) and all(_CELL.fullmatch(source[a:b].strip(_TABLE_SPACE)) for a, b in ends)
            and len(_cells(header, 0, len(header))) == len(ends))


def _html(source, start, paragraph):
    # None means no start, "" means through the first blank line.
    if _HTML_RAW.match(source, start):
        return _HTML_RAW_END
    for opener, closer in (("<!--", "-->"), ("<?", "?>"), ("<![CDATA[", "]]>")):
        if source.startswith(opener, start):
            return closer
    if _DECLARATION.match(source, start):
        return ">"
    if _HTML_TAG.match(source, start) or (not paragraph and not _HTML_RAW_OPEN.match(source, start)
                                           and _HTML_COMPLETE.match(source, start)):
        return ""
    return None


def _advance_space(source, pos, col, limit=None):
    """Advance by columns, leaving the cursor inside a tab if necessary."""
    stop = len(source)
    while pos < stop and (limit is None or col < limit):
        char = source[pos]
        if char == " ":
            col += 1
        elif char == "\t":
            next_col = (col // 4 + 1) * 4
            if limit is not None and next_col > limit:
                return pos, limit
            col = next_col
        else:
            break
        pos += 1
    return pos, col


def parse(text):
    """Return a block forest plus the heading and fence blocks in source order."""
    root, hard, containers, quotes = [], [], [], []
    leaf = None
    paragraph = []
    fence_char, fence_size, html_end = "", 0, None

    for line in LINE.finditer(text):
        start, end = line.span()
        if start == end:
            break
        source = line[0].rstrip("\r\n")
        content_end = len(source.rstrip(" \t"))

        # A list owns a child list, while quotes pass their blocks through.
        pos = col = depth = 0
        children = root
        thematic = None
        while depth < len(containers):
            width, parent, item = containers[depth]
            if pos >= content_end and item is not None and item.has_content():
                # At the end of the nested content, all nonempty items can
                # take a blank line. The next quote still needs its marker.
                quote = bisect_left(quotes, depth)
                depth = quotes[quote] if quote < len(quotes) else len(containers)
                if depth == len(containers) and containers[-1][2] is not None and not containers[-1][2].has_content():
                    depth -= 1
                children = containers[depth - 1][1]
                break
            if item is None:
                mark, mark_col = _advance_space(source, pos, col, col + 4)
                if mark_col - col > 3 or source[mark:mark + 1] != ">":
                    break
                pos, col = _advance_space(source, mark + 1, mark_col + 1, mark_col + 2)
            else:
                next_pos, next_col = _advance_space(source, pos, col, col + width)
                if next_col - col < width and next_pos < content_end:
                    break
                if next_pos >= content_end and not item.has_content():
                    break
                pos, col = next_pos, next_col
            children = parent
            depth += 1
        matched = depth == len(containers)
        mark, mark_col = _advance_space(source, pos, col)
        blank = mark == len(source)
        indented = mark_col - col >= 4
        kind = leaf.kind if leaf else ""

        if matched and kind == "fence":
            leaf.end = end
            if (not indented and (closer := _FENCE.match(source, mark))
                    and source[mark] == fence_char and closer.end() - mark >= fence_size
                    and not source[closer.end():].strip(" \t")):
                leaf = None
            continue
        if matched and kind == "html" and (html_end or not blank):
            leaf.end = end
            if _html_closed(html_end, source, pos):
                leaf = None
            continue
        if matched and kind == "code" and (blank or indented):
            if not blank:
                leaf.end = end
            continue

        while True:
            live_paragraph = matched and kind == "paragraph"
            starts = ""
            detail = None
            if not blank and not indented:
                char = source[mark]
                if char == ">":
                    starts = "quote"
                elif char == "#" and (detail := _ATX.match(source, mark)):
                    starts = "heading"
                elif char in "`~" and (detail := _FENCE.match(source, mark)) and (
                        char == "~" or source.find("`", detail.end()) == -1):
                    starts = "fence"
                elif char == "<" and (detail := _html(source, mark, kind == "paragraph")) is not None:
                    starts = "html"
                elif live_paragraph and char in "=-" and (underline := _SETEXT.match(source, mark)):
                    skip = _definition_lines(paragraph)
                    if skip < len(paragraph):
                        if skip:
                            heading = Block("heading", paragraph[skip][0], end)
                            leaf.end = heading.start
                            children.append(heading)
                        else:
                            heading = leaf
                            heading.kind, heading.end = "heading", end
                        heading.level = 1 if char == "=" else 2
                        heading.label = " ".join(part.strip(" \t") for _, part in paragraph[skip:])
                        hard.append(heading)
                        leaf = None
                        break
                    # A definition-only paragraph cannot make a heading, but
                    # is still open for paragraph interruption checks.
                if not starts and char in _THEMATIC_TAIL and source[content_end - 1] == char:
                    if thematic is None:
                        tail = _THEMATIC_TAIL[char].search(source)
                        last = content_end
                        for _ in range(3):
                            last = source.rfind(char, tail.start(), last)
                            if last < 0:
                                break
                        thematic = tail.start(), last
                    if thematic[0] <= mark <= thematic[1]:
                        starts = "thematic"
                if not starts and (detail := _ITEM.match(source, mark)):
                    item_end = detail.end()
                    has_text = item_end < content_end
                    if (not live_paragraph or
                            (has_text and (not detail[1] or int(detail[1]) == 1))):
                        starts = "item"
                if not starts and live_paragraph and _table(paragraph[-1][1], source, mark):
                    if len(paragraph) > 1:
                        table_start = paragraph[-1][0]
                        leaf.end = table_start
                        leaf = Block("table", table_start, end)
                        children.append(leaf)
                    else:
                        leaf.kind, leaf.end = "table", end
                    break
            if not starts and not blank and kind == "paragraph":
                leaf.end = end
                paragraph.append((start, source[mark:]))
                break
            if (not starts and not blank and matched and kind == "table" and not indented
                    and source[mark:].rstrip(_TABLE_SPACE) != "|"):
                leaf.end = end
                break

            # A new block or a blank line closes the unmatched containers.
            while len(containers) > depth:
                if containers[-1][2] is None:
                    quotes.pop()
                _close_item(containers.pop(), start)
            matched = True
            leaf, kind = None, ""
            if starts == "quote":
                if depth and (item := containers[-1][2]) is not None:
                    item.has_quote = True
                quotes.append(depth)
                containers.append((0, children, None))
                depth += 1
                pos, col = _advance_space(source, mark + 1, mark_col + 1, mark_col + 2)
            elif starts == "item":
                item = Block("item", start, end)
                children.append(item)
                children = item.children
                marker_end = mark_col + item_end - mark
                stop, stop_col = _advance_space(source, item_end, marker_end, marker_end + 5)
                if stop_col - marker_end <= 4 and stop < len(source):
                    width = stop_col - col
                    pos, col = stop, stop_col
                else:
                    width = marker_end + 1 - col
                    pos, col = _advance_space(source, item_end, marker_end, marker_end + 1)
                containers.append((width, children, item))
                depth += 1
            elif starts or not blank:
                leaf = Block(starts or ("code" if indented else "paragraph"), start, end)
                children.append(leaf)
                if starts == "heading":
                    leaf.level = detail.end() - mark
                    label = source[detail.end():].lstrip(" \t")
                    leaf.label = _ATX_CLOSE.sub("", label).strip(" \t")
                    hard.append(leaf)
                    leaf = None
                elif starts == "fence":
                    fence_char, fence_size = char, detail.end() - mark
                    hard.append(leaf)
                elif starts == "html":
                    html_end = detail
                    if _html_closed(html_end, source, mark):
                        leaf = None
                elif starts == "thematic":
                    leaf = None
                elif leaf.kind == "paragraph":
                    paragraph = [(start, source[mark:])]
                break
            else:
                # Even a marker-only line can establish an item or end a quote.
                break
            mark, mark_col = _advance_space(source, pos, col)
            blank = mark == len(source)
            indented = mark_col - col >= 4

    while containers:
        _close_item(containers.pop(), len(text))
    return root, hard


def _close_item(container, end):
    item = container[2]
    if item is not None:
        item.end = end


def _html_closed(closer, source, pos):
    if isinstance(closer, str):
        return bool(closer) and source.find(closer, pos) != -1
    return closer.search(source, pos) is not None


def _definition_lines(lines):
    if not lines[0][1].startswith("["):
        return 0
    source = ("\n".join(part for _, part in lines) + "\n").replace("\0", "\ufffd")
    pos = 0
    while (end := _definition(source, pos)) > pos:
        pos = end
    return source.count("\n", 0, pos)
