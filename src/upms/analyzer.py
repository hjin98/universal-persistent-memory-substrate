"""Analyzer version 2 (D4 §9.1, D-221). All ranges are half-open UTF-8 byte ranges."""
from __future__ import annotations

import hashlib
import hmac
import unicodedata
from array import array
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from itertools import islice
from math import log

import regex

VERSION = "3"
ORIGINAL = "original"
RENDERING = "rendering"
# Each rule, with a language tag that selects it.
RULES = {"en": "en", "zh": "zh-Hans", "fallback": "und"}
# Characters between two calls of ``step`` in the analysis of a long span. A worker checks its time there.
STEP = 1 << 15
# A longer text is analyzed in parts of at least so many characters, each from its ``Place``.
PART = 1 << 18

_GRAPHEME = regex.compile(r"\X")
# Or a run of ASCII, whose characters are graphemes of their own: without CR LF, and up to the last before another one.
_PIECE = regex.compile(r"([\x00-\x0c\x0e-\x7f]{16,64})(?=[\x00-\x7f]|\Z)|\X")
_WORD_BOUNDARY = regex.compile(r"\b", regex.WORD)
_WORD_CONTENT = regex.compile(r"[\p{Alphabetic}\p{Number}\p{Connector_Punctuation}]")
_CHINESE_RUN = regex.compile(r"(?P<dictionary>[\p{sc=Han}\p{Nd}]+)|"
                             r"(?P<latin>\p{sc=Latin}[\p{sc=Latin}\p{sc=Common}\p{sc=Inherited}]*)")
_HAN = regex.compile(r"\p{sc=Han}+")
_OUTER = regex.compile(r"^[\p{P}\p{White_Space}]+|[\p{P}\p{White_Space}]+$")
# Where a part may end: no grapheme, word or run of either side depends on the other side there.
# U+0149 is a letter that begins with an apostrophe once it is normalized.
_PART_END = regex.compile(r"[\n \u3000。、！？，](?=(?![\p{sc=Common}\p{sc=Inherited}\p{GCB=Extend}\p{GCB=SpacingMark}\u0149])\p{L})")
_SHARED = regex.compile("|".join(
    rf"\p{{sc={script}}}[\p{{sc={script}}}\p{{sc=Common}}\p{{sc=Inherited}}]*"
    for script in ("Latin", "Cyrillic", "Greek")))
_DICTIONARY_SHA256 = "7197c3211ddd98962b036cdf40324d1ea2bfaa12bd028e68faa70111a88e12a8"


@dataclass(frozen=True)
class Token:
    text: str
    stream: str
    position: int
    advance: int
    start: int
    end: int


@dataclass
class Place:
    """Where a part of a long text begins: how many bytes, normalized characters and word positions lie
    before it, and whether other scripts do directly. It holds no text, so it may outlive the copy it
    was found in (D4 §9.6). ``next`` is the place after the part, once that is analyzed to its end."""
    byte: int = 0
    character: int = 0
    position: int = 0
    gap: bool = False
    next: Place | None = None


def part_end(text: str, boundary) -> int:
    """The end of the part at the beginning of ``text``, which is the whole where nothing divides it."""
    found = boundary.search(text, PART) if len(text) > PART else None
    return found.end() if found else len(text)


def rule(language: str, script: str | None = None) -> str:
    parts = language.lower().split("-")
    if parts[0] == "en":
        return "en"
    if parts[0] == "zh" and (parts[1:2] == ["hans"] or (len(parts) == 1 and script in ("Hans", "Hani"))):
        return "zh"
    return "fallback"


def query_rules(language: str, script: str | None = None) -> tuple[str, ...]:
    """The rules that analyze a query. Where its characters do not tell the script, it may mean a
    traditional text too, which only the fallback reaches (D4 §9.1)."""
    if language.lower() == "und":
        return tuple(RULES)
    if language.lower() == "zh" and script == "Hani":
        return "zh", "fallback"
    return (rule(language, script),)


def no_step():
    pass


