"""Source-level witnesses based on CommonMark 0.31.2 and GFM 0.29."""
from dataclasses import replace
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

    def assert_chunks(self, parts, paths=None, *, maximum=None):
        raw = "".join(parts).encode()
        version = embedding.VERSIONS[2]
        if maximum is not None:
            version = replace(version, maximum=maximum, target=maximum * 3 // 4, overlap=1)
        result = list(chunks.split(self.tokens, raw, [(0, 0, len(raw))], version))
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

    def test_seeded_small_maxima_and_default_keep_source_units(self):
        rng = random.Random(12607)
        maxima = [*range(5, 41), 256]
        for maximum in maxima:
            version = replace(embedding.VERSIONS[2], maximum=maximum,
                              target=min(200, maximum * 3 // 4), overlap=min(32, maximum // 4))
            for trial in range(4):
                word = rng.choice(("one ", "two ", "new "))
                nl = rng.choice(("\n", "\r\n"))
                gap = rng.choice(("\u3000", "\u00a0", " "))
                long = word * (maximum + rng.randint(6, 30))
                short = word * rng.randint(1, maximum - 4)
                heading = "- ## Step" + nl
                item = heading + "  " + short + nl
                next_heading = "  ## Next" + nl
                first = word * (maximum - 2) + nl
                second = word * (maximum - 2) + nl
                cases = [
                    (("- # " + long + nl, next_heading, "  text" + nl), (), (1,)),
                    ((first, nl + gap + nl + nl, second), (0, 2), ()),
                    ((item, nl, "After " + long + nl), (0,), ()),
                    ((nl, "- - " + long + nl), (), ()),
                    (("- > - " + long + nl, nl), (), ()),
                    ((heading, "  " + long + nl), (), (0,)),
                    ((nl + gap + nl, gap + nl), (), ()),
                    (("> # " + short + nl, ">" + nl, "> " + long + nl), (), (0,)),
                    (("-" + nl, "  " + short + nl, ">" + nl, "> " + long + nl), (1,), ()),
                    ((">" + nl, gap + nl, ">" + nl, "# After" + nl, long + nl), (), (3,)),
                ]
                for case, (parts, units, headings) in enumerate(cases):
                    raw = "".join(parts).encode()
                    bounds = [0]
                    for part in parts:
                        bounds.append(bounds[-1] + len(part.encode()))
                    with self.subTest(maximum=maximum, trial=trial, case=case):
                        result = list(chunks.split(self.tokens, raw, [(0, 0, len(raw))], version))
                        prior_start, edge = -1, 0
                        cuts = set()
                        for number, chunk in enumerate(result):
                            self.assertEqual(chunk.number, number)
                            self.assertLess(chunk.start, chunk.end, "empty chunk")
                            self.assertLess(prior_start, chunk.start)
                            self.assertLessEqual(chunk.start, edge)
                            self.assertLess(edge, chunk.end)
                            part = raw[chunk.start:chunk.end].decode()
                            self.assertTrue(part.strip() or raw.decode().isspace(), "white-space chunk")
                            self.assertLessEqual(self.tokens.count(part.strip()), maximum)
                            cuts.update((chunk.start, chunk.end))
                            prior_start, edge = chunk.start, chunk.end
                        self.assertEqual(edge, len(raw))
                        for i in units + headings:
                            if self.tokens.count(parts[i].strip()) <= maximum:
                                self.assertFalse(any(bounds[i] < cut < bounds[i + 1] for cut in cuts),
                                                 "split fitting heading or unit")

    def test_gap_follows_previous_unit_at_the_maximum(self):
        first = "one " * 220 + "\n\n"
        second = "two " * 220 + "\n"
        long_sentence = "one " * 300 + "!\n\n"
        for blank in ("\u00a0", "\u3000"):
            gap = blank + "\n\n"
            self.assert_chunks([first + gap, second])
            self.assert_chunks([first + gap, "After.\n\n", second])
            self.assert_chunks(["# " + first + gap, second])
            result = self.split(long_sentence + gap + second)
            self.assertGreaterEqual(len(result), 3)
            self.assertEqual(result[-2].end, len((long_sentence + gap).encode()))
            self.assertEqual(result[-1].start, result[-2].end)
        full = "one " * 255 + "\n"
        gap = "\x85\n\n"
        self.assertEqual(self.tokens.count(full), 256)
        self.assertGreater(self.tokens.count(full + gap), 256)
        self.assert_chunks([full + gap, second])
        sentence = "one " * 254 + "!\n"
        self.assertEqual(self.tokens.count(sentence), 256)
        self.assert_chunks([first.replace("\n\n", "!\n"), sentence + gap, second])

    def test_trailing_gap_with_no_possible_nonwhite_chunk_sc_ch_01(self):
        heading = "# " + "one " * 254 + "\n"
        gap = "\x85\n\n"
        self.assertEqual(self.tokens.count(heading), 256)
        self.assertEqual(self.tokens.count(heading + gap), 258)
        self.assert_chunks([heading + gap])

    def test_two_full_neighbors_leave_no_whitespace_chunk(self):
        first = "one " * 255 + "\n\n\x85\n\n"
        last = "two " * 255 + "\n"
        self.assertGreater(self.tokens.count(first), 256)
        self.assert_chunks([first, last])
        self.assert_chunks(["\u00a0\r\n\x85\n \t"])
        self.assertEqual(self.split(""), [])

    def test_uncovered_marker_lines_do_not_split_a_fitting_heading(self):
        for words, markers in ((131, 1), (128, 4)):
            heading = "> " + "one " * 120 + "\n> " + "one " * words + "\n> ---\n"
            self.assert_chunks([heading, ">\n" * markers + "> text here\n"])
        self.assert_chunks(["> # " + "One two three. " * 63 + "a\n", ">\n> body\n"])

    def test_uncovered_marker_after_nested_list_is_its_own_unit(self):
        self.assert_chunks(["- " + "lead " * 100 + "\n", "  - " + "one " * 210 + "\n",
                            ">\n", "> " + "two " * 230 + "\n"])

    def test_bare_list_marker_does_not_split_a_fitting_paragraph(self):
        paragraph = "  " + "one " * 126 + "end.\n  Then " + "one " * 126 + "\n\n"
        self.assert_chunks(["-\n", paragraph, "  " + "two " * 100 + "\n"])
        only_child = "  " + "one " * 127 + "end.\n  Then " + "one " * 126 + "\n"
        self.assertEqual(self.tokens.count(only_child.strip()), 256)
        self.assert_chunks(["-\n", only_child])

    def test_region_clips_its_list_item_start_before_descending(self):
        text = "-\n  # " + "one " * 300 + "\n  text\n"
        self.assertEqual([(c.start, c.end, c.region) for c in self.split(text)],
                         [(0, 2, 0), (2, 1025, 1), (897, 1207, 1), (1207, 1214, 1)])

    def test_nested_item_with_different_start_keeps_its_fitting_range(self):
        self.assert_chunks(["-\n", "  - one one\n\n    two two\n"], maximum=5)

    def test_list_item_with_a_single_table_splits_between_rows(self):
        header = "- | Term |\n  | --- |\n"
        rows = ["  | " + "Done. Next. " * 20 + "|\n"] * 5
        raw = (header + "".join(rows)).encode()
        ends = {len(header) + n * len(rows[0]) for n in range(6)}
        found = self.split(raw.decode())
        self.assertGreater(len(found), 1)
        self.assertTrue(all(c.end in ends for c in found))

    def test_own_text_after_last_nested_item_is_kept_whole(self):
        self.assert_chunks(["- lead\n", "  - " + "one " * 210 + "\n\n",
                            "  " + "first " * 108 + "\n\n  " + "second " * 108 + "\n"])
        paragraph = "  " + "first " * 116 + "\n  " + "second " * 116 + "\n\n"
        self.assert_chunks(["- lead\n", "  - " + "one " * 210 + "\n\n",
                            paragraph, "  " + "third " * 108 + "\n"])

    def test_run_ranges_leave_blank_lines_out_except_heading_and_fence_source(self):
        from upms.chunk_markdown import Block

        text = "\u00a0\n  Name\n\u00a0\n"
        for kind, expected in (("paragraph", (2, 9)), ("heading", (0, 11)), ("fence", (0, 11))):
            with self.subTest(kind=kind):
                unit = Block(kind, 0, len(text))
                self.assertEqual([(a, b) for a, b, _ in chunks._runs(
                    text, 0, len(text), [(0, len(text), unit)])], [expected])

    def test_whitespace_window_uses_its_own_section(self):
        parts = ["# A\n\nx\n\n", "\x85\n\n", "# B\ny\n"]
        raw = "".join(parts).encode()
        ends = [0, len(parts[0].encode()), len("".join(parts[:2]).encode()), len(raw)]
        spans = [(i, a, b) for i, (a, b) in enumerate(zip(ends, ends[1:]))]
        window = list(chunks.split(self.tokens, raw, spans, embedding.SERVED))[1]
        self.assertEqual([heading.text for heading in window.headings], ["A"])
        self.assertEqual(reads._section(raw, window.start, window.end), (0, ends[2]))

    def test_lone_pipes_are_neither_table_headers_nor_rows(self):
        self.assert_chunks(["|\n|---|\nTitle\n===\n"], [("| |---| Title",)])
        for tail in ("", "\v", "\f"):
            self.assert_chunks(["| a |\n| --- |\n", "|" + tail + "\nTitle\n===\n"],
                               [(), ("|" + tail + " Title",)])

    def test_table_delimiter_accepts_gfm_vertical_tab_and_form_feed(self):
        for space in ("\v", "\f"):
            text = "| a | b |\n| --- | --- |" + space + "\nv | w\n---\n"
            self.assert_chunks([text], [()])
            blocks, _ = parse(text)
            self.assertEqual([(b.kind, b.start, b.end) for b in blocks],
                             [("table", 0, len(text) - 4), ("thematic", len(text) - 4, len(text))])

    def test_pipe_only_delimiter_leaves_the_setext_heading(self):
        self.assert_chunks(["|\n|\nTitle\n===\n"], [("| | Title",)])

    def test_table_vertical_tab_in_delimiter_or_header(self):
        for text in ("a | b\n\v- | -\n", "a\n-\v\n", "\v| a |\n|-|-|\n"):
            with self.subTest(text=text):
                # VT trims within a cell. A pipe after VT is still a cell
                # separator, so the last example has two columns.
                blocks, _ = parse(text)
                self.assertEqual([(b.kind, b.start, b.end) for b in blocks], [("table", 0, len(text))])

    def test_blank_line_before_marker_run_stays_with_preceding_chunk(self):
        # The 250-word paragraphs fit separately but cannot take the markers
        # at the 200-token packing target. The first two LF end the first chunk.
        self.assert_chunks(["one " * 250 + "\n\n", ">\n", "> " + "two " * 250 + "\n"])

    def test_header_keeps_the_full_48_token_budget(self):
        heading = lambda text: chunks.Heading(1, text, 0, 0)
        path = [heading("Root"), heading("one " * 42 + "x")]
        full = "cli | Root > " + "one " * 42 + "x"
        self.assertEqual(self.tokens.count(full), 48)
        self.assertEqual(embedding.make_header(self.tokens, "cli", path, 48), full)
        # The channel and separator use three tokens. A trailing space uses
        # one more. The first fitting suffix starts at the space before word 2.
        path = [heading("one " * 45)]
        suffix = "cli |  " + "one " * 44
        self.assertEqual(self.tokens.count(suffix), 48)
        self.assertEqual(embedding.make_header(self.tokens, "cli", path, 48), suffix)

    def test_blank_lines_before_paragraph_and_inside_heading_are_owned(self):
        first = "one " * 220 + "\n\n"
        second = "two " * 220 + "\n"
        self.assert_chunks([first + "\u00a0\n", second])
        self.assert_chunks([first, "\u00a0\nTitle\n===\n"], [(), ("\u00a0 Title",)])

    def test_definitions_alone_make_one_fitting_paragraph(self):
        definitions = "[a]: /one\n[b]: /two\n"
        first = "one " * 220 + "\n\n"
        self.assert_chunks([first, definitions + "\n", "two " * 220 + "\n"])
        blocks, _ = parse(definitions)
        self.assertEqual([(b.kind, b.start, b.end) for b in blocks], [("paragraph", 0, len(definitions))])

    def test_body_windows_attach_outer_whitespace_to_first_and_last(self):
        text = "\x85\n   " + "㌕" * 300 + " \x85\n"
        expected = [(0, 261), (228, 483), (450, 705), (672, 910)]
        self.assertEqual([(c.start, c.end) for c in self.split(text)], expected)
        self.assertEqual(list(chunks.byte_windows(self.tokens, text.encode(), embedding.VERSIONS[2])), expected)
        self.assertEqual([(c.start, c.end) for c in self.split("one " * 256 + "\n")], [(0, 1025)])

    def test_indented_code_windows_recount_the_body(self):
        # The first token of each three-token repeat begins at byte 0, then
        # the combining-mark token at 3 and NEL at 6. Each repeat is 8 bytes.
        # Starts are token ordinals 0, 224, 448 and 672. Ends are 256, 480,
        # 704 and end of text. The second raw slice counts 257, its body 254.
        # Include the four indentation bytes at the first start, and the
        # final NEL and LF at the last end.
        text = "    " + "one \u0301\x85" * 300 + "\n"
        self.assertEqual([(c.start, c.end) for c in self.split(text)],
                         [(0, 687), (602, 1284), (1199, 1882), (1796, 2405)])

    def test_a_fitting_item_that_begins_with_a_heading_stays_whole(self):
        item = "- ## Step\n  " + "one " * 230 + "\n\n"
        self.assert_chunks([item, "After " + "two " * 100])

    def test_no_empty_run_after_a_heading_in_a_continuing_item(self):
        text = "- # " + "one " * 300 + "\n  ## Next\n  text\n"
        self.assertTrue(all(c.start < c.end for c in self.split(text)))

    def test_empty_quotation_is_content_of_a_list_item(self):
        for inside, kind in (("# Title\n    Body text.\n", "heading"), ("```\n    fenced\n", "fence")):
            prefix = "10. >\n\n"
            text = prefix + "    " + inside
            roots, blocks = parse(text)
            self.assertEqual([(b.kind, b.start) for b in blocks], [(kind, len(prefix))])
            self.assertIs(roots[0].children[0], blocks[0])
        raw = b"10. >\n\n    # Title\n    Body text.\n"
        self.assertEqual(reads._section(raw, raw.index(b"Body"), len(raw)), (7, len(raw)))
        prefix = "- Outer\n\n  10. >\n\n\n"
        self.assert_chunks([prefix, "      # Title\n      Body.\n"], [(), ("Title",)])

    def test_fence_gap_stops_before_a_whitespace_setext_title_line(self):
        fence = "```\nx\n```\n\n"
        heading = "\u00a0\nTitle\n===\n"
        self.assert_chunks([fence, heading], [(), ("\u00a0 Title",)])

    def test_definition_only_open_paragraph_rejects_an_empty_list_interrupt(self):
        self.assert_chunks(["[a]: /u\n", "-\nTitle\n===\n"], [(), ("- Title",)])

    def test_region_of_exactly_the_maximum_stays_whole(self):
        text = "one " * 130 + "\n\n" + ("one " * 126).rstrip()
        self.assertEqual(self.tokens.count(text), 256)
        self.assert_chunks([text])
        trailing = text + "\n\n\x85\n"
        self.assertGreater(self.tokens.count(trailing), 256)
        self.assert_chunks([trailing])

    def test_oversized_html_block_splits_by_sentences(self):
        raw = ("<div>" + "A! " * 205 + "\n").encode()
        result = self.split(raw.decode())
        self.assertGreater(len(result), 1)
        self.assertEqual([c.end for c in result[:-1]], [c.start for c in result[1:]])
        self.assertTrue(all(raw[:c.end].endswith(b"! ") for c in result[:-1]))

    def test_fitting_own_text_between_nested_items_stays_whole(self):
        first = "- lead\n"
        nested = "  - " + "inner " * 210 + "\n\n"
        own = "  " + "first " * 108 + "\n\n  " + "second " * 108 + "\n\n"
        self.assert_chunks([first, nested, own, nested])

    def test_oversized_own_text_descends_to_fitting_blocks(self):
        first = "- lead\n"
        nested = "  - " + "inner " * 210 + "\n\n"
        paragraph = "  " + "First " * 116 + "! " + "Second " * 116 + "!\n\n"
        other = "  " + "third " * 108 + "\n\n"
        self.assert_chunks([first, nested, paragraph, other, nested])

    def test_blank_line_ends_unmarked_quotation_inside_item(self):
        fence = "- > ```\n  > inside\n\n"
        self.assert_chunks([fence, "  > # Visible\n"], [(), ("Visible",)])

    def test_five_spaces_after_list_marker_start_indented_code(self):
        self.assert_chunks(["-     # Hidden\n", "# Visible\n"], [(), ("Visible",)])

    def test_tab_crossing_list_indentation_retains_remaining_columns(self):
        self.assert_chunks(["- a\n\t  # Hidden\n\n", "# Visible\n"], [(), ("Visible",)])

    def test_ten_digit_list_marker_is_literal(self):
        self.assert_chunks(["1234567890. # Literal\n", "# Visible\n"], [(), ("Visible",)])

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
        # SC-CH-01: the heading takes the gap without adding body tokens.
        heading = "# " + "one " * 254 + "\n"
        gap = "\x85\n"
        self.assertEqual(self.tokens.count(heading), 256)
        self.assertEqual(self.tokens.count(heading + gap), 258)
        self.assert_chunks([heading + gap, "Body.\n"], [("one " * 253 + "one",)] * 2)

    def test_line_count_reuse_equals_standalone_pinned_counts(self):
        rng = random.Random(431)
        atoms = ["a", "<s>", "</s>", "<mask>", "㌕", "👩\u200d👧", "\u0301", "\x01",
                 "\0", "\u200b", "\u2028", "a\u00a0", "  ", "\t"]
        text = "".join("".join(rng.choices(atoms, k=60)) + rng.choice(("\n", "\r", "\r\n"))
                       for _ in range(120))
        text += "<s>" + "x1" * 100
        count = chunks._Counts(self.tokens, text, chunks.Region(0, len(text)), embedding.VERSIONS[2])
        for _ in range(50):
            a = rng.randrange(len(text) // 3)
            b = rng.randrange(2 * len(text) // 3, len(text) + 1)
            self.assertEqual(count(a, b), self.tokens.count(text[a:b].strip()), (a, b))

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
