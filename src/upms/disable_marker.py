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


def verify(instance, name, raw, signing_public):
    """Verify a final marker and bind its signed subject to its filename."""
    import json
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    try:
        envelope = json.loads(raw)
        body = envelope["marker"]
        when = dt.datetime.fromisoformat(body["time"])
        if (set(envelope) != {"marker", "signature"} or set(body) != {"instance", "position", "time"}
                or body["instance"] != instance or type(body["position"]) is not int
                or when.utcoffset() != dt.timedelta(0)
                or name != f"upms-{instance}-disable-{body['position']}.upmsmark"
                or NAME.fullmatch(name) is None):
            raise ValueError
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(signing_public)).verify(
            bytes.fromhex(envelope["signature"]), DOMAIN + canonical.dumps(body))
    except (KeyError, TypeError, ValueError, InvalidSignature, RecursionError):
        raise ValueError("invalid replica disable marker") from None
    return body
