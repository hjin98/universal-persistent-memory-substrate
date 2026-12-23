"""Source-level witnesses based on CommonMark 0.31.2 and GFM 0.29."""
import os
from pathlib import Path
import random
import unittest

from tokenizers import Tokenizer

from upms import chunks, embedding, reads
from upms.chunk_markdown import parse


class E5Tokens:
    def __init__(self):
        self.tokenizer = Tokenizer.from_file(str(Path(os.environ["UPMS_E5_DIR"]) / "tokenizer.json"))

    def count(self, text):
        return len(self.tokenizer.encode(text, add_special_tokens=False).ids)

    def offsets(self, text):
        return self.tokenizer.encode(text, add_special_tokens=False).offsets


@unittest.skipUnless(os.environ.get("UPMS_E5_DIR"), "requires the pinned local E5 tokenizer")
class ChunkStructure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tokens = E5Tokens()

    def split(self, text, version=2):
        raw = text.encode()
        return list(chunks.split(self.tokens, raw, [(0, 0, len(raw))], embedding.VERSIONS[version]))

    def assert_chunks(self, parts, paths=None):
        raw = "".join(parts).encode()
        result = self.split(raw.decode())
        self.assertEqual([raw[c.start:c.end].decode() for c in result], parts)
        if paths is not None:
            self.assertEqual([tuple(h.text for h in c.headings) for c in result], paths)

    def test_container_fences_and_lazy_paragraph(self):
        first = "> > - Intro\nlazy continuation\n> >\n"
        fenced = "> >   ```text\n> >   # Hidden quote\n> >   ```\n"
        second = "> >   tail\n\n- item\n"
        listed = "  ~~~\n  # Hidden list\n  ~~~\n\n"
        last = "# Visible\n"
        self.assert_chunks([first, fenced, second, listed, last], [(), (), (), (), ("Visible",)])
        self.assert_chunks(["> - Title\nlazy line\n>   ===\n"],
                           [("Title lazy line",)])
        # A missing container marker can continue prose, but closes a code fence.
        self.assert_chunks(["> ```\n> inside\n", "outside\n", "# Real\n"])

    def test_tabs_indented_code_and_full_setext_source_in_both_versions(self):
        # CommonMark tabs advance to columns divisible by four, relative to the
        # original line even inside containers.
        for nl in ("\r", "\n", "\r\n"):
            code = nl.join(("\t# Hidden", " \t~~~", "\tEnd", ""))
            heading = nl.join(("> - *One* \\# &amp;", ">   Two", ">   ===", ">   Body", ""))
            following = nl.join(("# Later", ""))
            blank = nl
            with self.subTest(line_end=repr(nl)):
                self.assert_chunks([code + blank, heading, following],
                                   [(), ("*One* \\# &amp; Two",), ("Later",)])
                split_at = len((code + blank).encode())
                raw = (code + blank + heading + following).encode()
                end_heading = split_at + len(heading.encode())
                spans = [(0, 0, split_at), (1, split_at, end_heading), (2, end_heading, len(raw))]
                v1 = list(chunks.split(self.tokens, raw, spans, embedding.VERSIONS[1]))
                self.assertEqual([tuple(h.text for h in c.headings) for c in v1],
                                 [(), ("*One* \\# &amp; Two",), ("Later",)])
                self.assertEqual(reads._section(raw, end_heading - len(nl.encode()) - 4, end_heading),
                                 (split_at, end_heading))

    def test_html_openers_and_termination(self):
        for opening, closing in (("<script>", "</style>"),
                                 ("<!--", "-->"), ("<?work", "?>"),
                                 ("<!doctype", ">"), ("<![CDATA[", "]]>")):
            hidden = f"{opening}\n\n# Hidden\n{closing} trailing text\n"
            with self.subTest(opening=opening):
                self.assert_chunks([hidden, "# Visible\n"], [(), ("Visible",)])
        for opening in ("<div incomplete", "<a href='a value'>"):
            self.assert_chunks([f"{opening}\n# Hidden\n\n", "# Visible\n"],
                               [(), ("Visible",)])
        self.assert_chunks(["A paragraph.\n<a href='x'>\n", "# Visible\n"],
                           [(), ("Visible",)])
        self.assert_chunks(["> <div>\n> # Hidden\n", "# Visible\n"], [(), ("Visible",)])
        self.assert_chunks(["</script>\n# Hidden\n\n", "# Visible\n"], [(), ("Visible",)])
        self.assert_chunks(["<script/>\n", "# Visible\n"], [(), ("Visible",)])

    def test_link_reference_definitions_take_only_complete_leading_lines(self):
        prefix = '[name]:\n  /url(a(b))\n  "title on\n  two lines"\n'
        heading = "Title line\nAnother line\n---\n"
        self.assert_chunks([prefix, heading], [(), ("Title line Another line",)])
        invalid = "[name]: /url(unclosed\n"
        self.assert_chunks([invalid + heading], [("[name]: /url(unclosed Title line Another line",)])
        self.assert_chunks(["[ref]: <>\n", "# Visible\n"], [(), ("Visible",)])

    def test_link_definition_label_limit_counts_escaped_source_characters(self):
        # CommonMark counts the characters between the brackets, including
        # the backslashes, when applying the 999-character limit.
        good = r"\]" * 499 + "x"
        long = "[" + good + "x]: /url\n"
        good = "[" + good + "]: /url\n"
        _, headings = parse(good + "Title\n===\n")
        self.assertEqual([(h.start, h.label) for h in headings], [(len(good), "Title")])
        _, headings = parse(long + "Title\n===\n")
        self.assertEqual([(h.start, h.label) for h in headings], [(0, long.rstrip("\n") + " Title")])

    def test_one_column_table_escaped_pipes_rows_and_block_precedence(self):
        header = "Status \\| description\n| :---: |\n"
        rows = ["Done. Next. " * 18 + f"{n}\n" for n in range(6)]
        end = "# After\n"
        text = header + "".join(rows) + end
        roots, hard = parse(text)
        self.assertEqual([(b.kind, b.start, b.end) for b in roots],
                         [("table", 0, len(text) - len(end)), ("heading", len(text) - len(end), len(text))])
        boundaries = [0, len(header)]
        for row in rows:
            boundaries.append(boundaries[-1] + len(row))
        allowed = set(boundaries + [len(text)])
        pieces = self.split(text)
        self.assertTrue(all(c.start in allowed and c.end in allowed for c in pieces))
        self.assertEqual("".join(text[c.start:c.end] for c in pieces), text)
        blocks, _ = parse("a | b\n- | -\n    # Item heading\n")
        self.assertEqual([b.kind for b in blocks], ["paragraph", "item"])
        self.assertEqual(blocks[-1].children[-1].kind, "heading")
        self.assertEqual([b.kind for b in hard], ["heading"])

    def test_fitting_setext_header_is_atomic_even_inside_a_list(self):
        first = "- " + "run " * 108 + "\n"
        heading = first + "  " + "plan " * 108 + "\n  ===\n"
        trailing = ("  " + "body " * 75 + "\n\n") * 3
        pieces = self.split(heading + trailing)
        self.assertTrue(all(a.start == 0 or a.start >= len(heading) for a in pieces))
        self.assertLessEqual(self.tokens.count((heading + trailing)[:pieces[0].end]), 256)
        self.assertGreaterEqual(pieces[0].end, len(heading))

    def test_nested_runs_and_fitting_items_stay_whole(self):
        outer1 = "- " + "outer " * 100 + "\n"
        nested = "  - " + "inner " * 120 + "\n\n"
        outer2 = "  " + "again " * 60 + "\n"
        self.assert_chunks([outer1, nested + outer2])
        fitting = "- " + "go " * 31 + "\n  - " + "now " * 180 + "\n"
        self.assert_chunks([fitting, outer1])

    def test_whitespace_lines_and_shortened_windows_in_both_versions(self):
        self.assert_chunks(["\u2003\r\n# Name\r\n", "```\r\nx\r\n```\r\n\u00a0\r\n", "  body"],
                           [("Name",), ("Name",), ("Name",)])
        for version in (1, 2):
            raw = ("x1中" * 173).encode()
            self.assertEqual([(c.start, c.end) for c in self.split(raw.decode(), version)],
                             [(0, 426), (372, 797), (745, 865)])
            self.assertEqual([(c.start, c.end) for c in self.split("   " + "㌕" * 300, version)],
                             [(0, 258), (225, 480), (447, 702), (669, 903)])

    def test_indented_code_splits_only_between_complete_lines(self):
        lines = ["    " + "Done. Next. " * 20 + f"{n}\n" for n in range(6)]
        text = "".join(lines)
        ends = {len("".join(lines[:n])) for n in range(7)}
        pieces = self.split(text)
        self.assertGreater(len(pieces), 1)
        self.assertTrue(all(c.start in ends and c.end in ends for c in pieces))

    def test_tailored_sentence_run_closers_and_line_end(self):
        first = "甲！？；”\u0301”  \r\n"
        self.assertEqual(chunks._sentences(first + "乙。"), [len(first)])

    def test_maximum_and_heading_integrity_at_unicode_blank_conflict(self):
        # SC-CH-01: the heading fits exactly, but owns a gap that takes it over.
        heading = "# " + "one " * 254 + "\n"
        gap = "\x85\n"
        self.assertEqual(self.tokens.count(heading), 256)
        self.assertEqual(self.tokens.count(heading + gap), 258)
        self.assert_chunks([heading, gap + "Body.\n"], [("one " * 253 + "one",)] * 2)

    def test_line_count_reuse_equals_standalone_pinned_counts(self):
        rng = random.Random(431)
        atoms = ["a", "<s>", "</s>", "<mask>", "㌕", "👩\u200d👧", "\u0301", "\x01",
                 "\0", "\u200b", "\u2028", "a\u00a0", "  ", "\t"]
        text = "".join("".join(rng.choices(atoms, k=60)) + rng.choice(("\n", "\r", "\r\n"))
                       for _ in range(120))
        text += "<s>" + "x1" * 100
        count = chunks._Counts(self.tokens, text, chunks.Region(0, len(text)))
        for _ in range(50):
            a = rng.randrange(len(text) // 3)
            b = rng.randrange(2 * len(text) // 3, len(text) + 1)
            self.assertEqual(count(a, b), self.tokens.count(text[a:b]), (a, b))

    def test_regions_inside_one_item_seek_past_unrelated_siblings(self):
        from upms.chunk_markdown import Block

        class IndexedBlocks(list):
            reads = 0

            def __getitem__(self, index):
                self.reads += 1
                return super().__getitem__(index)

            def __iter__(self):
                self.fail("the selection must use the ordered ends and starts")

            def fail(self, reason):
                raise AssertionError(reason)

        blocks = IndexedBlocks(Block("paragraph", i, i + 1) for i in range(4096))
        self.assertEqual([b.start for b in chunks._inside(blocks, 4092, 4094)], [4092, 4093])
        self.assertLess(blocks.reads, 40)

    def test_deep_markers_cover_every_byte_without_recursion(self):
        for version in (1, 2):
            for text in (">" * 6000 + " # Title\n",
                         "- " * 6000 + "leaf\n",
                         ("* " * 6000) + "x *\n",
                         "    " + "㌕" * 12000):
                with self.subTest(version=version, size=len(text)):
                    pieces = self.split(text, version)
                    edge = 0
                    for chunk in pieces:
                        self.assertLessEqual(chunk.start, edge)
                        self.assertGreater(chunk.end, chunk.start)
                        edge = max(edge, chunk.end)
                    self.assertEqual(edge, len(text.encode()))
