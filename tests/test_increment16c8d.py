"""Increment 16c-8d cases that need no database: process protections of every entry point."""
from __future__ import annotations

import errno
import functools
import os
import resource
import subprocess
import sys
import typing
import unittest
from unittest import mock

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


class NativeScan(typing.NamedTuple):
    counts: list    # (standalone, embedded) per key
    expected: int   # bytes in the ranges listed when the scan began
    scanned: int    # bytes of those at which every possible start of every key was checked
    failures: list  # (address, bytes requested, bytes read, error) of every failed or short read

    @property
    def complete(self):
        return not self.failures and self.scanned == self.expected

    def coverage(self):
        return (f"expected {self.expected} bytes, scanned {self.scanned};"
                f" {len(self.failures)} failed or short reads {self.failures[:8]}")


def writable_regions():
    """The process's writable mappings (the native heaps included), as (low, high)."""
    with open("/proc/self/maps") as maps:
        regions = []
        for line in maps:
            fields = line.split()
            if fields[1].startswith("rw") and not (len(fields) > 5 and fields[5] in ("[vvar]", "[vsyscall]")):
                regions.append(tuple(int(x, 16) for x in fields[0].split("-")))
    return regions


def native_hits(keys, block=64 << 20, regions=None, memory=None, strict=True):
    """Copies of each byte sequence of ``keys`` in ``regions`` (default: every writable mapping),
    read through /proc/self/mem (``memory`` replaces it in the controls). Candidates are narrowed
    byte by byte, so the scan never builds a sequence as one buffer of its own; the blocks it reads
    are copies of memory, released before the next. A copy is *standalone* when the byte before it
    is zero, or it begins its range: a buffer holding just the sequence, as a cache key is, begins
    after the allocator's size word, whose high byte is zero. The byte before a copy at a block's
    start is the previous block's last byte. Any other copy is *embedded* in longer text, its
    allocation's ownership and liveness unresolved. Every failed or short read is recorded; unless
    ``strict`` is false an incomplete scan raises instead of returning a negative."""
    import numpy

    regions = writable_regions() if regions is None else regions
    counts, scanned, failures = [[0, 0] for _ in keys], 0, []
    longest = max(map(len, keys))
    expected = sum(high - low for low, high in regions)
    source = memory or open("/proc/self/mem", "rb", buffering=0)
    try:
        for low, high in regions:
            at, before = low, 0
            while at < high:
                owned, size = min(block, high - at), min(block + longest, high - at)
                try:
                    source.seek(at)
                    data = numpy.frombuffer(source.read(size), dtype=numpy.uint8)
                    failure = None if len(data) == size else "short read"
                except (OSError, ValueError, OverflowError) as error:
                    data, failure = numpy.zeros(0, numpy.uint8), type(error).__name__
                if failure:
                    failures.append((hex(at), size, len(data), failure))
                    scanned += min(owned, max(len(data) - longest + 1, 0))
                else:
                    scanned += owned
                for number, codes in enumerate(keys):
                    # A copy counts at its start, in the one block that owns that start.
                    limit = min(len(data) - len(codes) + 1, owned)
                    found = numpy.flatnonzero(data[:max(limit, 0)] == codes[0])
                    for offset, code in enumerate(codes[1:], 1):
                        found = found[data[found + offset] == code]
                        if not len(found):
                            break
                    preceding = numpy.where(found > 0, data[numpy.maximum(found - 1, 0)], before)
                    standalone = int(numpy.count_nonzero(preceding == 0))
                    counts[number][0] += standalone
                    counts[number][1] += len(found) - standalone
                # Carried to the next block; an unread byte counts as zero, so its copy as standalone.
                before = int(data[owned - 1]) if len(data) >= owned else 0
                del data
                at += block
    finally:
        if memory is None:
            source.close()
    scan = NativeScan([tuple(count) for count in counts], expected, scanned, failures)
    if strict and not scan.complete:
        raise AssertionError("incomplete native scan: " + scan.coverage())
    return scan


