"""Increment 16c-8d cases that need no database: process protections of every entry point."""
from __future__ import annotations

import os
import resource
import subprocess
import sys
import unittest

# The child replaces ``config.load``, the first read of the instance's configuration, keys and
# content in every entry point, with a probe that reads the live kernel state and exits.
PROBE = r"""
import ctypes, importlib, resource, sys
from upms import config

def first_read(*args, **kwargs):
    soft, hard = resource.getrlimit(resource.RLIMIT_CORE)
    dumpable = ctypes.CDLL(None).prctl(3, 0, 0, 0, 0)
    print(f"PROBE core={soft},{hard} dumpable={dumpable}", flush=True)
    raise SystemExit(7)

config.load = first_read
if sys.argv[1] == "control":
    first_read()
importlib.import_module(sys.argv[1]).main(sys.argv[2:])
"""

ENTRY_POINTS = {
    "upmsd": ("upms.daemon", ["--config", "unused.toml"]),
    "upms-worker": ("upms.worker", ["--config", "unused.toml", "--once"]),
    "upms-mcp": ("upms.mcp", ["--config", "unused.toml"]),
    "upms": ("upms.cli", ["--config", "unused.toml", "status"]),
}


def _allow_dumps():
    # Start each child with dumps enabled, so the entry point itself must turn them off.
    _, hard = resource.getrlimit(resource.RLIMIT_CORE)
    resource.setrlimit(resource.RLIMIT_CORE, (hard, hard))


class EntryPointDumps(unittest.TestCase):
    def probe(self, module, argv):
        env = {**os.environ, "ORT_DISABLE_TELEMETRY": "1", "PYTHONDONTWRITEBYTECODE": "1"}
        result = subprocess.run([sys.executable, "-c", PROBE, module, *argv], capture_output=True, text=True,
                                env=env, preexec_fn=_allow_dumps, timeout=120)
        lines = [line for line in result.stdout.splitlines() if line.startswith("PROBE ")]
        self.assertEqual(len(lines), 1, result.stdout + result.stderr)
        self.assertEqual(result.returncode, 7, result.stderr)
        return lines[0]

    def test_ENC_1_f_every_entry_point_is_undumpable_before_its_first_key_or_content(self):
        _, hard = resource.getrlimit(resource.RLIMIT_CORE)
        control = self.probe("control", [])
        # The positive control: without an entry point the child could dump.
        self.assertNotEqual(control, "PROBE core=0,0 dumpable=0")
        self.assertIn("dumpable=1", control)
        if hard != 0:
            self.assertNotIn("core=0,", control)
        for name, (module, argv) in ENTRY_POINTS.items():
            with self.subTest(process=name):
                self.assertEqual(self.probe(module, argv), "PROBE core=0,0 dumpable=0")


METASPACE = (0xE2, 0x96, 0x81)  # U+2581, which the E5 tokenizer puts before each word


def unigram_key(word):
    """The byte codes of the E5 Unigram model's cache key for ``word`` (its metaspace-prefixed
    piece), as a list of ints: the key itself is never built as one buffer in this process."""
    return [*METASPACE, *word.encode()]


def native_hits(keys, block=64 << 20):
    """Copies of each byte sequence of ``keys`` in this process's writable mappings (the native
    heaps included), read through /proc/self/mem. Candidates are narrowed byte by byte, so the scan
    makes no copy of a sequence itself. A copy is *standalone* when the byte before it is zero (or
    it begins its mapping): a buffer holding just the sequence, as a cache key is, begins after the
    allocator's size word, whose high byte is zero. A copy preceded by other text is *embedded*: a
    longer buffer, live or freed and not yet overwritten, around it. Returns ([(standalone,
    embedded)] per key, bytes scanned)."""
    import numpy

    counts, scanned = [[0, 0] for _ in keys], 0
    longest = max(map(len, keys))
    with open("/proc/self/maps") as maps:
        regions = []
        for line in maps:
            fields = line.split()
            if fields[1].startswith("rw") and not (len(fields) > 5 and fields[5] in ("[vvar]", "[vsyscall]")):
                low, high = (int(x, 16) for x in fields[0].split("-"))
                regions.append((low, high))
    with open("/proc/self/mem", "rb", buffering=0) as memory:
        for low, high in regions:
            at = low
            while at < high:
                size = min(block + longest, high - at)
                try:
                    memory.seek(at)
                    data = numpy.frombuffer(memory.read(size), dtype=numpy.uint8)
                except (OSError, ValueError, OverflowError):
                    break
                scanned += len(data)
                for number, codes in enumerate(keys):
                    # A sequence counts at its start, and a start in the overlap belongs to the next block.
                    limit = min(len(data) - len(codes) + 1, block if at + size < high else len(data))
                    found = numpy.flatnonzero(data[:max(limit, 0)] == codes[0])
                    for offset, code in enumerate(codes[1:], 1):
                        found = found[data[found + offset] == code]
                        if not len(found):
                            break
                    standalone = int(numpy.count_nonzero((found == 0) & (at == low))) + int(
                        numpy.count_nonzero(data[found[found > 0] - 1] == 0))
                    counts[number][0] += standalone
                    counts[number][1] += len(found) - standalone
                del data
                at += block
    return [tuple(count) for count in counts], scanned


