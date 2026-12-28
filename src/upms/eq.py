"""Structural atoms and deterministic rule extraction."""
from __future__ import annotations

import re
from array import array
from dataclasses import dataclass
from datetime import date, timedelta

# The extraction is item 4 of the analyzer of D4 §9.1. Its rules are those of version 1; the new identity of
# the analyzer makes E2 be built anew too (D-221).
VERSION = "3"
MAX_CANDIDATE_BYTES = 4096
STEP = 1 << 15  # characters between two calls of ``step``
KINDS = frozenset({"path", "url", "issue", "date", "quantity", "code", "declared", "referent", "tag", "key"})

# The exact, case-sensitive input spelling is kept in the canonical source.
_COMPONENT = r"[\w.~@+%-]++"
_URL = re.compile(r"(?i)(?<![a-z0-9+.-])[a-z0-9+.-]++://[^\s<>\"\x60]++")
_SCHEME_START = re.compile(r"(?i)\b[a-z]")
_PATH = re.compile(
    rf"(?<![\w.~@+%/\\-])(?:[A-Za-z]:[\\/]|[\\]{{2}}|~?/|{_COMPONENT}[\\/])"
    rf"{_COMPONENT}(?:[\\/]{_COMPONENT})*+(?:[\\/](?!\w))?")
_ISSUE = re.compile(r"(?<![\w#])(?:[A-Za-z]++-|#)[0-9]++(?!\w)")
_DATE = re.compile(r"(?<![\w-])[0-9]{4}(?:-?(?:W[0-9]{2}(?:-?[1-7])?|[0-9]{3}|[0-9]{2}-?[0-9]{2}))(?![0-9-])")
_PREFIX = r"(?:da|[QRYZEPTGMkhdcmµμunpfazyrq])?"
_UNIT = r"(?:mol|kat|Hz|Pa|Wb|Bq|Gy|Sv|lm|lx|cd|sr|rad|Ω|°C|[msgAKNJWCVFTSHLl])"
_FACTOR = rf"{_PREFIX}{_UNIT}(?:\^-?[0-9]++|[²³⁰¹⁴-⁹]++)?(?![\w^])"
_QUANTITY = re.compile(
    rf"(?<![\w.])[+−-]?(?:[0-9]++(?:\.[0-9]++)?|\.[0-9]++)(?:[eE][+-]?[0-9]++)?[ \t\u00a0]*+"
    rf"{_FACTOR}(?:[·*/]{_FACTOR})*+(?![\w·*/^])")
# Where a part of a long text may end. A quantity alone can cross a space, from its number to its unit.
PART_END = re.compile(r"\n|(?<=[^0-9 \t\u00a0]) | (?=[0-9#/~\x60])")
_CODE = re.compile(r"(?<!`)\x60([^\W\d]\w*+(?:(?:\.|::)[^\W\d]\w*+)*+)\x60(?!`)")


@dataclass(frozen=True)
class Structural:
    kind: str
    value: str

    @classmethod
    def parse(cls, atom: str) -> Structural:
        kind, _, value = atom.partition(":")
        return cls(kind, value)


@dataclass(frozen=True)
class Extraction:
    kind: str
    value: str
    span: tuple[str, int]
    byte_range: tuple[int, int]
    version: str = VERSION


def _date(value):
    try:
        compact = value.replace("-", "")
        if "W" in compact:
            return date.fromisoformat(compact)
        if len(compact) == 7:
            ordinal = int(compact[4:])
            if ordinal:
                candidate = date(int(compact[:4]), 1, 1) + timedelta(days=ordinal - 1)
                return candidate if candidate.year == int(compact[:4]) else None
            return None
        return date.fromisoformat(compact)
    except (ValueError, OverflowError):
        return None


def _url(value):
    trailing = ".,;:!?'\""
    end = len(value.rstrip(trailing))
    excess = {close: value.count(close) - value.count(open_) for close, open_ in zip(")]}", "([{")}
    while end and excess.get(value[end - 1], 0) > 0:
        excess[value[end - 1]] -= 1
        end -= 1
        while end and value[end - 1] in trailing:
            end -= 1
    return value[:end]


def extract(text: bytes, span: tuple[str, int], start=0, step=lambda: None) -> tuple[Extraction, ...]:
    """Extract verbatim byte slices; offsets are absolute in the representation. ``step`` is called
    between the parts of a long text's work."""
    decoded = text.decode("utf-8")
    byte_at = array("L", [start])
    for number, c in enumerate(decoded):
        if not number % STEP:
            step()
        byte_at.append(byte_at[-1] + len(c.encode("utf-8")))
    found, urls = [], []
    for kind, pattern in (("url", _URL), ("path", _PATH), ("issue", _ISSUE), ("date", _DATE),
                          ("quantity", _QUANTITY), ("code", _CODE)):
        url_index = 0
        step()
        for match in pattern.finditer(decoded):
            step()
            lo, hi = match.span(1 if kind == "code" else 0)
            if kind == "url":
                start_of_scheme = _SCHEME_START.search(decoded, lo, decoded.find("://", lo, hi))
                if start_of_scheme is None:
                    continue
                lo = start_of_scheme.start()
            if byte_at[hi] - byte_at[lo] > MAX_CANDIDATE_BYTES:
                continue
            value = decoded[lo:hi]
            if kind in ("url", "path"):
                value = _url(value) if kind == "url" else value.rstrip(".")
                hi = lo + len(value)
            if not value or (kind == "date" and not _date(value)):
                continue
            if kind == "url":
                if not value.split("://", 1)[1].strip("/"):
                    continue
                urls.append((lo, hi))
            else:
                while url_index < len(urls) and urls[url_index][1] <= lo:
                    url_index += 1
                if url_index < len(urls) and urls[url_index][0] < hi:
                    continue
            found.append(Extraction(kind, value, span, (byte_at[lo], byte_at[hi])))
    step()
    return tuple(sorted(found, key=lambda hit: (hit.byte_range, hit.kind)))
