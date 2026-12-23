"""The reference chunker (evidence 1.81 §2.2, CH-1) on F-STRUCT and against production.

The reference and production follow D4 0.85 §9.7.
"""

from __future__ import annotations

import dataclasses
import os
import pathlib
import random
import unittest
from unittest import mock

from tokenizers import Tokenizer

from upms import chunks, embedding

from . import fstruct
from . import reference_chunker as reference


def _tokenizer_path() -> pathlib.Path:
    if os.environ.get("UPMS_E5_DIR"):  # as the production suite names it
        return pathlib.Path(os.environ["UPMS_E5_DIR"], "tokenizer.json")
    for parent in pathlib.Path(__file__).resolve().parents:
        for root in (parent / ".dev", parent):
            path = root / "downloads/multilingual-e5-small-614241f/onnx/tokenizer.json"
            if path.exists():
                return path
    raise unittest.SkipTest("the pinned embedding tokenizer is not on this machine")


TOKENIZER = _tokenizer_path()
TOKENS = reference.Tokens(Tokenizer.from_file(str(TOKENIZER)))
TOKENS_2 = reference.BodyTokens(TOKENS._tokenizer)


def plain(chunks):
    return [(c.byte_start, c.byte_end, c.region, c.heading_path, c.spans)
            for c in chunks]


# ---------------------------------------------------------------- the corpus

SEED = 20261203
REVISIONS = 1200

EN = ("The plan holds. We met Dr. Smith at 3.14 p.m.! Why? See e.g. this; next "
      "time (maybe) we try \"it\". index rebuild query token memory").split()
ZH = ["今天", "我们", "开会", "计划", "检索", "。", "！", "？", "；", "，", "“好。”", "（是）"]
ODD = ["e\u0301", "\u0301", "👩\u200d👩\u200d👧", "👍🏽", "🇨🇳", "ＡＢＣ１２", "ﬃ", "㎏", "\u00a0",
       "\u3000", "\u2028", "\u0085", "\x01", "\x0b", "\x0c", "\x1f", "\ufeff", "\u200b",
       "ﷺ", "が", "ไทย", "`x`", "|", "\\|", "<b>", "<s>", "\t", "***", "#", "&amp;"]


def random_text(rng: random.Random) -> str:
    """One revision: malformed Markdown in English, Chinese or both."""
    mode = rng.choice(["en", "zh", "mix"])
    odd = rng.choice([0, 0, 0.05, 0.3])
    end = rng.choice(["\n", "\n", "\n", "\r\n", "\r"])
    scale = rng.choice([1, 1, 3, 12])

    def run(count):
        out = []
        for _ in range(count):
            if rng.random() < odd:
                out.append(rng.choice(ODD))
            elif mode == "en" or mode == "mix" and rng.random() < 0.5:
                out.append(rng.choice(EN) + " ")
            else:
                out.append(rng.choice(ZH))
        return "".join(out)

    def some():
        return run(rng.randint(1, 12 * scale))

    def pad():
        return " " * rng.choice([0, 0, 0, 0, 1, 2, 3, 4, 6]) if rng.random() < 0.6 else ""

    lines: list[str] = []
    for _ in range(rng.randint(0, rng.choice([3, 8, 20]))):
        kind = rng.randrange(13)
        if kind == 0:
            lines.append(pad() + "#" * rng.randint(1, 7) + rng.choice([" ", " ", "", "\t"])
                         + run(rng.randint(0, 3)) + rng.choice(["", "", " ##", "#"]))
        elif kind <= 3:
            lines += [some() for _ in range(rng.randint(1, 3))]
        elif kind <= 5:
            for _ in range(rng.randint(1, 8)):
                lines.append(pad() + rng.choice(["- ", "* ", "+ ", "1. ", "12) ", "-"]) + some())
        elif kind == 6:
            mark = rng.choice(["```", "~~~", "````", "``"])
            lead = pad()
            lines.append(lead + mark + rng.choice(["", "py", " sh `x`"]))
            for _ in range(rng.randint(0, 6 * scale)):
                lines.append(rng.choice(["", "    ", "# "]) + run(rng.randint(0, 8)))
            if rng.random() < 0.85:
                lines.append(lead + rng.choice([mark, mark, mark + "`", mark + " x"]))
        elif kind == 7:
            width = rng.randint(1, 3)
            for row in range(rng.randint(1, 5 * scale)):
                cell = "---" if row == 1 else None
                lines.append("|" + "|".join(cell or run(2) for _ in range(width)) + "|")
        elif kind == 8:
            lines.append(rng.choice(["a", "中", "한", "x1", "👍", "e\u0301"])
                         * rng.choice([10, 400, 1500]))
        elif kind == 9:
            lines.append(rng.choice(["===", "---", "> " + some(), "    " + some()]))
        elif kind == 10:
            lines.append(run(rng.choice([1, 60, 400])).replace(".", "").replace("。", "的"))
        else:
            lines += [rng.choice(["", " ", "\t"])] * rng.randint(1, 3)
        if rng.random() < 0.5:
            lines.append("")
    text = end.join(lines) + rng.choice(["", end, end * 3, "  "])
    return text if rng.random() < 0.98 else rng.choice(["", " ", "\n\n", "\t \u3000\n"])