MODEL_DIR = os.environ.get("UPMS_E5_DIR")


@unittest.skipUnless(MODEL_DIR, "UPMS_E5_DIR is unset; the pinned local E5 files are required")
class TokenizerCache(unittest.TestCase):
    """F-A16C8R-01: the pinned E5 Unigram model's native piece cache is off in the serving model."""

    def corpus(self):
        from . import fstruct

        texts = [fixture.text for fixture in fstruct.FIXTURES if fixture.text]
        texts += ["Résumé naïve café — déjà vu", "版本发布计划：下周三。", "Сборка прошла успешно.",
                  "  leading and trailing spaces  ", "tab\there\nnewline", "😀 emoji 👍🏽 joiners", ""]
        texts += [word for text in texts[:20] for word in text.split()[:12]]
        return texts

    def test_Q4_6_serving_tokenizer_keeps_no_request_piece_and_encodes_as_the_default_model(self):
        from tokenizers import Tokenizer

        from upms import embedding
        from upms.ids import new_id

        model = embedding.Model(MODEL_DIR)
        # The same verified bytes with the library's default cache: the tokenizer before the repair.
        default = Tokenizer.from_str(embedding._verified(MODEL_DIR, "tokenizer.json",
                                                         embedding.TOKENIZER_SHA256).decode())
        default.no_truncation()
        default.no_padding()
        self.assertEqual(type(default.model).__name__, "Unigram")
        corpus = self.corpus()
        self.assertGreater(len(corpus), 100)
        compared = 0
        for _ in range(2):  # the second pass is answered from the default model's cache
            for text in corpus:
                for special in (False, True):
                    mine, theirs = (t.encode(text, add_special_tokens=special) for t in (model.tokenizer, default))
                    self.assertEqual((mine.ids, mine.offsets, mine.attention_mask),
                                     (theirs.ids, theirs.offsets, theirs.attention_mask))
                    compared += 1
                self.assertEqual(model.count(text), len(default.encode(text, add_special_tokens=False).ids))
                self.assertEqual(model.offsets(text), default.encode(text, add_special_tokens=False).offsets)
        self.assertEqual(compared, 4 * len(corpus))

        def fresh():
            return "w" + "".join(c for c in new_id().lower() if c.isalpha())[-10:]

        # Each request-bearing call of the serving model, scanned on its own.
        calls = {"count": lambda w: model.count("label " + w),
                 "offsets": lambda w: model.offsets("heading " + w),
                 "query": lambda w: model.query("searched " + w),
                 "passage": lambda w: model.passage("text " + w, "notes", (), embedding.VERSIONS[1])}
        residue = {}
        for name, call in calls.items():
            with self.subTest(call=name):
                word = fresh()
                call(word)
                ((standalone, embedded),), scanned = native_hits([unigram_key(word)])
                self.assertGreater(scanned, 1 << 20)
                self.assertEqual(standalone, 0)
                residue[name] = embedded
        # Positive control: the same scan finds the piece the default model has cached.
        word = fresh()
        default.encode("label " + word, add_special_tokens=False)
        ((standalone, _),), _ = native_hits([unigram_key(word)])
        self.assertGreaterEqual(standalone, 1)
        # Freed request buffers the allocator has not yet reused are the native-allocation limit,
        # reported, not asserted (Q4-6 limits).
        print(f"Q4-6 tokenizer: {compared} encodings ({len(corpus)} texts, two passes, with and without special"
              f" tokens) equal to the default-cache model in ids, offsets and mask", flush=True)
        print(f"Q4-6 native: no standalone cache key after {sorted(residue)}; embedded residue copies {residue};"
              f" default-cache control standalone {standalone}", flush=True)


if __name__ == "__main__":
    unittest.main()