def normalize(text: str, step=no_step) -> tuple[str, array, array]:
    """Normalize grapheme by grapheme, retaining the source interval of each output character."""
    chunks = []
    starts, ends = array("I"), array("I")
    start, known, due = 0, {}, 0            # each distinct grapheme is normalized once
    for match in _PIECE.finditer(text):
        if match.start() >= due:
            step()
            due += STEP
        original = match.group()
        if match.lastindex:
            chunks.append(original.lower())
            starts.extend(range(start, start + len(original)))
            start += len(original)
            ends.extend(range(start - len(original) + 1, start + 1))
            continue
        found = known.get(original)
        if found is None:
            folded = unicodedata.normalize("NFC", original).casefold()
            # Apply only the requested width mappings, without general compatibility folding.
            width = "".join(chr(ord(c) - 0xFEE0) if "\uff01" <= c <= "\uff5e" else
                            " " if c == "\u3000" else
                            unicodedata.normalize("NFKC", c) if "\uff66" <= c <= "\uff9f" else c
                            for c in folded)
            found = known[original] = unicodedata.normalize("NFC", width).casefold(), len(original.encode("utf-8"))
        value, size = found
        end = start + size
        chunks.append(value)
        starts.extend([start] * len(value))
        ends.extend([end] * len(value))
        start = end
    return "".join(chunks), starts, ends


def _word_ranges(text: str):
    # WORD changes the boundary rule, while the filter discards separators.
    start = 0
    for part in _WORD_BOUNDARY.splititer(text):
        end = start + len(part)
        if _WORD_CONTENT.search(part):
            yield part, start, end
        start = end


def _stemmer():
    import Stemmer

    # One for each run of text, and no word cache. A stemmer keeps its last word in a native buffer,
    # and a cache keeps more: a kept stemmer would hold words of queries, labels and memory text for
    # the life of the thread (D4 §9.2, §16; Q4-6). The stems are the same.
    return Stemmer.Stemmer("english", 0)


@lru_cache(maxsize=1)
def _dictionary():
    # Initialize a private tokenizer from the bundled dictionary, with no cache-file write.
    import jieba
    dictionary = resources.files("jieba").joinpath("dict.txt")
    with dictionary.open("rb") as raw:
        if hashlib.file_digest(raw, "sha256").hexdigest() != _DICTIONARY_SHA256:
            raise RuntimeError("analyzer dictionary mismatch")
        raw.seek(0)
        frequencies, total = jieba.Tokenizer.gen_pfdict(raw)
    tokenizer = jieba.Tokenizer()
    tokenizer.FREQ, tokenizer.total, tokenizer.initialized = frequencies, total, True
    return tokenizer


def _dictionary_words(run: str, step):
    """The words of ``jieba.Tokenizer.cut(run, HMM=False)``.

    jieba builds its whole graph and route before the first word, so a long run is one step of many
    seconds. This is the same route, with the same arithmetic in the same order, in one pass."""
    import jieba

    dictionary = _dictionary()
    frequencies, total = dictionary.FREQ, log(dictionary.total)
    for block in jieba.re_han_default.split(run):
        if not jieba.re_han_default.match(block):
            yield from block
            continue
        size = len(block)
        scores, stops = array("d", bytes(8 * (size + 1))), array("I", bytes(4 * size))
        for start in range(size - 1, -1, -1):
            if not start % STEP:
                step()
            best = None
            end = start + 1
            while end <= size and (frequency := frequencies.get(block[start:end])) is not None:
                if frequency:
                    route = log(frequency) - total + scores[end], end
                    best = route if best is None else max(best, route)
                end += 1
            scores[start], stops[start] = best or (log(1) - total + scores[start + 1], start + 1)
        # Single ASCII letters and digits are joined again, as jieba joins them.
        start = joined = 0
        while start < size:
            stop = stops[start]
            if stop - start > 1 or not jieba.re_eng.match(block[start]):
                if joined < start:
                    yield block[joined:start]
                yield block[start:stop]
                joined = stop
            start = stop
        if joined < size:
            yield block[joined:]