def random_spans(text: str, rng: random.Random) -> list[tuple[int, int]]:
    """Disjoint spans covering the text, as byte ranges."""
    if not text:
        return []
    cuts = {0, len(text)} | {rng.randrange(len(text)) for _ in range(rng.randint(0, 4))}
    at = [len(text[:cut].encode("utf-8")) for cut in sorted(cuts)]
    return list(zip(at, at[1:]))


def corpus():
    rng = random.Random(SEED)
    for _ in range(REVISIONS):
        text = random_text(rng)
        yield text, random_spans(text, rng)


def violations(text, spans, version, chunks) -> list[str]:
    """CH-1's structural properties, checked without either chunker's help
    beyond the positions of heading lines and fences."""
    data = text.encode("utf-8")
    found = []
    covered = bytearray(len(data))
    last = 0
    for chunk in chunks:
        low, high = chunk.byte_start, chunk.byte_end
        if not low < high:
            found.append("an empty chunk")
        covered[low:high] = b"\1" * (high - low)
        try:
            piece = data[low:high].decode("utf-8")
        except UnicodeDecodeError:
            found.append("a chunk cut inside a scalar")
            continue
        if (TOKENS if version == 1 else TOKENS_2).count(piece) > 256:
            found.append("a chunk above 256 tokens")
        if version == 1 and not any(a <= low and high <= b for a, b in spans):
            found.append("a window crossing spans")
        if version == 2 and low < last and not chunk.window:
            found.append("an overlap outside last-resort windows")
        last = high
    if not all(covered):
        found.append("an uncovered byte")
    if version == 2:
        starts = {len(text[:start].encode("utf-8"))
                  for start, _, _ in reference.structure(text).regions}
        for chunk in chunks:
            if any(chunk.byte_start < s < chunk.byte_end for s in starts):
                found.append("a chunk crossing a heading line or a fence")
    return sorted(set(found))


class ReferenceOnCorpus(unittest.TestCase):
    def test_structural_properties(self):
        for number, (text, spans) in enumerate(corpus()):
            for version in (1, 2):
                chunks = reference.reference_chunks(text, version, TOKENS, spans)
                self.assertEqual(violations(text, spans, version, chunks), [],
                                 (number, version))


def built_document(rng: random.Random):
    """A text with the structure it was built from, so that no parser is needed:
    regions [(start, path)] and units that must stay whole [(start, end)]."""
    text, regions, units, open_headings = "", [], [], []

    def put(piece, whole=False):
        nonlocal text
        if whole and TOKENS.count(piece) <= 256:
            units.append((len(text), len(text) + len(piece)))
        text += piece

    for number in range(rng.randint(1, 5)):
        level, title = rng.randint(1, 4), f"Part {number}"
        open_headings = [h for h in open_headings if h[0] < level] + [(level, title)]
        path = tuple(title for _, title in open_headings)
        regions.append((len(text), path))
        if level <= 2 and rng.random() < 0.4:
            put(f"{title}\n{'=-'[level - 1] * 5}\n\n", True)
        else:
            put(f"{'#' * level} {title}\n\n", True)
        after_fence = False
        for _ in range(rng.randint(1, 5)):
            fence = rng.random() < 0.25
            if fence or after_fence:
                regions.append((len(text), path))
            after_fence = fence
            if fence:
                put("```\n# no\n" + "x = 1\n" * rng.randint(0, 120) + "```\n\n", True)
            elif rng.random() < 0.3:
                for _ in range(rng.randint(1, 6)):
                    put("- " + fstruct.sentence(rng.randint(2, 90)) + "\n", True)
                put("\n")
            else:
                before = len(text)
                for _ in range(rng.randint(1, 5)):
                    put(rng.choice([fstruct.sentence(rng.randint(2, 120)) + " ", "今天开会。", "“好；”"]), True)
                put("\n\n")
                if TOKENS.count(text[before:]) <= 256:
                    units.append((before, len(text)))
    return text, regions, units


