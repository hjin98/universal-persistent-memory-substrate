"""Brute-force E1 oracle for evidence §2.2, with an independent analyzer."""
from __future__ import annotations

import unicodedata as uc
from datetime import date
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
    if primary == "zh" and (suffix[:1] == ["hans"] or (not suffix and script in {"Hans", "Hani"})):
        return "zh"
    return "fallback"


def _span_mode(span):
    """The rule of a span, with a name of its own for a corrected traditional one (D4 §12.3)."""
    mode = _mode(span.language, span.script)
    return "corrected-Hant" if mode == "fallback" and span.corrected and span.script == "Hant" else mode


def _without_outer(text):
    """The normalized ``text`` without the punctuation and white space around it."""
    text = "".join(_normal(text))
    outer = [regex.match(r"[\p{P}\p{White_Space}]", c) is not None for c in text]
    return text[outer.index(False):len(text) - outer[::-1].index(False)] if False in outer else ""


def _surely_absent(text, mode):
    """Whether the lack of a hit for ``text`` proves that a span of this mode does not hold it (D4 §§9.1, 12.3)."""
    text = _without_outer(text)
    if mode not in ("zh", "corrected-Hant") or not regex.search(r"\p{Han}", text):
        return True
    if mode == "zh":
        return len(text) >= 2 and all(regex.match(r"\p{Han}", c) for c in text)
    return len(text) >= 3


def _normal(text):
    """The normalized form of each grapheme cluster of ``text``."""
    katakana = {ord(chr(i)): uc.normalize("NFKC", chr(i)) for i in range(0xFF66, 0xFFA0)}
    width = {**katakana, 0x3000: " ", **{i: chr(i - 0xFEE0) for i in range(0xFF01, 0xFF5F)}}
    for cluster in regex.findall(r"\X", text):
        yield uc.normalize("NFC", uc.normalize("NFC", cluster).casefold().translate(width)).casefold()


def _canonical_tokens(span, payload):
    """Yield (term, lane, position, next_position, original_start, original_end)."""
    text = payload[span.start:span.end].decode()
    normal, ranges = [], []
    cursor = 0
    for cluster, normalized in zip(regex.findall(r"\X", text), _normal(text), strict=True):
        end = cursor + len(cluster.encode())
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
            if incomplete and mode in ("zh", "corrected-Hant"):
                # One part can decide the whole whatever an unknown part is.
                decisive = reduce is any
                if not any(ok is decisive for ok, _ in known):
                    return None
                return decisive, set().union(*(hits for ok, hits in known if ok and decisive))
            if incomplete and not permits_partial:
                return None
            if reduce(ok for ok, _ in known):
                return True, set().union(*(hits for ok, hits in known if ok))
            return None if incomplete else (False, set())

        return combine
    if not isinstance(tree, (lexical.Term, lexical.Phrase)):
        raise ValueError("unknown reference predicate")
    if language.lower() == "und":
        modes = {"en", "zh", "fallback"}
    elif language.lower() == "zh" and script == "Hani":
        modes = {"zh", "fallback"}
    else:
        modes = {_mode(language, script)}

    def forms_of(text):
        by_mode = {"en": _paths(text, "en"), "zh": _paths(text, "zh-Hans"), "fallback": _paths(text, "und")}
        paths = [path for mode, forms in by_mode.items() if mode in modes for path in forms]
        streams = {lane for lane, _ in paths}
        return paths, {mode for mode, forms in by_mode.items() if any(lane in streams for lane, _ in forms)}

    # Amendment 13, Text 4: a corrected traditional span is asked without the outer punctuation and spaces. So is a
    # span of the Chinese rule for an atom with Han (D4 §9.1).
    asked_bare = {"corrected-Hant"} | ({"zh"} if regex.search(r"\p{Han}", tree.text) else set())
    as_written, bare = forms_of(tree.text), forms_of(_without_outer(tree.text) or tree.text)

    def atom(mode, tokens):
        paths, applicable = bare if mode in asked_bare else as_written
        if (mode if mode != "corrected-Hant" else "fallback") not in applicable:
            return None
        hits = _atom(paths, tokens)
        if not hits and not _surely_absent(tree.text, mode):
            return None
        return (not hits, set()) if complemented else (bool(hits), hits)

    return atom


