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


def _mode(language, script):
    primary, *suffix = language.lower().split("-")
    if primary == "en":
        return "en"
    if primary == "zh" and (suffix[:1] == ["hans"] or (not suffix and script == "Hans")):
        return "zh"
    return "fallback"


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

    mode = _mode(span.language, span.script)
    if mode == "en":
        yield from words(0, len(text), 0, ["word"], Stemmer.Stemmer("english"))
        return
    if mode == "zh":
        latin = r"\p{Latin}[\p{Latin}\p{Common}\p{Inherited}]*"
        pattern = r"(?P<dictionary>[\p{Han}\p{Nd}]+)|(?P<latin>" + latin + ")"
        pos, seen = 0, 0
        stem = Stemmer.Stemmer("english")
        for run in regex.finditer(pattern, text):
            a, b = run.span()
            yield from words(seen, a, pos, ["word"], None)
            pos += len(list(_words(text[seen:a])))
            if run.lastgroup == "latin":
                yield from words(a, b, pos, ["word", "bigram"], stem)
                pos += len(list(_words(text[a:b])))
            else:
                offset = 0
                for word in _chinese_dictionary().cut(text[a:b], HMM=False):
                    end = offset + len(word)
                    yield token(a + offset, a + end, "word", pos + offset, pos + end)
                    offset = end
                for match in regex.finditer(r"\p{Han}+", text[a:b]):
                    start, end = match.span()
                    for i in range(start, end - 1):
                        yield token(a + i, a + i + 2, "bigram", pos + i, pos + (end if i == end - 2 else i + 1))
                pos += b - a
            seen = b
        yield from words(seen, len(text), pos, ["word"], None)
        return

    for i in range(len(text) - 2):
        yield token(i, i + 3, "trigram", i, i + 1)
    pattern = "|".join(r"\p{%s}[\p{%s}\p{Common}\p{Inherited}]*" % (s, s)
                       for s in ("Latin", "Cyrillic", "Greek"))
    pos, seen = 0, 0
    for run in regex.finditer(pattern, text):
        a, b = run.span()
        pos += int(a > seen)
        seen = b
        yield from words(a, b, pos, ["word"], None)
        pos += len(list(_words(text[a:b])))


def _atom(paths, tokens):
    intervals = set()
    for stream, path in paths:
        for first in tokens:
            if first[1] != stream or first[0] not in path[0]:
                continue
            ends = [first]
            for allowed in path[1:]:
                ends = [candidate for tail in ends for candidate in tokens
                        if candidate[1] == tail[1] and candidate[2] == tail[3] and candidate[0] in allowed]
            intervals.update((first[4], tail[5]) for tail in ends)
    return intervals


def _paths(text, tag):
    raw = text.encode()
    query = lexical.Span("", 0, 0, "", 0, len(raw), tag, None)
    tokens = tuple(_canonical_tokens(query, raw))
    required = [len(text[:match.start()].encode()) for match in
                regex.finditer(r"\p{Alphabetic}|\p{Number}|\p{Connector_Punctuation}", text)]
    paths = []
    for stream in {token[1] for token in tokens}:
        lane = [token for token in tokens if token[1] == stream]
        if all(any(start <= at < end for _, _, _, _, start, end in lane) for at in required):
            positions = sorted({token[2] for token in lane})
            paths.append((stream, tuple({t[0] for t in lane if t[2] == pos} for pos in positions)))
    return paths


def _predicate(tree, language, script, complemented=False, *, strict=False):
    """Return an independent NNF evaluator on a span's rule and tokens."""
    if isinstance(tree, lexical.Not):
        return _predicate(tree.operand, language, script, not complemented, strict=True)
    if isinstance(tree, (lexical.And, lexical.Or)):
        permits_partial = isinstance(tree, lexical.Or) and not strict
        children = [_predicate(p, language, script, complemented, strict=not permits_partial)
                    for p in tree.operands]
        reduce = all if isinstance(tree, lexical.And) != complemented else any

        def combine(mode, tokens):
            values = [child(mode, tokens) for child in children]
            known = [value for value in values if value is not None]
            incomplete = len(known) != len(values)
            if incomplete and not permits_partial:
                return None
            if reduce(ok for ok, _ in known):
                return True, set().union(*(hits for ok, hits in known if ok))
            return None if incomplete else (False, set())

        return combine
    if not isinstance(tree, (lexical.Term, lexical.Phrase)):
        raise ValueError("unknown reference predicate")
    by_mode = {"en": _paths(tree.text, "en"), "zh": _paths(tree.text, "zh-Hans"),
               "fallback": _paths(tree.text, "und")}
    paths = ([path for forms in by_mode.values() for path in forms] if language.lower() == "und"
             else by_mode[_mode(language, script)])
    streams = {lane for lane, _ in paths}
    applicable = {mode for mode, forms in by_mode.items() if any(lane in streams for lane, _ in forms)}

    def atom(mode, tokens):
        if mode not in applicable:
            return None
        hits = _atom(paths, tokens)
        return (not hits, set()) if complemented else (bool(hits), hits)

    return atom


def match(predicate, language, spans, read, *, script=None):
    """Compile the raw predicate independently and scan the pinned canonical population."""
    query = _predicate(predicate, language, script)
    matches = {}
    for span in spans:
        tokens = tuple(_canonical_tokens(span, read(span)))
        answer = query(_mode(span.language, span.script), tokens)
        if answer is not None and answer[0]:
            matches[span.ref] = (tuple(sorted((a + span.start, b + span.start) for a, b in answer[1]))
                                 or ((span.start, span.end),))
    return matches