class ReferenceOnBuiltDocuments(unittest.TestCase):
    def test_structure_known_by_construction(self):
        rng = random.Random(SEED)
        for number in range(400):
            text, regions, units = built_document(rng)
            at = [len(text[:i].encode("utf-8")) for i in range(len(text) + 1)]
            spans = random_spans(text, rng)
            found = reference.reference_chunks(text, 2, TOKENS, spans)
            starts = {c.byte_start for c in found}
            self.assertEqual(at[0], found[0].byte_start)
            self.assertEqual(at[-1], found[-1].byte_end)
            for index, (start, path) in enumerate(regions):
                end = regions[index + 1][0] if index + 1 < len(regions) else len(text)
                inside = [c for c in found if at[start] <= c.byte_start < at[end]]
                self.assertIn(at[start], starts, number)
                self.assertEqual({c.heading_path for c in inside}, {path}, number)
                self.assertEqual({c.region for c in inside}, {index}, number)
                self.assertEqual(inside[-1].byte_end, at[end], number)
            for start, end in units:
                self.assertFalse([c for c in found if at[start] < c.byte_start < at[end]], number)
            for chunk in found:
                self.assertEqual(chunk.spans, tuple(
                    n for n, (a, b) in enumerate(spans)
                    if max(a, chunk.byte_start) < min(b, chunk.byte_end)), number)


