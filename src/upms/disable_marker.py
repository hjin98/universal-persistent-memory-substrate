"""Signed continuity markers emitted by an owner-authorized replica disable."""
from __future__ import annotations

import datetime as dt
import re

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from . import canonical

NAME = re.compile(r"^upms-(?P<instance>[A-Za-z0-9-]{1,64})-disable-[1-9][0-9]{0,19}\.upmsmark$")
STAGING_SUFFIX = ".partial"
DOMAIN = b"upms/replica-disable/v1|"


def name_matches(name: str, instance: str | None = None) -> bool:
    matched = NAME.fullmatch(name.removesuffix(STAGING_SUFFIX))
    return bool(matched and (instance is None or re.fullmatch(re.escape(instance), matched["instance"])))


def encode(instance, position, when, signing_key):
    name = f"upms-{instance}-disable-{position}.upmsmark"
    if not NAME.fullmatch(name):
        raise ValueError("invalid disable marker identity")
    body = {"instance": instance, "position": position,
            "time": dt.datetime.fromisoformat(when).astimezone(dt.timezone.utc).isoformat()}
    signature = Ed25519PrivateKey.from_private_bytes(signing_key).sign(DOMAIN + canonical.dumps(body))
    return name, canonical.dumps({"marker": body, "signature": signature.hex()})