# glibc's own test aid: every freed block is overwritten, and no freed block is parked where that
# is skipped. Python's small objects go through the same allocator. The heap is never given back
# (trim_threshold), so it does not shrink while a scan reads it.
ALLOCATOR = {"GLIBC_TUNABLES": "glibc.malloc.perturb=165:glibc.malloc.tcache_count=0"
                               f":glibc.malloc.trim_threshold={1 << 40}", "PYTHONMALLOC": "malloc"}


def with_freed_memory_overwritten(test):
    """Run ``test`` in a process of its own under ``ALLOCATOR``. A copy that a scan finds there is
    live: under the default allocator a scan cannot tell it from one in freed, not yet reused memory."""
    @functools.wraps(test)
    def run(self):
        if ALLOCATOR.items() <= os.environ.items():
            return test(self)
        child = subprocess.run([sys.executable, "-W", "ignore", "-m", "unittest", self.id()],
                               env={**os.environ, **ALLOCATOR}, capture_output=True, text=True, timeout=1200)
        self.assertEqual(child.returncode, 0, child.stderr[-3000:])
        self.assertRegex(child.stderr, r"Ran 1 test in .*\n\nOK\n")
    return run


def live_copies(keys):
    """How many copies of each byte sequence the process holds (under ``ALLOCATOR``). A scan that the
    heap shrank under is not a result; it is repeated. The interpreter maps a block for its call stack
    when the listing's own frame needs one, and unmaps it on return: every repetition lists such a block
    and cannot read it. What no mapping holds any more is no live copy, so only that is let pass."""
    for _ in range(10):
        scan = native_hits(keys, strict=False)
        mapped = []
        with open("/proc/self/maps") as maps:
            for line in maps:
                mapped.append(tuple(int(x, 16) for x in line.split()[0].split("-")))
        for address, size, _, error in scan.failures:
            at = int(address, 16)
            if error == "short read" or any(low < at + size and at < high for low, high in mapped):
                break
        else:
            if scan.expected - scan.scanned == sum(size for _, size, _, _ in scan.failures):
                return [sum(count) for count in scan.counts]
    raise AssertionError("incomplete native scan: " + scan.coverage())


def fresh_key():
    import secrets

    return unigram_key("w" + secrets.token_hex(6))


class Planted:
    """A shared anonymous mapping, its own entry in /proc/self/maps, with keys written into it
    byte by byte (so no other buffer of this process holds them)."""

    def __init__(self, size):
        import mmap

        import numpy

        self.map = mmap.mmap(-1, size)
        self.bytes = numpy.frombuffer(self.map, dtype=numpy.uint8)
        self.low, self.high = self.bytes.ctypes.data, self.bytes.ctypes.data + size

    def plant(self, offset, codes, before=None):
        if before is not None:
            self.bytes[offset - 1] = before
        for index, code in enumerate(codes):
            self.bytes[offset + index] = code

    def close(self):
        del self.bytes
        self.map.close()