class FixedCases:
    """Expected chunks worked out by hand from D4 0.85 §9.7 with its Amendment 1, for
    the reference and for production."""

    def test_white_space_between_units_costs_nothing(self):
        """So it always belongs to the chunk before, or to the first (SC-CH-01)."""
        def cut(*pieces):
            data = "".join(pieces).encode("utf-8")
            return [data[c.byte_start:c.byte_end].decode("utf-8")
                    for c in self.chunks("".join(pieces), 2)]

        gap, more = "\u0085\n\n", "Next " + fstruct.words(100) + "\n"
        for lead, count in (("# ", 255), ("", 256), ("- ", 255)):  # a heading, a paragraph, an item
            full = lead + "one " * count + "\n"
            self.assertEqual(TOKENS_2.count(full), 256)
            for after in ((), (more,), (full,)):
                self.assertEqual(cut(full, gap, *after), [full + gap, *after])
            self.assertEqual(cut(gap, full, gap, more), [gap + full + gap, more])
        long = "one " * 300 + "\n"  # one sentence, cut into windows
        first, last = cut(long)
        self.assertEqual(cut(more, gap, long, gap, more), [more + gap, first, last + gap, more])
        self.assertEqual(cut(gap, long, gap), [gap + first, last + gap])
        # The tokenizer reads `<mask>` as one token and gives a line end before it another.
        for text in ("\n<mask> " + "one " * 254 + "\n=\n", "\n<mask> " + "one " * 255 + "\n"):
            self.assertEqual(TOKENS_2.count(text), 256)
            self.assertGreater(TOKENS.count(text), 256)
            self.assertEqual(cut(text), [text])
        text = "\x85\u0340\u0301x " + "one " * 100 + "Done. Next " + "one " * 149 + "\n"  # an accent after it
        self.assertEqual(TOKENS_2.count(text), 256)
        self.assertEqual(cut(text), [text])

    def test_lines_that_belong_to_no_block(self):
        """List markers and quotation markers alone on a line are a unit of their own."""
        def cut(*pieces):
            data = "".join(pieces).encode("utf-8")
            return [data[c.byte_start:c.byte_end].decode("utf-8")
                    for c in self.chunks("".join(pieces), 2)]

        full, half = "> " + "one " * 255 + "\n", "> " + "one " * 100 + "\n"
        self.assertEqual(TOKENS_2.count(full), 256)
        self.assertEqual(cut(full, ">\n", half), [full, ">\n" + half])
        self.assertEqual(cut(half, ">\n>\n", full), [half + ">\n>\n", full])
        self.assertEqual(cut(">\n", full, ">\n"), [">\n", full, ">\n"])
        self.assertEqual(cut("-\n", "  " + "one " * 256 + "\n", "\n  " + "two " * 256 + "\n"),
                         ["-\n", "  " + "one " * 256 + "\n\n", "  " + "two " * 256 + "\n"])
        self.assertEqual(cut(">\n" * 257), [">\n" * 200, ">\n" * 57])  # its lines, one token each

    def test_white_space_inside_a_line_a_heading_a_fence_and_a_window(self):
        one = "one " * 253 + "Done.\x85"
        self.assertEqual(TOKENS_2.count(one), 256)
        first, second = self.chunks(one + "\x85 " * 300 + "Next.\n", 2)
        self.assertEqual((first.byte_end, second.byte_end), (1918, 1925))
        found = self.chunks("\x85\n" + "one " * 254 + "\n===\n\nBody.\n", 2)
        self.assertEqual([c.byte_start for c in found], [0, 1025])
        found = self.chunks("```\n" + "one " * 256 + "\n\x85\n", 2)
        self.assertEqual([c.byte_start for c in found], [0, 4])
        found = self.chunks("```\n" + "one " * 300 + "\x85 " * 300 + "\n", 2)
        self.assertEqual([(c.byte_start, c.byte_end) for c in found], [(0, 4), (4, 1027), (899, 2105)])
        # A long line keeps its indentation: the window of 256 words begins with it.
        found = self.chunks("```\nx\n    " + "one " * 300 + "\n```\n", 2)
        self.assertEqual([(c.byte_start, c.byte_end) for c in found],
                         [(0, 6), (6, 1033), (905, 1211), (1211, 1215)])

    def test_lines_that_belong_to_no_block_around_white_space(self):
        """A paragraph of white space only (U+0085) does not divide them: 213 tokens."""
        text = "> " * 100 + "\n\x85\n" + "> " * 110 + "\n\n" + "one " * 100 + "\n"
        self.assertEqual([c.byte_end for c in self.chunks(text, 2)], [426, 827])

    def test_blank_lines_in_a_fence_are_no_units(self):
        found = self.chunks("```\n" + "one " * 256 + "\n\nx\n```\n", 2)
        self.assertEqual([c.byte_end for c in found], [4, 1030, 1036])

    def test_structure_is_read_from_the_text_as_written(self):
        """U+0085 is no space to Markdown, and it ends a sentence."""
        found = self.chunks("Lead\n#\x85H\nTail\n", 2)
        self.assertEqual([(c.byte_end, c.heading_path) for c in found], [(15, ())])
        found = self.chunks("one " * 130 + "\x85" + "one " * 130 + "\n", 2)
        self.assertEqual([(c.byte_start, c.byte_end) for c in found], [(0, 522), (522, 1043)])

    def ends(self, text):
        return [c.byte_end for c in self.chunks(text, 2)]

    def test_a_heading_keeps_its_line_of_white_space(self):
        found = self.chunks("Intro\r\n\r\n\u00a0\r\nName\r\n===\r\n", 2)
        self.assertEqual([(c.byte_start, c.byte_end) for c in found], [(0, 9), (9, 24)])

    def test_a_line_of_white_space_belongs_to_the_chunk_before(self):
        words = "one " * 150 + "\n"  # CommonMark counts the line to the paragraph or code after it
        for before in (words + "\n", "- " + words + "\n"):
            for after in ("\u00a0\n" + words, "    \u00a0\n    " + words):
                cut = len((before + after[:after.index("\n") + 1]).encode())
                self.assertEqual(self.ends(before + after)[0], cut)

    def test_a_sentence_of_white_space_belongs_to_the_chunk_before(self):
        text = "one " * 150 + "Done.\n\x85" + "one " * 150 + "Stop.\n"  # U+0085 ends a sentence
        self.assertEqual(self.ends(text), [608, 1214])
        self.assertEqual(reference.markdown.parse("").last, 0)

    def test_an_items_own_text_before_and_after_a_nested_item(self):
        text = "- " + "one " * 110 + "\n  - " + "one " * 100 + "\n\n  After " + "one " * 70 + "\n"
        self.assertEqual(self.ends(text), [443, 1138])

    def test_white_space_stays_in_its_region(self):
        heading = "\x85\n" + "one " * 254 + "\n===\n\n"  # 256 tokens; its first line is white space
        self.assertEqual(self.ends("Intro\n\n" + heading + "Body.\n"), [7, 1032, 1038])

    def test_definitions_alone_are_a_paragraph(self):
        text = '[r]: /url "' + "one " * 130 + "Stop. Next " + "one " * 130 + 'Stop."\n'
        for after in ("", "\n", "\n# Next\n"):
            self.assertEqual(self.ends(text + after)[:2], [537, 1069 + (after != "")])

    def test_where_an_item_and_a_lazy_paragraph_end(self):
        item = "> - " + "one " * 252 + "\n>\n"  # the marker line does not close the item
        self.assertEqual(self.ends(item + "> " + "one " * 20 + "\n"), [1015, 1098])
        lazy = "> " + "one " * 120 + "\n" + "one " * 100 + "\n\n"
        self.assertEqual(self.ends(lazy + "one " * 80 + "\n"), [885, 1206])

    def test_the_last_paragraph_needs_no_blank_line(self):
        found = self.chunks("one " * 129 + "Done. Next " + "one " * 130 + "Done.\n", 2)
        self.assertEqual([(c.byte_start, c.byte_end) for c in found], [(0, 522), (522, 1053)])

    def test_a_list_item_is_divided_into_its_blocks_before_sentences(self):
        found = self.chunks("- " + "one " * 104 + "Done. Next " + "two " * 103 + "Done.\n\n  Three "
                            + "one " * 100 + "Done.\n", 2)
        self.assertEqual([c.byte_end for c in found], [848, 1262])
        # With nested items: into these and the item's own text between them, here two paragraphs.
        found = self.chunks("- " + "one " * 109 + "\n\n  " + "one " * 109 + "\n  - " + "one " * 75 + "\n", 2)
        self.assertEqual([c.byte_end for c in found], [879, 1184])

    def test_a_text_of_white_space_only_is_one_chunk(self):
        for text in ("\n", " \x85\n\n", "\u3000"):
            self.assertEqual([(c.byte_start, c.byte_end) for c in self.chunks(text, 2)],
                             [(0, len(text.encode("utf-8")))])
        self.assertEqual(self.chunks("", 2), [])

    def test_white_space_before_the_first_heading_or_fence(self):
        for text in ("\n# H\n", "\n```\nx\n```\n"):
            self.assertEqual([(c.byte_start, c.byte_end) for c in self.chunks(text, 2)], [(0, len(text))])

    def test_a_tables_second_row_may_end_with_a_vertical_tab_or_form_feed(self):
        for end in ("", "\v", "\f"):
            text = f"| a | b |\n| --- | --- |{end}\nv | w\n---\n"
            found = self.chunks(text, 2)
            self.assertEqual([(c.byte_end, c.heading_path) for c in found], [(len(text), ())])

    def test_a_pipe_alone_is_no_row_of_a_table(self):
        found = self.chunks("|\n|---|\nTitle\n===\n", 2)
        self.assertEqual([(c.byte_end, c.heading_path) for c in found], [(18, ("| |---| Title",))])
        found = self.chunks("| a |\n| --- |\n|\nTitle\n===\n", 2)
        self.assertEqual([(c.byte_end, c.heading_path) for c in found], [(14, ()), (26, ("| Title",))])

    def test_a_link_destination_ends_with_its_line(self):
        found = self.chunks("[foo]: <a\\\nb>\nTitle\n===\n", 2)
        self.assertEqual([(c.byte_end, c.heading_path) for c in found], [(24, ("[foo]: <a\\ b> Title",))])
        found = self.chunks("[foo]: <a\\>b>\nTitle\n===\n", 2)
        self.assertEqual([(c.byte_end, c.heading_path) for c in found], [(14, ()), (24, ("Title",))])

    def test_the_count_at_the_target_and_the_maximum(self):
        def starts(text):
            return [c.byte_start for c in self.chunks(text, 2)]

        gap = "\x85\n\n"
        region = "# " + "one " * 98 + "\n" + "two " * 157 + "\n\n"
        self.assertEqual(TOKENS_2.count(region + gap), 256)
        self.assertEqual(starts(region + gap), [0])
        more = "\n\nNext " + "three " * 100 + "\n"
        text = "one " * 100 + "\n\n" + "two " * 100
        self.assertEqual(TOKENS_2.count(text), 200)  # the target exactly
        self.assertEqual(starts(text + more), [0, 804])
        text = "one " * 98 + "\n\n" + gap + "two " * 101  # 199, and 2 for the gap between them
        self.assertEqual(TOKENS_2.count(text), 201)
        self.assertEqual(starts(text + more), [0, 398, 804])

    def test_where_code_and_html_end(self):
        """The marker line after indented code is not in it; an HTML block's last line is."""
        code = ">     " + "one " * 125 + "\n>     " + "two " * 129 + "\n"
        self.assertEqual(TOKENS_2.count(code), 256)
        self.assertEqual([c.byte_start for c in self.chunks(code + ">\n> Next.\n", 2)], [0, len(code)])
        html = "<script>\n" + "one " * 249 + "\n</script>\n"
        self.assertEqual([c.byte_start for c in self.chunks(html + "Next. " + "two " * 20 + "\n", 2)],
                         [0, len(html)])
        html = "> <!-- " + "one " * 135 + "\n> " + "one " * 75 + "\n\n"  # it ends with its quotation
        self.assertEqual([c.byte_start for c in self.chunks(html + "one " * 90 + "\n", 2)], [0, len(html)])
        text = "one " * 100 + "\n\n<script>\n" + "one " * 149 + "\n" + "one " * 75 + "\n"  # or with the text
        self.assertEqual([c.byte_end for c in self.chunks(text, 2)], [402, 1309])

    def test_deep_nesting(self):
        for marker in ("> ", "- "):
            found = self.chunks(marker * 1100 + "# H\n", 2)
            self.assertEqual((found[0].byte_end, found[-1].byte_end), (511, 2204))

    def test_heading_path_of_a_window_of_white_space(self):
        text = "# A\n\n\u00a0\nB\n===\n"
        found = self.chunks(text, 1, [(0, 4), (4, 8), (8, 14)])
        self.assertEqual([c.heading_path for c in found], [("A",), (), ("\u00a0 B",)])
        found = self.chunks("# A\n\n# B\n", 1, [(0, 4), (4, 5), (5, 9)])
        self.assertEqual([c.heading_path for c in found], [("A",), ("A",), ("B",)])


