"""Reference tokens: the unit of every size in tool-mediated mode (D4 0.51 §10.10, §22; D2 1.11 §2).

Sizes are counted with ``o200k_base`` through ``tiktoken`` 0.14.0, from a local copy of the
encoding file pinned by its SHA-256 (``ENCODING_SHA256``, the hash ``tiktoken`` itself expects).
``upmsd`` makes no outbound connection (profile §3.1), so the file is never fetched: it is read
from ``<data_dir>/tokenizer/o200k_base.tiktoken``, parsed here (``tiktoken``'s own loader would
also write a cache copy). Without it, or with a different file, ``upmsd`` still starts,
but every answer that must be sized is ``release_unavailable``, the receipt of a direct entry
included: nothing is then captured (reading I-74).

``StandInTokens`` is a deterministic approximation for tests and development checks only. Its
identity names it, so every release record it sized says so; ``upmsd`` uses it only when
``UPMS_TEST_SIZER=stand-in`` is set, and logs that at start.
``PATTERN`` and ``SPECIAL`` are ``o200k_base``'s; a test compares them with ``tiktoken``'s
constructor.
"""
from __future__ import annotations

import base64
import hashlib
import os
import re

ENCODING = "o200k_base"
ENCODING_SHA256 = "446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d"
TIKTOKEN_VERSION = "0.14.0"
PATTERN = "|".join([
    r"""[^\r\n\p{L}\p{N}]?[\p{Lu}\p{Lt}\p{Lm}\p{Lo}\p{M}]*[\p{Ll}\p{Lm}\p{Lo}\p{M}]+(?i:'s|'t|'re|'ve|'m|'ll|'d)?""",
    r"""[^\r\n\p{L}\p{N}]?[\p{Lu}\p{Lt}\p{Lm}\p{Lo}\p{M}]+[\p{Ll}\p{Lm}\p{Lo}\p{M}]*(?i:'s|'t|'re|'ve|'m|'ll|'d)?""",
    r"""\p{N}{1,3}""",
    r""" ?[^\s\p{L}\p{N}]+[\r\n/]*""",
    r"""\s*[\r\n]+""",
    r"""\s+(?!\S)""",
    r"""\s+""",
])
SPECIAL = {"<|endoftext|>": 199999, "<|endofprompt|>": 200018}


def default_path(data_dir: str) -> str:
    return os.path.join(data_dir, "tokenizer", ENCODING + ".tiktoken")


class TokenizerUnavailable(RuntimeError):
    """The pinned encoding file is missing or differs, or tiktoken is not the pinned version."""


def parse_ranks(data: bytes) -> dict[bytes, int]:
    ranks = {}
    for line in data.splitlines():
        if line:
            token, rank = line.split()
            ranks[base64.b64decode(token)] = int(rank)
    return ranks


class ReferenceTokens:
    def __init__(self, path: str) -> None:
        try:
            import tiktoken
        except ImportError:
            tiktoken = None
        if tiktoken is None or tiktoken.__version__ != TIKTOKEN_VERSION:
            raise TokenizerUnavailable(f"Install tiktoken {TIKTOKEN_VERSION} and restart upmsd.")
        encoding_file = f"tokenizer/{ENCODING}.tiktoken"
        try:
            with open(path, "rb") as f:
                data = f.read()
        except OSError as error:
            problem = "is missing" if isinstance(error, FileNotFoundError) else "cannot be read"
            raise TokenizerUnavailable(
                f"{encoding_file} {problem}. Install a readable copy of the pinned file (SHA-256 {ENCODING_SHA256}) in the "
                "instance data directory and restart upmsd.") from None
        if hashlib.sha256(data).hexdigest() != ENCODING_SHA256:
            raise TokenizerUnavailable(
                f"{encoding_file} is the wrong file. Replace it with the pinned file (SHA-256 {ENCODING_SHA256}) "
                "and restart upmsd.")
        self._enc = tiktoken.Encoding(name=ENCODING, pat_str=PATTERN, mergeable_ranks=parse_ranks(data),
                                      special_tokens=SPECIAL)

    @property
    def identity(self) -> str:
        """The size unit a release record names: encoding, library version and file hash (§13.1)."""
        return f"{ENCODING}/tiktoken-{TIKTOKEN_VERSION}/{ENCODING_SHA256}"

    def count(self, text: str) -> int:
        """Reference tokens of ``text``; special-token text counts as ordinary text."""
        return len(self._enc.encode(text, disallowed_special=()))


class StandInTokens:
    """Tests and development checks only: up to six Latin letters, up to three digits, a CJK
    character, or up to three other non-space characters per token, roughly o200k_base's
    granularity. Sizes it gives are never ``o200k_base``'s, and its identity says so."""

    identity = "stand-in/regex-v1"
    _TOKEN = re.compile(r"[A-Za-z]{1,6}|\d{1,3}|[\u3000-\u9fff\uac00-\ud7af]|[^\sA-Za-z\d\u3000-\u9fff\uac00-\ud7af]{1,3}")

    def count(self, text: str) -> int:
        return len(self._TOKEN.findall(text))
