"""The reference chunker (evidence 1.81 §2.2, CH-1) on F-STRUCT and against production.

The reference follows D4 0.79 §9.7. Production still follows the earlier text, so
its comparisons are expected failures until the chunker is rewritten; they then
hold byte for byte, with no reading left open between the two.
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


class ReferenceOnFStruct(unittest.TestCase):
    maxDiff = None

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
            and TOKENS.count(data[before.start:chunk.end].decode("utf-8")) > 256)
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


class ProductionOnFStruct(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        # Outside the expected failure: an exception here is an error.
        cls.unchanged = fstruct_disagreements()

    @unittest.expectedFailure  # D4 0.79 §9.7 is not built yet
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
        # Every input is compared here, and an exception of either chunker is an
        # error; only the count of disagreements may be an expected failure.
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

    @unittest.expectedFailure  # D4 0.79 §9.7 is not built yet
    def test_agrees_with_the_reference(self):
        self.assertEqual(self.disagree, [])


if __name__ == "__main__":
    unittest.main()