class ReferenceOnFStruct(FixedCases, unittest.TestCase):
    maxDiff = None

    @staticmethod
    def chunks(text, version, spans=None):
        return reference.reference_chunks(text, version, TOKENS, spans)

    def test_expected_chunks(self):
        for fixture in fstruct.FIXTURES:
            for version, expected in ((1, fixture.v1), (2, fixture.v2)):
                with self.subTest(fixture.name, version=version):
                    got = reference.reference_chunks(
                        fixture.text, version, TOKENS, fixture.spans)
                    self.assertEqual(plain(got), plain(expected))


    def test_definition_label_holds_999_characters(self):
        """A longer label defines nothing, so its line belongs to the heading (F-078-02)."""
        for label, headings in (("\\!" * 499 + "x", ["Heading"]), ("\\!" * 500, [None])):
            text = f"[{label}]: foo\nHeading\n---\n"
            found = reference.structure(text)
            self.assertEqual([title for _, _, title in found.headings],
                             [title or f"[{label}]: foo Heading" for title in headings])
            self.assertEqual(len(found.regions), 2 if headings[0] else 1)

    def test_structure_found_by_the_review_of_the_product(self):
        """Errors of this reference that the review of the product's chunker found (23 December 2026)."""
        def headings(text):
            return [(start, title) for start, _, title in reference.structure(text).headings]

        for tag in ("pre", "script", "style", "TEXTAREA"):  # HTML condition 7 excludes them for an open tag
            self.assertEqual(headings(f"<{tag}/>\n# Title\n"), [(len(tag) + 4, "Title")])
            self.assertEqual(headings(f"<{tag}/>\nTitle\n===\n"), [(0, f"<{tag}/> Title")])
            self.assertEqual(headings(f"</{tag}>\nTitle\n===\n"), [])  # but not for a closing tag
        self.assertEqual(headings("<prefix/>\nTitle\n===\n"), [])
        self.assertEqual(headings("# a\0b\ufffd\n"), [(0, "a\0b\ufffd")])  # source text, as written
        # A heading's first line of Unicode white space belongs to the heading, not to the region before.
        for before in ("", "```\nx\n```\n"):
            text = before + "\u00a0\nTitle\n===\n"
            found = reference.structure(text)
            self.assertEqual([start for start, _, _ in found.headings], [len(before)])
            self.assertEqual([start for start, _, _ in found.regions], sorted({0, len(before)}))

    def test_nested_item_below_a_bare_marker_stays_whole(self):
        nested = "  - " + fstruct.words(250) + "\n"
        text = "-\n" + nested + "  - " + fstruct.words(100) + "\n"
        found = reference.reference_chunks(text, 2, TOKENS)
        self.assertEqual([(c.byte_start, c.byte_end) for c in found],
                         [(0, 2), (2, 2 + len(nested)), (2 + len(nested), len(text))])


