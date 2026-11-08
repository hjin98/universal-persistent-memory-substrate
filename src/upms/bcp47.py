"""BCP 47 language tags: well-formedness by RFC 5646 §2.1, plus its §2.2.9 checks
that need no registry (no repeated variant, no repeated extension singleton).

``und`` is a well-formed tag. Registry validity (that each subtag is registered)
is not checked; the language identifier only emits tags from its own table.
"""
from __future__ import annotations

import re

_IRREGULAR = {"en-gb-oed", "i-ami", "i-bnn", "i-default", "i-enochian", "i-hak", "i-klingon",
              "i-lux", "i-mingo", "i-navajo", "i-pwn", "i-tao", "i-tay", "i-tsu",
              "sgn-be-fr", "sgn-be-nl", "sgn-ch-de"}
_REGULAR = {"art-lojban", "cel-gaulish", "no-bok", "no-nyn", "zh-guoyu", "zh-hakka", "zh-min",
            "zh-min-nan", "zh-xiang"}

_A, _D, _AN = "[a-z]", "[0-9]", "[a-z0-9]"
_LANGTAG = re.compile(
    rf"(?P<language>{_A}{{2,3}}(?:-{_A}{{3}}){{0,3}}|{_A}{{4}}|{_A}{{5,8}})"
    rf"(?:-(?P<script>{_A}{{4}}))?"
    rf"(?:-(?P<region>{_A}{{2}}|{_D}{{3}}))?"
    rf"(?P<variants>(?:-(?:{_AN}{{5,8}}|{_D}{_AN}{{3}}))*)"
    rf"(?P<extensions>(?:-[0-9a-wy-z](?:-{_AN}{{2,8}})+)*)"
    rf"(?:-(?P<privateuse>x(?:-{_AN}{{1,8}})+))?")
_PRIVATEUSE = re.compile(rf"x(?:-{_AN}{{1,8}})+")


def is_well_formed(tag: object) -> bool:
    if not isinstance(tag, str) or not tag.isascii():
        return False
    t = tag.lower()
    if t in _IRREGULAR or t in _REGULAR or _PRIVATEUSE.fullmatch(t):
        return True
    m = _LANGTAG.fullmatch(t)
    if m is None:
        return False
    variants = [v for v in m["variants"].split("-") if v]
    if len(variants) != len(set(variants)):
        return False
    singletons = re.findall(r"(?:^|-)([0-9a-wy-z])(?=-)", m["extensions"])
    return len(singletons) == len(set(singletons))
