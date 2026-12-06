"""Analyzer version 1 (D4 §9.1). All ranges are half-open UTF-8 byte ranges."""
from __future__ import annotations

import hashlib
import hmac
import threading
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources

import regex

VERSION = "1"
ORIGINAL = "original"
RENDERING = "rendering"

_GRAPHEME = regex.compile(r"\X")
_WORD_BOUNDARY = regex.compile(r"\b", regex.WORD)
_WORD_CONTENT = regex.compile(r"[\p{Alphabetic}\p{Number}\p{Connector_Punctuation}]")
_CHINESE_RUN = regex.compile(r"(?P<dictionary>[\p{sc=Han}\p{Nd}]+)|"
                             r"(?P<latin>\p{sc=Latin}[\p{sc=Latin}\p{sc=Common}\p{sc=Inherited}]*)")
_HAN = regex.compile(r"\p{sc=Han}+")
_SHARED = regex.compile("|".join(
    rf"\p{{sc={script}}}[\p{{sc={script}}}\p{{sc=Common}}\p{{sc=Inherited}}]*"
    for script in ("Latin", "Cyrillic", "Greek")))
_LOCAL = threading.local()
_DICTIONARY_SHA256 = "7197c3211ddd98962b036cdf40324d1ea2bfaa12bd028e68faa70111a88e12a8"


@dataclass(frozen=True)
class Token:
    text: str
    stream: str
    position: int
    advance: int
    start: int
    end: int


def rule(language: str, script: str | None = None) -> str:
    parts = language.lower().split("-")
    if parts[0] == "en":
        return "en"
    if parts[0] == "zh" and (parts[1:2] == ["hans"] or (len(parts) == 1 and script == "Hans")):
        return "zh"
    return "fallback"


def normalize(text: str) -> tuple[str, tuple[tuple[int, int], ...]]:
    """Normalize grapheme by grapheme, retaining the source interval of each output character."""
    chunks = []
    source = []
    start = 0
    for match in _GRAPHEME.finditer(text):
        original = match.group()
        end = start + len(original.encode("utf-8"))
        folded = unicodedata.normalize("NFC", original).casefold()
        # Apply only the requested width mappings, without general compatibility folding.
        width = "".join(chr(ord(c) - 0xFEE0) if "\uff01" <= c <= "\uff5e" else
                        " " if c == "\u3000" else
                        unicodedata.normalize("NFKC", c) if "\uff66" <= c <= "\uff9f" else c
                        for c in folded)
        value = unicodedata.normalize("NFC", width).casefold()
        chunks.append(value)
        source.extend([(start, end)] * len(value))
        start = end
    return "".join(chunks), tuple(source)


def _word_ranges(text: str):
    # WORD changes the boundary rule, while the filter discards separators.
    start = 0
    for part in _WORD_BOUNDARY.splititer(text):
        end = start + len(part)
        if _WORD_CONTENT.search(part):
            yield part, start, end
        start = end


def _stemmer():
    if not hasattr(_LOCAL, "stemmer"):
        import Stemmer
        # No word cache: it would keep words of queries, labels and memory text for the life of
        # the thread (D4 §9.2, §16; Q4-6). The stems are the same without it.
        _LOCAL.stemmer = Stemmer.Stemmer("english", 0)
    return _LOCAL.stemmer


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


def analyze(text: str, language: str, script: str | None = None) -> tuple[Token, ...]:
    normalized, source = normalize(text)
    tokens = []

    def emit(value, stream, position, advance, a, b):
        tokens.append(Token(value, stream, position, advance, source[a][0], source[b - 1][1]))

    def english(run, offset, position, streams):
        for word, a, b in _word_ranges(run):
            for value in dict.fromkeys((word, _stemmer().stemWord(word))):
                for stream in streams:
                    emit(value, stream, position, 1, offset + a, offset + b)
            position += 1
        return position

    mode = rule(language, script)
    if mode == "en":
        english(normalized, 0, 0, ("word",))
    elif mode == "zh":
        def other(start, end, position):
            for word, a, b in _word_ranges(normalized[start:end]):
                emit(word, "word", position, 1, start + a, start + b)
                position += 1
            return position

        position = cursor = 0
        for match in _CHINESE_RUN.finditer(normalized):
            position = other(cursor, match.start(), position)
            cursor = match.end()
            run, offset = match.group(), match.start()
            if match.lastgroup == "latin":
                position = english(run, offset, position, ("word", "bigram"))
                continue
            a = 0
            for word in _dictionary().cut(run, HMM=False):
                b = a + len(word)
                emit(word, "word", position + a, b - a, offset + a, offset + b)
                a = b
            for han in _HAN.finditer(run):
                for a in range(han.start(), han.end() - 1):
                    advance = 2 if a == han.end() - 2 else 1
                    emit(run[a:a + 2], "bigram", position + a, advance, offset + a, offset + a + 2)
            position += len(run)
        other(cursor, len(normalized), position)
    else:
        for a in range(len(normalized) - 2):
            emit(normalized[a:a + 3], "trigram", a, 1, a, a + 3)
        position = 0
        cursor = 0
        for match in _SHARED.finditer(normalized):
            if match.start() > cursor:
                position += 1
            cursor = match.end()
            for word, a, b in _word_ranges(match.group()):
                emit(word, "word", position, 1, match.start() + a, match.start() + b)
                position += 1
    return tuple(tokens)


def lexical_offsets(text: str):
    """Original byte starts of the characters that a query path must account for."""
    offset = 0
    for char in text:
        if _WORD_CONTENT.fullmatch(char):
            yield offset
        offset += len(char.encode("utf-8"))


def query_analyses(text: str, language: str, script: str | None = None):
    """Queries tagged und union the two pilot analyses and the fallback."""
    if language.lower() == "und":
        return tuple(analyze(text, tag) for tag in ("en", "zh-Hans", "und"))
    return (analyze(text, language, script),)


def keyed_term(key: bytes, token: str, *, version: str = VERSION, representation: str = ORIGINAL) -> bytes:
    # NUL delimits the two controlled fields. The final field occupies the remaining bytes.
    domain = f"{version}\0{representation}\0".encode("ascii")
    return hmac.digest(key, domain + token.encode("utf-8"), "sha256")[:16]