# --------------------------------------------------------------- production

def production(text, version, spans=None):
    """Production's chunks in the reference's form."""
    size = len(text.encode("utf-8"))
    spans = [(0, size)] if spans is None else spans
    numbered = [(number, a, b) for number, (a, b) in enumerate(spans)]
    found = list(chunks.split(TOKENS, text.encode("utf-8"), numbered,
                              embedding.VERSIONS[version]))
    data = text.encode("utf-8")
    result = []
    for number, chunk in enumerate(found):
        # Production marks no windows. An overlap is admissible only between
        # chunks that are together above the maximum.
        before = found[number - 1] if number else None
        window = version == 1 or bool(
            before and chunk.start < before.end
            and TOKENS_2.count(data[before.start:chunk.end].decode("utf-8")) > 256)
        result.append(reference.Chunk(
            chunk.start, chunk.end, chunk.region if version == 2 else None,
            tuple(h.text for h in chunk.headings),
            tuple(span[0] for span in chunk.spans), window))
    return result


def fstruct_disagreements() -> list[tuple]:
    found = []
    for fixture in fstruct.FIXTURES:
        for version, expected in ((1, fixture.v1), (2, fixture.v2)):
            got = plain(production(fixture.text, version, fixture.spans))
            if got != plain(expected):
                found.append((fixture.name, version, got))
    return found