def tokens(text: str, language: str, script: str | None = None, step=no_step, place: Place | None = None, normal=None):
    """The tokens of ``text``, one at a time. ``step`` is called between the parts of the work that
    comes before the first token of a run; between tokens the caller has control.

    With ``place``, ``text`` begins there and only its first part is analyzed. The parts together have
    the tokens of the whole, in the same order within each stream. ``normal`` is ``normalize(text)`` where
    the caller has it, for a text without a place."""
    size = len(text) if place is None else part_end(text, _PART_END)
    at = place or Place()
    normalized, starts, ends = normal or normalize(text[:size], step)
    own = len(normalized)

    def token(value, stream, position, advance, a, b):
        return Token(value, stream, position, advance, at.byte + starts[a], at.byte + ends[b - 1])

    def english(run, offset, position, streams):
        stem = _stemmer().stemWord
        for word, a, b in _word_ranges(run):
            for value in dict.fromkeys((word, stem(word))):
                for stream in streams:
                    yield token(value, stream, position, 1, offset + a, offset + b)
            position += 1
        return position

    mode = rule(language, script)
    if mode == "en":
        position = yield from english(normalized, 0, at.position, ("word",))
    elif mode == "zh":
        def other(start, end, position):
            for word, a, b in _word_ranges(normalized[start:end]):
                yield token(word, "word", position, 1, start + a, start + b)
                position += 1
            return position

        position, cursor = at.position, 0
        for match in _CHINESE_RUN.finditer(normalized):
            position = yield from other(cursor, match.start(), position)
            cursor = match.end()
            run, offset = match.group(), match.start()
            if match.lastgroup == "latin":
                position = yield from english(run, offset, position, ("word", "bigram"))
                continue
            a = 0
            for word in _dictionary_words(run, step):
                b = a + len(word)
                yield token(word, "word", position + a, b - a, offset + a, offset + b)
                a = b
            for han in _HAN.finditer(run):
                for a in range(han.start(), han.end() - 1):
                    advance = 2 if a == han.end() - 2 else 1
                    yield token(run[a:a + 2], "bigram", position + a, advance, offset + a, offset + a + 2)
            position += len(run)
        position = yield from other(cursor, own, position)
    else:
        if size < len(text):
            # The last two trigrams of the part reach into the next one.
            after = "".join(match.group() for match in islice(_GRAPHEME.finditer(text, size), 2))
            more, first, last = normalize(after)
            normalized += more
            base = len(text[:size].encode("utf-8"))
            starts.extend(base + byte for byte in first)
            ends.extend(base + byte for byte in last)
        for a in range(min(own, len(normalized) - 2)):
            yield token(normalized[a:a + 3], "trigram", at.character + a, 1, a, a + 3)
        position = at.position
        cursor = -1 if at.gap else 0
        for match in _SHARED.finditer(normalized, 0, own):
            if match.start() > cursor:
                position += 1
            cursor = match.end()
            for word, a, b in _word_ranges(match.group()):
                yield token(word, "word", position, 1, match.start() + a, match.start() + b)
                position += 1
    if size < len(text):
        at.next = Place(at.byte + len(text[:size].encode("utf-8")), at.character + own, position,
                        mode == "fallback" and cursor < own)


def analyze(text: str, language: str, script: str | None = None) -> tuple[Token, ...]:
    return tuple(tokens(text, language, script))


def lexical_offsets(text: str):
    """Original byte starts of the characters that a query path must account for."""
    offset = 0
    for char in text:
        if _WORD_CONTENT.fullmatch(char):
            yield offset
        offset += len(char.encode("utf-8"))


def core(text: str) -> str:
    """The normalized text without its outer punctuation and white space."""
    return _OUTER.sub("", normalize(text)[0])


def fragments(text: str) -> frozenset[str]:
    """The kinds of Chinese span (``lexical.Span.kind``) where ``text`` can stand although no path of it matches:
    the Chinese rule is sure of two or more Han characters in a row, the fallback of three characters
    (D4 §§9.1, 12.3)."""
    bare = core(text)
    if _HAN.search(bare) is None:
        return frozenset()
    sure = {"zh": len(bare) > 1 and _HAN.fullmatch(bare) is not None, "Hant": len(bare) > 2}
    return frozenset(kind for kind, found in sure.items() if not found)


def query_analyses(text: str, language: str, script: str | None = None):
    """One analysis for each of the query's rules, whose routes are united."""
    normal = normalize(text)
    return tuple(tuple(tokens(text, RULES[name], normal=normal)) for name in query_rules(language, script))


def keyed_term(key: bytes, token: str, *, version: str = VERSION, representation: str = ORIGINAL) -> bytes:
    # NUL delimits the two controlled fields. The final field occupies the remaining bytes.
    domain = f"{version}\0{representation}\0".encode("ascii")
    return hmac.digest(key, domain + token.encode("utf-8"), "sha256")[:16]
