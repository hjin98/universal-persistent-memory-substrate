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
the token (reading I-69). Both the legacy JSON and compact context formats carry a
96-bit nonce followed by AES-256-GCM ciphertext, encoded as URL-safe base64.
The compact format binds tenant, principal, session and plan through the
associated data and retains the full projection fingerprint.
"""
from __future__ import annotations

import base64
import json
import os
import struct
import time
from dataclasses import dataclass

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from . import canonical
from .errors import UpmsError
from .ids import is_id

TOKEN_SECONDS = 24 * 3600
CLOCK_TOLERANCE_SECONDS = 300
_PREFIX = "v1."
COMPACT_PREFIX = "v2."
_COMPACT_HEADER = struct.Struct(">QQH")
_INFO = b"upms/token/v1"
_KINDS = ("snapshot", "watermark", "epoch", "continuation", "deletion_confirmation", "outside_confirmation",
          "restriction_tag_confirmation", "history_expansion")
LIFETIMES = {"continuation": 3600, "history_expansion": 3600, "deletion_confirmation": None, "outside_confirmation": None}


def _key(server_key: bytes) -> bytes:
    if len(server_key) != 32:
        raise ValueError("the server key is 256 bits")
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=_INFO).derive(server_key)


def _aad(tenant: str, kind: str, bind: str | None = None) -> bytes:
    """The associated data: tenant and kind, and for a continuation its session (§10.9)."""
    return b"upms/token/v1|" + canonical.dumps([tenant, kind] if bind is None else [tenant, kind, bind])


def _compact_aad(tenant, principal, kind, bind, plan):
    return b"upms/token/v2|" + canonical.dumps([tenant, principal, kind, bind, plan])


def _compact_fields(data, scopes, kind):
    body = _COMPACT_HEADER.pack(data["pos"], data["at_us"], len(scopes))
    body += b"".join(base64.b32decode(scope.upper() + "======") for scope in scopes)
    extra = data.get("x")
    if kind == "continuation":
        # Context projection fingerprints are full SHA-256 digests on the wire.
        body += bytes.fromhex(extra["f"])
        extra = {key: value for key, value in extra.items() if key != "f"}
    return body + (canonical.dumps(extra) if extra else b"")


def _open_compact(body, tenant, principal, kind):
    position, issued, count = _COMPACT_HEADER.unpack_from(body)
    end = _COMPACT_HEADER.size + 16 * count
    if end > len(body):
        raise ValueError("scope count")
    scopes = [base64.b32encode(body[i:i + 16]).decode("ascii").rstrip("=").lower()
              for i in range(_COMPACT_HEADER.size, end, 16)]
    fingerprint = body[end:end + 32] if kind == "continuation" else b""
    if kind == "continuation" and len(fingerprint) != 32:
        raise ValueError("missing projection fingerprint")
    end += len(fingerprint)
    extra = json.loads(body[end:]) if end < len(body) else {}
    if fingerprint and isinstance(extra, dict):
        extra["f"] = fingerprint.hex()
    return {"t": tenant, "p": principal, "s": scopes, "pos": position, "at_us": issued, "x": extra}


# The form of a page of retrieval, its claim ``r``. From this one on a page says why its window had no vector.
# An older page cannot, so nobody can give its window's reason again.
RETRIEVAL_FORM = 2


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
          position: int, now: float | None = None, extra: dict | None = None, bind: str | None = None,
          compact: bool = False, plan: str | None = None) -> str:
    if kind not in _KINDS:
        raise ValueError(f"unknown token kind {kind!r}")
    at = time.time() if now is None else now
    fields = {"t": tenant, "p": principal, "s": sorted(scopes), "pos": int(position),
              "at_us": int(round(at * 1_000_000))}
    if extra is not None:
        fields["x"] = extra          # a continuation's session and page position (§10.9)
    if compact and len(scopes) <= 65535 and all(is_id(scope) and scope[-1] in "aeimquy4" for scope in scopes):
        body = _compact_fields(fields, fields["s"], kind)
        prefix, aad = COMPACT_PREFIX, _compact_aad(tenant, principal, kind, bind, plan)
    else:
        if plan is not None:
            fields["x"] = {**(extra or {}), "s": plan}
        body = canonical.dumps(fields)
        prefix, aad = _PREFIX, _aad(tenant, kind, bind)
    nonce = os.urandom(12)
    sealed = AESGCM(_key(server_key)).encrypt(nonce, body, aad)
    return prefix + base64.urlsafe_b64encode(nonce + sealed).decode("ascii").rstrip("=")


def verify(server_key: bytes, token: str, *, kind: str, tenant: str, principal: str,
           now: float | None = None, bind: str | None = None, plan: str | None = None) -> Token:
    """The token's contents, or ``position_unsatisfied{reason: token}`` and nothing else."""
    refuse = UpmsError("position_unsatisfied", reason="token")
    if not isinstance(token, str) or not token.startswith((_PREFIX, COMPACT_PREFIX)) or kind not in _KINDS:
        raise refuse
    compact = token.startswith(COMPACT_PREFIX)
    raw = token[len(_PREFIX):]
    try:
        blob = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))
        if len(blob) < 12 + 16:
            raise refuse
        aad = _compact_aad(tenant, principal, kind, bind, plan) if compact else _aad(tenant, kind, bind)
        body = AESGCM(_key(server_key)).decrypt(blob[:12], blob[12:], aad)
        data = _open_compact(body, tenant, principal, kind) if compact else json.loads(body)
    except (ValueError, InvalidTag, TypeError, struct.error):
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