class ProductionOnFStruct(FixedCases, unittest.TestCase):
    maxDiff = None

    @staticmethod
    def chunks(text, version, spans=None):
        return production(text, version, spans)

    @classmethod
    def setUpClass(cls):
        cls.unchanged = fstruct_disagreements()

    def test_expected_chunks(self):
        self.assertEqual(self.unchanged, [])

    def test_ch1_mutants_are_caught(self):
        """Each of CH-1's named mutants, patched in memory, changes the comparison."""
        two = embedding.VERSIONS[2]
        structure, pack = chunks._structure, chunks._pack

        def without_headings(text):
            regions, headings = structure(text)
            joined = [chunks.Region(0, len(text))] if text else []
            return (joined if not any(r.fence for r in regions) else regions), headings

        def without_trailing_run(tokenizer, text, version, region):
            for start, end in pack(tokenizer, text, version, region):
                yield start, start + len(text[start:end].rstrip())

        mutants = {
            "fixed windows under version 2": mock.patch.dict(
                embedding.VERSIONS, {2: dataclasses.replace(two, chunker="span_windows")}),
            "a chunk crossing a heading": mock.patch.object(
                chunks, "_structure", without_headings),
            "a trailing run left out": mock.patch.object(
                chunks, "_pack", without_trailing_run),
            "a last-resort window without overlap": mock.patch.dict(
                embedding.VERSIONS, {2: dataclasses.replace(two, overlap=0)}),
        }
        for name, mutant in mutants.items():
            with self.subTest(name), mutant:
                more = [item for item in fstruct_disagreements() if item not in self.unchanged]
                self.assertTrue(more)


class ProductionOnCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.disagree, cls.unstable = [], []
        for number, (text, spans) in enumerate(corpus()):
            for version in (1, 2):
                got = plain(production(text, version, spans))
                if got != plain(production(text, version, spans)):
                    cls.unstable.append((number, version))
                if got != plain(reference.reference_chunks(text, version, TOKENS, spans)):
                    cls.disagree.append((number, version))

    def test_determinism(self):
        self.assertEqual(self.unstable, [])

    def test_agrees_with_the_reference(self):
        self.assertEqual(self.disagree, [])


if __name__ == "__main__":
    unittest.main()
