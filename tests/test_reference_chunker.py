"""The reference chunker (evidence 1.71 §2.2) on F-STRUCT and against production.

The corpus comparison holds the reference to the one set of open readings that
production follows (`PRODUCTION_READINGS`); none of them is settled by D4 §9.7.
Each production defect found has its own `expectedFailure` with a small witness.
"""

from __future__ import annotations

import dataclasses
import os
import pathlib
import random
import re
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


def violations(text, spans, version, chunks,
               readings=reference.DEFAULT) -> list[str]:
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
        if TOKENS.count(piece) > 256:
            found.append("a chunk above 256 tokens")
        if version == 1 and not any(a <= low and high <= b for a, b in spans):
            found.append("a window crossing spans")
        if version == 2 and low < last and not chunk.window:
            found.append("an overlap outside last-resort windows")
        last = high
    if not all(covered):
        found.append("an uncovered byte")
    if version == 2:
        regions, _ = reference.structure(text, readings)
        starts = {len(text[:start].encode("utf-8")) for start, _, _ in regions}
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


class ReferenceOnFStruct(unittest.TestCase):
    maxDiff = None

    def test_expected_chunks(self):
        for fixture in fstruct.FIXTURES:
            for version, expected in ((1, fixture.v1), (2, fixture.v2)):
                with self.subTest(fixture.name, version=version):
                    got = reference.reference_chunks(
                        fixture.text, version, TOKENS, fixture.spans)
                    self.assertEqual(plain(got), plain(expected))


# --------------------------------------------------------------- production

PRODUCTION_READINGS = reference.Readings(
    setext=True, list_containers=False, blank_after_fence_to_fence=False,
    closers_after_cjk=True, plain_blocks=True)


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
            and TOKENS.count(data[before.start:chunk.end].decode("utf-8")) > 256)
        result.append(reference.Chunk(
            chunk.start, chunk.end, chunk.region if version == 2 else None,
            tuple(h.text for h in chunk.headings),
            tuple(span[0] for span in chunk.spans), window))
    return result


# OPEN: a fence's region may end at its closing line; the blank line after it
# then begins the next region.
_BLANK_AFTER_FENCE = [(0, 21, 0, ("Setup",), (0,)), (21, 56, 1, ("Setup",), (0,)),
                      (56, 72, 2, ("Setup",), (0,))]


def fstruct_disagreements() -> list[tuple[str, int]]:
    found = []
    for fixture in fstruct.FIXTURES:
        for version, expected in ((1, fixture.v1), (2, fixture.v2)):
            got = plain(production(fixture.text, version, fixture.spans))
            admissible = [plain(expected)]
            if (fixture.name, version) == ("section_with_fence", 2):
                admissible.append(_BLANK_AFTER_FENCE)
            if got not in admissible:
                found.append((fixture.name, version))
    return found


def structural_text(text: str) -> str:
    """A corpus text without the one construct whose defect has its own test
    (one-column tables) and without underlines of underlines."""
    text = re.sub(r"(?<![^\r\n])\|-+\|(?=[\r\n]|$)", "|x|", text)
    return re.sub(r"(?<![^\r\n])[=-]+(\r\n|\r|\n)(?=[=-]+[ \t]*(?:[\r\n]|$))", r"x\1", text)


def extents(text: str, found) -> list[tuple]:
    """Chunks without what separate tests check: runs of overlapping windows as
    one, whitespace at the edges dropped, whitespace-only chunks left out. OPEN:
    a title's closing marks ("# ##") and the Unicode spaces at its edges."""
    data = text.encode("utf-8")
    runs: list[list] = []
    for chunk in found:
        if runs and chunk.byte_start < runs[-1][1]:
            runs[-1][1] = chunk.byte_end
            continue
        runs.append([chunk.byte_start, chunk.byte_end, chunk.region, chunk.heading_path])
    result = []
    for low, high, region, path in runs:
        piece = data[low:high].decode("utf-8")
        if not reference.is_space(piece):
            lead = len(piece) - len(piece.lstrip())
            result.append((low + len(piece[:lead].encode("utf-8")),
                           low + len(piece.rstrip().encode("utf-8")), region,
                           tuple(re.sub("^#+$", "", title.strip()) for title in path)))
    return result


