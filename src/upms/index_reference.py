"""Brute-force E1 oracle for evidence §2.2, with an independent analyzer."""
from __future__ import annotations

import unicodedata as uc
from functools import lru_cache
from importlib.resources import files

import regex
import Stemmer

from . import lexical


@lru_cache(maxsize=1)
def _chinese_dictionary():
    import jieba

    # The version-1 dictionary is the bundled file in the pinned jieba distribution.
    with files("jieba").joinpath("dict.txt").open("rb") as contents:
        tokenizer = jieba.Tokenizer()
        tokenizer.FREQ, tokenizer.total = tokenizer.gen_pfdict(contents)
    tokenizer.initialized = True
    return tokenizer


def _words(text):
    boundaries = sorted({0, len(text), *(m.start() for m in regex.finditer(r"\b", text, regex.WORD))})
    for a, b in zip(boundaries, boundaries[1:]):
        if regex.search(r"\p{Alphabetic}|\p{Number}|\p{Connector_Punctuation}", text[a:b]):
            yield a, b


def _canonical_tokens(span, payload):
    """Yield (term, lane, position, next_position, original_start, original_end)."""
    text = payload[span.start:span.end].decode()
    normal, ranges = [], []
    cursor = 0
    katakana = {ord(chr(i)): uc.normalize("NFKC", chr(i)) for i in range(0xFF66, 0xFFA0)}
    width = {**katakana, 0x3000: " ", **{i: chr(i - 0xFEE0) for i in range(0xFF01, 0xFF5F)}}
    for cluster in regex.findall(r"\X", text):
        end = cursor + len(cluster.encode())
        normalized = uc.normalize("NFC", uc.normalize("NFC", cluster).casefold().translate(width)).casefold()
        normal.extend(normalized)
        ranges.extend([(cursor, end)] * len(normalized))
        cursor = end
    text = "".join(normal)

    def token(a, b, lane, pos, next_pos, term=None):
        return (text[a:b] if term is None else term, lane, pos, next_pos, ranges[a][0], ranges[b - 1][1])

    def words(start, end, pos, lanes, stem):
        for i, (a, b) in enumerate(_words(text[start:end]), pos):
            actual = text[start + a:start + b]
            values = {actual, stem.stemWord(actual)} if stem else {actual}
            for lane in lanes:
                for value in values:
                    yield token(start + a, start + b, lane, i, i + 1, value)

    primary, *subtags = span.language.lower().split("-")
    if primary == "en":
        yield from words(0, len(text), 0, ["word"], Stemmer.Stemmer("english"))
        return
    zh = primary == "zh" and (subtags[:1] == ["hans"] or (not subtags and span.script == "Hans"))
    if zh:
        pattern = r"\p{Han}+|[\p{Latin}\p{Common}\p{Inherited}]+"
    else:
        for i in range(len(text) - 2):
            yield token(i, i + 3, "trigram", i, i + 1)
        pattern = "|".join(r"\p{%s}[\p{%s}\p{Common}\p{Inherited}]*" % (s, s)
                           for s in ("Latin", "Cyrillic", "Greek"))
    pos, seen = 0, 0
    stemmer = Stemmer.Stemmer("english") if zh else None
    for run in regex.finditer(pattern, text):
        a, b = run.span()
        pos += int(a > seen)
        seen = b
        if zh and regex.fullmatch(r"\p{Han}+", run.group()):
            i = a
            for term in _chinese_dictionary().cut(run.group(), HMM=False):
                j = i + len(term)
                yield token(i, j, "word", pos + i - a, pos + j - a)
                i = j
            for i in range(a, b - 1):
                yield token(i, i + 2, "bigram", pos + i - a, pos + (i + 1 if i < b - 2 else b) - a)
            pos += b - a
        elif not zh or regex.search(r"\p{Latin}", run.group()):
            yield from words(a, b, pos, ["word", "bigram"] if zh else ["word"], stemmer)
            pos += sum(1 for _ in _words(run.group()))


def _atom(paths, tokens):
    intervals = set()
    for path in paths:
        for first in tokens:
            if first[0] not in path[0]:
                continue
            ends = [first]
            for allowed in path[1:]:
                ends = [candidate for tail in ends for candidate in tokens
                        if candidate[1] == tail[1] and candidate[2] == tail[3] and candidate[0] in allowed]
            intervals.update((first[4], tail[5]) for tail in ends)
    return intervals


def _interpret(predicate, tokens):
    if isinstance(predicate, lexical.Atom):
        hits = _atom(predicate.paths, tokens)
        return (not hits, set()) if predicate.negated else (bool(hits), hits)
    facts = [_interpret(operand, tokens) for operand in predicate.operands]
    true = all(ok for ok, _ in facts) if predicate.conjunction else any(ok for ok, _ in facts)
    return true, set().union(*(hits for ok, hits in facts if ok)) if true else set()


def match(plan, spans, read):
    """Read canonical bytes for each member of the caller's pinned population."""
    matches = {}
    for span in spans:
        tokens = tuple(_canonical_tokens(span, read(span)))
        true, hits = _interpret(plan.root, tokens)
        if true:
            matches[span.ref] = (tuple(sorted((a + span.start, b + span.start) for a, b in hits))
                                 or ((span.start, span.end),))
    return matches
