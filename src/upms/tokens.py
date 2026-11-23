"""Opaque tokens: snapshot, watermark and epoch values a client sees (D4 0.51 §5.1, core §10.3).

A token is an authenticated encryption of ``(tenant, principal, scope set, position,
issued_at)`` under a key derived from the instance's **server key** (§4.2), so a token
issued by one instance never verifies at another, and a restore that replaces the server
key (§14.7, D-173) invalidates every token issued before it.

Verification refuses a token:
- that does not decrypt under this instance's key, or names another tenant;
- presented by a principal other than the one it was issued to;
- older than the kind's maximum age (24 h for positions and 1 h for continuations)
  or dated in the future beyond the clock tolerance. A deletion confirmation
  remains usable for an idempotent retry and always revalidates new work.

Every refusal is the same ``position_unsatisfied{reason: token}``, which names no field of
the token (reading I-69). The token's form is ``v1.`` and the URL-safe base64 of a
96-bit nonce followed by the AES-256-GCM ciphertext.
"""
from __future__ import annotations

import base64
import json
import os
import time
from dataclasses import dataclass

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from . import canonical
from .errors import UpmsError

TOKEN_SECONDS = 24 * 3600
CLOCK_TOLERANCE_SECONDS = 300
_PREFIX = "v1."
_INFO = b"upms/token/v1"
_KINDS = ("snapshot", "watermark", "epoch", "continuation", "deletion_confirmation")
LIFETIMES = {"continuation": 3600, "deletion_confirmation": None}


def _key(server_key: bytes) -> bytes:
    if len(server_key) != 32:
        raise ValueError("the server key is 256 bits")
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=_INFO).derive(server_key)


def _aad(tenant: str, kind: str, bind: str | None = None) -> bytes:
    """The associated data: tenant and kind, and for a continuation its session (§10.9)."""
    return b"upms/token/v1|" + canonical.dumps([tenant, kind] if bind is None else [tenant, kind, bind])


@dataclass(frozen=True)
class Token:
    kind: str
    tenant: str
    principal: str
    scopes: tuple[str, ...]
    position: int
    issued_at: float
    extra: dict | None = None


def issue(server_key: bytes, *, kind: str, tenant: str, principal: str, scopes: list[str],
          position: int, now: float | None = None, extra: dict | None = None, bind: str | None = None) -> str:
    if kind not in _KINDS:
        raise ValueError(f"unknown token kind {kind!r}")
    at = time.time() if now is None else now
    fields = {"t": tenant, "p": principal, "s": sorted(scopes), "pos": int(position),
              "at_us": int(round(at * 1_000_000))}
    if extra is not None:
        fields["x"] = extra          # a continuation's session and page position (§10.9)
    body = canonical.dumps(fields)
    nonce = os.urandom(12)
    sealed = AESGCM(_key(server_key)).encrypt(nonce, body, _aad(tenant, kind, bind))
    return _PREFIX + base64.urlsafe_b64encode(nonce + sealed).decode("ascii").rstrip("=")


def verify(server_key: bytes, token: str, *, kind: str, tenant: str, principal: str,
           now: float | None = None, bind: str | None = None) -> Token:
    """The token's contents, or ``position_unsatisfied{reason: token}`` and nothing else."""
    refuse = UpmsError("position_unsatisfied", reason="token")
    if not isinstance(token, str) or not token.startswith(_PREFIX) or kind not in _KINDS:
        raise refuse
    raw = token[len(_PREFIX):]
    try:
        blob = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))
        if len(blob) < 12 + 16:
            raise refuse
        body = AESGCM(_key(server_key)).decrypt(blob[:12], blob[12:], _aad(tenant, kind, bind))
        data = json.loads(body)
    except (ValueError, InvalidTag, TypeError):
        raise refuse from None
    at = time.time() if now is None else now
    if (not isinstance(data, dict) or data.get("t") != tenant or data.get("p") != principal
            or not isinstance(data.get("pos"), int) or not isinstance(data.get("at_us"), int)
            or not isinstance(data.get("s"), list)
            or not isinstance(data.get("x", {}), dict)):
        raise refuse
    issued = data["at_us"] / 1_000_000
    limit = LIFETIMES.get(kind, TOKEN_SECONDS)
    if (limit is not None and at - issued > limit) or issued - at > CLOCK_TOLERANCE_SECONDS:
        raise refuse
    return Token(kind, tenant, principal, tuple(data["s"]), data["pos"], issued, data.get("x"))