def match(predicate, language, spans, read, *, script=None, edits=lambda span: (),
          source_of=lambda span: None, raw_truth=False, unknown=None):
    """Compile the raw predicate independently and scan the pinned canonical population. The set ``unknown``
    receives the spans that the predicate leaves undecided."""
    query = _predicate(predicate, language, script)
    by_ref = {s.ref: s for s in spans}
    matches = {}
    citations = {}
    for span in spans:
        tokens = tuple(_canonical_tokens(span, read(span)))
        answer = query(_span_mode(span), tokens)
        if answer is None and unknown is not None:
            unknown.add(span.ref)
        if answer is not None and answer[0]:
            ranges = tuple(sorted((a + span.start, b + span.start) for a, b in answer[1]))
            if span.original_revision is not None and not raw_truth:
                original = by_ref.get(span.citation) or source_of(span)
                ranges = _added_hits(ranges, _insertion_mask(edits(span)), query, original, read)
                if not ranges:
                    citations[span.ref] = span.citation
                    continue
            matches[span.ref] = ranges or ((span.start, span.end),)
    matches.update({ref: () for ref, citation in citations.items() if citation not in matches})
    return matches


def _insertion_mask(edits):
    """Rebuild a per-byte origin mask from the edit script."""
    mask = bytearray()
    cursor = 0
    for edit in edits:
        at = edit["insert_at"]
        mask.extend(bytes(at - cursor))
        mask.extend(bytes([1]) * len(edit["text"].encode()))
        cursor = at
    return mask


def _added_hits(ranges, mask, query, original, read):
    copied = set()
    if original is not None:
        result = query(_span_mode(original), tuple(_canonical_tokens(original, read(original))))
        if result is not None and result[0]:
            copied = result[1]
    return tuple((a, b) for a, b in ranges
                 if (a - sum(mask[:a]), b - sum(mask[:b])) not in copied)


def _dates(value):
    """Validate the calendar, week, or ordinal date in the oracle's candidate."""
    compact = value.replace("-", "")
    try:
        if "W" in compact:
            date.fromisocalendar(int(compact[:4]), int(compact[5:7]), int(compact[7:] or "1"))
        elif len(compact) == 7:
            year = int(compact[:4])
            limit = (date(year, 12, 31) - date(year, 1, 1)).days + 1
            return 1 <= int(compact[4:]) <= limit
        else:
            date(int(compact[:4]), int(compact[4:6]), int(compact[6:]))
    except ValueError:
        return False
    return True


def _identifiers(raw):
    """Scan canonical input with independent recognition and byte accounting."""
    text = raw.decode()
    occupied = []
    byte_at = [0]
    for c in text:
        byte_at.append(byte_at[-1] + len(c.encode()))
    url_body = regex.compile(r"""[^\s<>"`]+""")
    initial = regex.compile(r"(?i)\b[a-z]")
    consumed = 0
    for scheme in regex.finditer(r"(?i)[a-z0-9+.-]+", text):
        colon = scheme.end()
        if scheme.start() < consumed or not text.startswith("://", colon):
            continue
        start = initial.search(text, scheme.start(), colon)
        body = url_body.match(text, colon + 3)
        if start is None or body is None:
            continue
        lo, consumed = start.start(), body.end()
        if byte_at[consumed] - byte_at[lo] > 4096:
            continue
        value = text[lo:consumed].rstrip(".,;:!?'\"")
        while value and value[-1] in ")]}" and value.count(value[-1]) > value.count(dict(zip(")]}", "([{"))[value[-1]]):
            value = value[:-1].rstrip(".,;:!?'\"")
        if value.partition("://")[2].strip("/"):
            occupied.append((lo, lo + len(value)))
            yield "url", value, (byte_at[lo], byte_at[lo + len(value)])

    factors = []
    for unit in ("m s g A K mol cd rad sr Hz N Pa J W C V F Ω S Wb T H °C lm lx Bq Gy Sv kat L l".split()):
        factors.append(regex.escape(unit))
    units = "|".join(sorted(factors, key=len, reverse=True))
    prefixes = "Q R Y Z E P T G M k h da d c m µ μ u n p f a z y r q".split()
    factor = r"(?:%s)?(?:%s)(?:\^-?\d+|[²³⁰¹⁴-⁹]+)?" % ("|".join(prefixes), units)
    patterns = {
        "issue": r"(?<![\w#])(?:[a-zA-Z]+-|#)[0-9]+(?!\w)",
        "code": r"(?<!`)`((?:[^\W\d]\w*)(?:(?:\.|::)[^\W\d]\w*)*)`(?!`)",
        "date": r"(?<![\w-])\d{4}(?:-?W\d\d(?:-?[1-7])?|-?\d{3}|-?\d\d-?\d\d)(?![\d-])",
        "quantity": (r"(?<![\w.])[-+−]?(?:[0-9]*\.[0-9]+|[0-9]+)(?:[eE][-+]?[0-9]+)?"
                     r"[ \t\N{NO-BREAK SPACE}]*" + factor + r"(?:[·*/]" + factor + r")*(?![\w·*/^])"),
        "path": r"(?<![\w.%~@+/\\-])(?:[a-zA-Z]:[\\/]|\\\\|~?/|[\w.%~@+-]++[\\/])"
                r"[\w.%~@+-]++(?:[\\/][\w.%~@+-]++)*+(?:[\\/](?!\w))?",
    }
    for kind, pattern in patterns.items():
        urls = iter(occupied)
        url = next(urls, None)
        for hit in regex.finditer(pattern, text):
            group = 1 if kind == "code" else 0
            start, end = hit.span(group)
            if byte_at[end] - byte_at[start] > 4096:
                continue
            value = hit[group].rstrip(".") if kind == "path" else hit[group]
            end = start + len(value)
            while url is not None and url[1] <= start:
                url = next(urls, None)
            if (url is not None and url[0] < end) or not value:
                continue
            if kind != "date" or (value.isascii() and _dates(value)):
                yield kind, value, (byte_at[start], byte_at[end])


