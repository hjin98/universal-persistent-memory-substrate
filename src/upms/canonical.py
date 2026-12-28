"""Canonical serialization and argument digests (D4 0.38 §6.2).

The argument digest covers only a call's logical arguments, in a canonical
serialization: JSON with sorted keys, no insignificant whitespace, UTF-8,
and no floating-point values (a float's text form is not canonical across
producers, so logical arguments carry integers or strings instead).
"""
from __future__ import annotations

import hashlib
import json
import re


def _check(value: object, path: str = "$") -> None:
    if isinstance(value, bool) or value is None or isinstance(value, (int, str)):
        return
    if isinstance(value, float):
        raise TypeError(f"{path}: floats are not canonical")
    if isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            _check(v, f"{path}[{i}]")
        return
    if isinstance(value, dict):
        for k, v in value.items():
            if not isinstance(k, str):
                raise TypeError(f"{path}: non-string key")
            _check(v, f"{path}.{k}")
        return
    raise TypeError(f"{path}: unsupported type {type(value).__name__}")


def dumps(value: object) -> bytes:
    """Canonical JSON bytes of ``value``."""
    _check(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def argument_digest(operation: str, logical_arguments: dict) -> bytes:
    """SHA-256 over the operation name and its canonical logical arguments."""
    return hashlib.sha256(dumps({"op": operation, "args": logical_arguments})).digest()


# D4 §10.5: these characters can end, hide or reorder a displayed line.
_LINE_CONTROLS = re.compile("[\x00-\x1f\x7f-\x9f\u061c\u200e\u200f\u2028\u2029\u202a-\u202e\u2066-\u2069]")


def escape(text: str, keep: str = "") -> str:
    """Show controls as JSON escapes. Only terminal layout can keep tabs and newlines."""
    return _LINE_CONTROLS.sub(lambda found: found[0] if found[0] in keep else f"\\u{ord(found[0]):04x}", text)