class SimulatedReads:
    """/proc/self/mem with a read failure at one block and a short read at another."""

    def __init__(self, failing, short):
        self.memory, self.failing, self.short = open("/proc/self/mem", "rb", buffering=0), failing, short

    def seek(self, at):
        self.at = at
        return self.memory.seek(at)

    def read(self, size):
        if self.at == self.failing:
            raise OSError(errno.EIO, "simulated read failure")
        data = self.memory.read(size)
        return data[:size // 2] if self.at == self.short else data

    def close(self):
        self.memory.close()


class NativeScanControls(unittest.TestCase):
    def test_Q4_6_only_a_region_that_is_gone_may_stay_unread(self):
        at = next(low for low, high in writable_regions() if high > low)
        for name, failure, passes in (("gone", (hex(1 << 20), 16384, 0, "OSError"), True),
                                      ("still mapped", (hex(at), 4096, 0, "OSError"), False),
                                      ("short", (hex(1 << 20), 16384, 8, "short read"), False)):
            scan = NativeScan([(1, 0)], 100000, 100000 - failure[1], [failure])
            with self.subTest(name), mock.patch(f"{__name__}.native_hits", return_value=scan):
                if passes:
                    self.assertEqual(live_copies([[1]]), [1])
                else:
                    self.assertRaisesRegex(AssertionError, "incomplete native scan", live_copies, [[1]])

    """F-A16C8T-02: the scan classifies a copy at a block boundary by its true preceding byte and
    never reports a negative over memory it did not read."""

    def setUp(self):
        self.block = 1 << 12
        self.planted = Planted(4 * self.block)
        self.addCleanup(self.planted.close)
        self.keys = [fresh_key() for _ in range(4)]
        at, block = self.planted.low, self.block
        self.planted.plant(block, self.keys[0], before=0)                # at an internal boundary
        self.planted.plant(2 * block, self.keys[1], before=ord("x"))     # at a boundary, after text
        self.planted.plant(3 * block - 3, self.keys[2], before=0)        # across a boundary
        self.planted.plant(0, self.keys[3])                              # at the start of its range
        self.region = [(at, at + 4 * block)]

    def test_Q4_6_a_copy_at_an_internal_block_boundary_is_classified_by_its_preceding_byte(self):
        scan = native_hits(self.keys, block=self.block, regions=self.region)
        self.assertEqual(scan.counts, [(1, 0), (0, 1), (1, 0), (1, 0)])
        self.assertEqual((scan.expected, scan.scanned, scan.failures), (4 * self.block, 4 * self.block, []))

    def test_Q4_6_a_key_in_a_mapping_tail_shorter_than_the_lookahead_is_counted_once(self):
        # The last block's read reaches the mapping's end while the remaining length lies strictly
        # between ``block`` and ``block + longest``: the key starting in that tail belongs to the next
        # block alone, though the previous block's lookahead also holds it.
        block, key, longer = self.block, fresh_key(), unigram_key("w" + "0" * 20)
        longest, tail = len(longer), block + len(key) + 4
        self.assertTrue(block < tail < block + longest)
        planted = Planted(2 * block)
        self.addCleanup(planted.close)
        planted.plant(block + 2, key, before=0)
        scan = native_hits([key, longer], block=block, regions=[(planted.low, planted.low + tail)])
        self.assertEqual(scan.counts, [(1, 0), (0, 0)], "a key in the mapping tail counted other than once")
        self.assertEqual((scan.expected, scan.scanned, scan.failures), (tail, tail, []))

    def test_Q4_6_a_standalone_key_at_an_internal_boundary_of_the_whole_process_scan(self):
        block = 64 << 20  # the default block, over every writable mapping
        planted = Planted(block + (1 << 16))
        self.addCleanup(planted.close)
        key = fresh_key()
        planted.plant(block, key, before=0)
        self.assertIn((planted.low, planted.high), writable_regions())
        scan = native_hits([key], block=block)
        self.assertEqual(scan.counts, [(1, 0)])
        self.assertTrue(scan.complete)
        self.assertEqual(scan.scanned, scan.expected)

    def test_Q4_6_a_failed_or_short_read_makes_the_scan_incomplete_not_negative(self):
        low, block = self.planted.low, self.block
        reads = SimulatedReads(low + block, low + 2 * block)
        self.addCleanup(reads.close)
        failing, short = reads.failing, reads.short
        with self.assertRaises(AssertionError) as raised:
            native_hits(self.keys, block=block, regions=self.region, memory=reads)
        self.assertIn("incomplete native scan", str(raised.exception))
        scan = native_hits(self.keys, block=block, regions=self.region, memory=reads, strict=False)
        size = block + len(self.keys[0])
        self.assertEqual(scan.failures, [(hex(failing), size, 0, "OSError"),
                                         (hex(short), size, size // 2, "short read")])
        self.assertFalse(scan.complete)
        self.assertLess(scan.scanned, scan.expected)
        self.assertEqual(scan.counts[0], (0, 0))  # the key in the unread block: a negative would be false


    @with_freed_memory_overwritten
    def test_Q4_6_only_live_allocations_count_as_copies(self):
        import ctypes

        libc = ctypes.CDLL(None)
        libc.malloc.restype, libc.free.argtypes = ctypes.c_void_p, [ctypes.c_void_p]
        for size in (64, 1000, 100_000):             # a small, a middle and a large block
            block, key = libc.malloc(size), fresh_key()
            for index, code in enumerate(key):
                ctypes.memset(block + 24 + index, code, 1)
            self.assertEqual(live_copies([key]), [1])
            libc.free(block)
            self.assertEqual(live_copies([key]), [0])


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

    @with_freed_memory_overwritten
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
        for name, call in calls.items():
            with self.subTest(call=name):
                word = fresh()
                call(word)
                self.assertEqual(live_copies([unigram_key(word)]), [0])
        # Positive control: the same scan finds the piece the default model has cached.
        word = fresh()
        default.encode("label " + word, add_special_tokens=False)
        self.assertGreaterEqual(live_copies([unigram_key(word)])[0], 1)

    def test_Q4_6_model_construction_fails_closed_and_publishes_nothing_without_working_cache_hooks(self):
        import types
        from unittest import mock

        import tokenizers

        from upms import embedding
        from upms.errors import UpmsError

        real, calls = tokenizers.Tokenizer, []

        def hook(name, raises):
            def call(*args):
                calls.append((name, *args))
                if raises:
                    raise RuntimeError(f"{MODEL_DIR}/tokenizer.json: simulated native failure")
            return call

        def factory(hooks):
            class Tokenizer:
                @staticmethod
                def from_str(text):
                    inner = real.from_str(text)
                    return types.SimpleNamespace(no_truncation=inner.no_truncation, no_padding=inner.no_padding,
                                                 model=types.SimpleNamespace(**hooks))
            return Tokenizer

        resize, clear = ("_resize_cache", 0), ("_clear_cache",)
        cases = {"resize missing": ({"_clear_cache": hook("_clear_cache", False)}, []),
                 "clear missing": ({"_resize_cache": hook("_resize_cache", False)}, [resize]),
                 "resize raises": ({"_resize_cache": hook("_resize_cache", True),
                                    "_clear_cache": hook("_clear_cache", False)}, [resize]),
                 "clear raises": ({"_resize_cache": hook("_resize_cache", False),
                                   "_clear_cache": hook("_clear_cache", True)}, [resize, clear])}
        for case, (hooks, called) in cases.items():
            with self.subTest(case=case), mock.patch.object(tokenizers, "Tokenizer", factory(hooks)):
                calls.clear()
                local = embedding.LocalModel(MODEL_DIR)
                for _ in range(2):  # a failed construction is not published, so each get retries it
                    with self.assertRaises(UpmsError) as raised:
                        local.get()
                    self.assertEqual((raised.exception.code, raised.exception.fields),
                                     ("payload_unavailable", {"reason": "embedding_model"}))
                    self.assertIsNone(raised.exception.__cause__)
                    self.assertNotIn(MODEL_DIR, str(raised.exception.to_dict()))
                    self.assertIsNone(local.model)
                self.assertEqual(calls, called * 2)
        # Control: the same substitute with both hooks working constructs and publishes the model.
        hooks = {"_resize_cache": hook("_resize_cache", False), "_clear_cache": hook("_clear_cache", False)}
        with mock.patch.object(tokenizers, "Tokenizer", factory(hooks)):
            calls.clear()
            local = embedding.LocalModel(MODEL_DIR)
            self.assertIs(local.get(), local.model)
            self.assertIsNotNone(local.model)
            self.assertEqual(calls, [resize, clear])


if __name__ == "__main__":
    unittest.main()