def exact(predicate, language, spans, read, *, edits=lambda span: (), fields=lambda span: (),
          recorded=None, script=None, source_of=lambda span: None):
    """Canonical exact-route oracle with independent lexical and structural matching.

    `fields` yields (kind, value) for the authorized declarations and tags of this
    span. `recorded` can limit E2 to spans with completed extraction.
    """
    if isinstance(predicate, str):
        kind, _, value = predicate.partition(":")
        predicate = lexical.Structural(kind, value)

    def evaluate(tree, span, raw, mask):
        if isinstance(tree, lexical.Structural):
            if recorded is not None and span.ref not in recorded:
                return None, set()
            facts = {(kind, value, None) for kind, value in fields(span)
                     if (kind, value) == (tree.kind, tree.value)}
            truth = bool(facts)
            copied = set()
            original = original_of(span) if mask is not None else None
            if original is not None:
                copied = set(_identifiers(read(original)[original.start:original.end]))
            for kind, value, (a, b) in _identifiers(raw[span.start:span.end]):
                a, b = a + span.start, b + span.start
                if (kind, value) != (tree.kind, tree.value):
                    continue
                truth = True
                if mask is None or any(mask[a:b]) or (
                        kind, value, (a - sum(mask[:a]), b - sum(mask[:b]))) not in copied:
                    facts.add((kind, value, (a, b)))
            return truth, facts
        if isinstance(tree, lexical.Not):
            value, witnesses = evaluate(tree.operand, span, raw, mask)
            return (None if value is None else not value), witnesses
        if isinstance(tree, (lexical.And, lexical.Or)):
            children = [evaluate(child, span, raw, mask) for child in tree.operands]
            decisive = isinstance(tree, lexical.Or)
            if any(value is decisive for value, _ in children):
                truth = decisive
            elif any(value is None for value, _ in children):
                return None, set()
            else:
                truth = not decisive
            return truth, set().union(*(facts for value, facts in children if value is truth))
        query = _predicate(tree, language, script)
        answer = query(_span_mode(span), tuple(_canonical_tokens(span, raw)))
        if answer is None:
            return None, set()
        truth, ranges = answer
        offsets = tuple((a + span.start, b + span.start) for a, b in ranges)
        if mask is not None:
            offsets = _added_hits(offsets, mask, query, original_of(span), read)
        facts = {("lexical", None, bounds) for bounds in offsets}
        if truth and not ranges and mask is None:
            facts.add(("lexical", None, (span.start, span.end)))
        return truth, facts

    matches = {}
    citations = {}
    by_ref = {s.ref: s for s in spans}

    def original_of(span):
        return by_ref.get(span.citation) or source_of(span)

    for span in spans:
        mask = _insertion_mask(edits(span)) if span.original_revision is not None else None
        value, facts = evaluate(predicate, span, read(span), mask)
        if value and (facts or mask is None):
            matches[span.ref] = facts
        elif value:
            citations[span.ref] = span.citation
    matches.update({ref: set() for ref, citation in citations.items() if citation not in matches})
    return matches
