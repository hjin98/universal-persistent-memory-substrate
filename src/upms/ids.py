"""Identifiers (D4 0.36 §5.1).

Logical and revision identifiers are 128-bit random values rendered as
26-character base32 strings. They are never reused: they come from the
operating system's CSPRNG and nothing derives them from content or time.
"""
import base64
import re
import secrets

_ID_RE = re.compile(r"^[a-z2-7]{26}$")


def new_id() -> str:
    """Return a fresh 128-bit random identifier as 26 lowercase base32 characters."""
    return base64.b32encode(secrets.token_bytes(16)).decode("ascii").rstrip("=").lower()


def is_id(value: object) -> bool:
    """True for a well-formed identifier (shape only; existence is not checked)."""
    return isinstance(value, str) and _ID_RE.fullmatch(value) is not None