class ProductionOnFStruct(unittest.TestCase):
    def test_expected_chunks(self):
        self.assertEqual(fstruct_disagreements(), [])

    def test_ch1_mutants_are_caught(self):
        """CH-1's named mutants, each patched in memory, fail the comparison."""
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
                self.assertNotEqual(fstruct_disagreements(), [])


class ProductionOnCorpus(unittest.TestCase):
    maxDiff = None

    def test_structural_properties(self):
        for number, (text, _) in enumerate(corpus()):
            text = structural_text(text)
            spans = random_spans(text, random.Random(number))
            for version in (1, 2):
                found = production(text, version, spans)
                self.assertEqual(found, production(text, version, spans))
                self.assertEqual(
                    violations(text, spans, version, found, PRODUCTION_READINGS), [],
                    (number, version))

    def test_version_2_agrees_under_one_set_of_readings(self):
        for number, (text, _) in enumerate(corpus()):
            text = structural_text(text)
            expected = reference.reference_chunks(text, 2, TOKENS, None, PRODUCTION_READINGS)
            self.assertEqual(extents(text, production(text, 2)),
                             extents(text, expected), number)

    def test_version_1_agrees_until_a_window_is_shortened(self):
        """A window that tokenizes to more than 256 alone is shortened; what
        follows it is the subject of `KnownDefects.test_window_overlap`."""
        for number, (text, spans) in enumerate(corpus()):
            for low, high in spans:
                piece = text.encode("utf-8")[low:high].decode("utf-8")
                expected = reference.reference_chunks(piece, 1, TOKENS)
                free = reference.reference_chunks(piece, 1, TOKENS, None, dataclasses.replace(
                    reference.DEFAULT, window_recount=False))
                same = 0
                while same < len(free) and expected[same] == free[same]:
                    same += 1
                got = production(piece, 1)
                self.assertEqual([(c.byte_start, c.byte_end) for c in got[:same]],
                                 [(c.byte_start, c.byte_end) for c in expected[:same]],
                                 (number, low))


class KnownDefects(unittest.TestCase):
    """Production defects against D4 §9.7, each with a small witness."""

    @unittest.expectedFailure
    def test_whitespace_belongs_to_the_preceding_chunk(self):
        """"Whitespace between units belongs to the preceding chunk": the blank
        line after a split paragraph becomes a chunk of its own."""
        text = fstruct.words(300) + "\n\n"
        self.assertEqual([text[c.byte_start:c.byte_end].isspace()
                          for c in production(text, 2)], [False, False])

    @unittest.expectedFailure
    def test_whitespace_does_not_open_the_next_chunk(self):
        """The same, with text after the split paragraph."""
        text = fstruct.words(300) + "\n\nThe end.\n"
        self.assertEqual(text[production(text, 2)[-1].byte_start:], "The end.\n")

    @unittest.expectedFailure
    def test_window_overlap(self):
        """"256-token windows overlapping by 32 tokens": after a shortened window
        the overlap is 31 tokens, however it is counted."""
        text = "x1中" * 173
        data = text.encode("utf-8")
        found = production(text, 1)
        shared = [data[b.byte_start:a.byte_end].decode("utf-8")
                  for a, b in zip(found, found[1:])]
        self.assertGreaterEqual(min(TOKENS.count(piece) for piece in shared), 32)

    @unittest.expectedFailure
    def test_one_column_table_splits_into_lines(self):
        """"Lines inside ... a table": a table of one column is cut inside a row."""
        row = "| " + fstruct.sentence(40) + " " + fstruct.sentence(60) + " |\n"
        text = "| a |\n| --- |\n" + row * 4
        starts = {0} | {m.end() for m in re.finditer("\n", text)}
        self.assertTrue({c.byte_start for c in production(text, 2)} <= starts)


if __name__ == "__main__":
    unittest.main()
