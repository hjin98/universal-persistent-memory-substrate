"""Versioned encrypted transport for a private, attempt-owned logical image.

Callers own the prepared fence, allocation and protected verification scratch.
Verification returns only after authenticating the exact consumed ciphertext
and checking every component. Nothing in this module authorizes a restore,
an upgrade write, or release of the attempt.
"""

from dataclasses import dataclass
from hashlib import sha256
import json
import os
import stat
import struct
from typing import BinaryIO, Iterable

import pyrage
from pyrage import x25519
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from . import archive, canonical
from .errors import UpmsError


MAGIC = b"UPMSIMG1\n"
PURPOSE = "attempt_recovery_image"
_DOMAIN = b"UPMS/attempt_recovery_image/v1\0"
_TRAILER_BYTES = 32 + 64
_CHUNK = 1 << 16
_LENGTH = struct.Struct(">I")
_MAX_MANIFEST = 4 << 20


@dataclass(frozen=True)
class Seal:
    ciphertext_digest: str
    manifest_digest: str
    size: int


def _error(check: str) -> UpmsError:
    return UpmsError("schema_unsupported", reason="recovery_profile_unavailable", check=check)


def _require_absent(directory: int, filename: str) -> None:
    try:
        os.stat(filename, dir_fd=directory, follow_symlinks=False)
    except FileNotFoundError:
        return
    raise FileExistsError(filename)


class _Limited:
    def __init__(self, stream: BinaryIO, limit: int):
        self.stream = stream
        self.limit = limit
        self.size = 0
        self.digest = sha256()

    def write(self, data: bytes) -> int:
        if len(data) > self.limit - self.size:
            raise _error("image_capacity")
        if self.stream.write(data) != len(data):
            raise _error("image_write")
        self.size += len(data)
        self.digest.update(data)
        return len(data)


class _Plaintext:
    def __init__(self, components, binding: dict, limit: int):
        self.binding = binding
        self.remaining = limit
        self.components = iter(components)
        self.component = None
        self.manifest = None
        self.footer = b""
        self.descriptors = []
        self.names = set()

    def read(self, size: int) -> bytes:
        size = min(size, _CHUNK) if size >= 0 else _CHUNK
        if not size:
            return b""
        while self.manifest is None:
            if self.component is None:
                self.component = next(self.components, None)
                if self.component is None:
                    self.manifest = canonical.dumps(
                        {"purpose": PURPOSE, "binding": self.binding, "components": self.descriptors})
                    if len(self.manifest) > _MAX_MANIFEST or len(self.manifest) + _LENGTH.size > self.remaining:
                        raise _error("image_capacity")
                    self.footer = self.manifest + _LENGTH.pack(len(self.manifest))
                    break
                name, _ = self.component
                if name in self.names:
                    raise _error("image_layout")
                self.names.add(name)
                self.length = 0
                self.digest = sha256()
            name, stream = self.component
            data = stream.read(size)
            if data:
                if len(data) > size or len(data) > self.remaining:
                    raise _error("image_capacity")
                self.length += len(data)
                self.remaining -= len(data)
                self.digest.update(data)
                return data
            if not self.length:
                raise _error("image_layout")
            self.descriptors.append({"name": name, "size": self.length, "sha256": self.digest.hexdigest()})
            self.component = None
        data, self.footer = self.footer[:size], self.footer[size:]
        return data


def _message(binding: dict, recipient: str, manifest: bytes, ciphertext: bytes) -> bytes:
    return _DOMAIN + MAGIC + sha256(canonical.dumps({"binding": binding, "recipient": recipient})).digest() \
        + manifest + ciphertext


def seal(directory: int, filename: str, components: Iterable[tuple[str, BinaryIO]], *, binding: dict,
         kit: archive.Kit, signing_private: bytes, maximum_bytes: int, before_publish, hit) -> Seal:
    """Write ciphertext only, then seal a registered path without replacement.

    Before publication the caller verifies completion of upstream captures.
    Leave any partial or uncertain file in place for attempt custody.
    """
    if not filename or not filename.endswith(".upmsimg") or os.path.basename(filename) != filename:
        raise _error("image_layout")
    if archive.signing_public_hex(signing_private) != kit.signing_public_key:
        raise _error("image_signer")
    _require_absent(directory, filename)
    recipient = kit.recovery_recipient
    partial = filename + ".partial"
    fd = os.open(partial, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory)
    with os.fdopen(fd, "wb") as file:
        file.write(MAGIC)
        plain = _Plaintext(components, binding, maximum_bytes)
        encrypted = _Limited(file, maximum_bytes - len(MAGIC) - _TRAILER_BYTES)
        try:
            pyrage.encrypt_io(plain, encrypted, [x25519.Recipient.from_str(recipient)])
        except (pyrage.EncryptError, pyrage.RecipientError):
            raise _error("image_encryption") from None
        before_publish()
        manifest = sha256(plain.manifest).digest()
        cipher = encrypted.digest.digest()
        signature = Ed25519PrivateKey.from_private_bytes(signing_private).sign(
            _message(binding, recipient, manifest, cipher))
        file.write(manifest + signature)
        file.flush()
        os.fsync(file.fileno())
        hit("image.after_ciphertext_sync")
    os.link(partial, filename, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
    os.fsync(directory)
    hit("image.after_seal_link")
    os.unlink(partial, dir_fd=directory)
    os.fsync(directory)
    return Seal(cipher.hex(), manifest.hex(), len(MAGIC) + encrypted.size + _TRAILER_BYTES)


class _Ciphertext(archive._Range):
    def __init__(self, stream, start, end):
        super().__init__(stream, start, end)
        self.digest = sha256()

    def read(self, size=-1):
        data = super().read(size)
        self.digest.update(data)
        return data


def _manifest(scratch: BinaryIO, expected_binding: dict, expected_names: set[str], digest: bytes) -> dict:
    end = scratch.tell()
    if end <= _LENGTH.size:
        raise _error("image_manifest")
    scratch.seek(-_LENGTH.size, os.SEEK_END)
    size, = _LENGTH.unpack(scratch.read(_LENGTH.size))
    start = end - size - _LENGTH.size
    if not 0 < size <= _MAX_MANIFEST or start < 0:
        raise _error("image_manifest")
    scratch.seek(start)
    raw = scratch.read(size)
    if sha256(raw).digest() != digest:
        raise _error("image_manifest")
    result = json.loads(raw)
    if (set(result) != {"purpose", "binding", "components"} or result["purpose"] != PURPOSE
            or canonical.dumps(result["binding"]) != canonical.dumps(expected_binding)
            or canonical.dumps(result) != raw):
        raise _error("image_manifest")
    scratch.seek(0)
    offsets = {}
    for part in result["components"]:
        if (set(part) != {"name", "size", "sha256"} or part["name"] not in expected_names
                or part["name"] in offsets or type(part["size"]) is not int or part["size"] <= 0
                or scratch.tell() + part["size"] > start):
            raise _error("image_components")
        offset = scratch.tell()
        data = archive._Range(scratch, offset, offset + part["size"])
        actual = sha256()
        for piece in iter(lambda: data.read(_CHUNK), b""):
            actual.update(piece)
        if data.left or actual.hexdigest() != part["sha256"]:
            raise _error("image_components")
        offsets[part["name"]] = offset, scratch.tell()
    if scratch.tell() != start or offsets.keys() != expected_names:
        raise _error("image_components")
    return offsets


def open_verified(directory: int, filename: str, scratch: BinaryIO, *, binding: dict,
                  kit: archive.Kit, seal: Seal, maximum_bytes: int, expected_names: set[str],
                  maximum_plaintext_bytes: int | None = None) -> dict:
    """Decrypt to caller-owned protected scratch and return verified component ranges."""
    if maximum_plaintext_bytes is None:
        maximum_plaintext_bytes = maximum_bytes
    if type(maximum_plaintext_bytes) is not int or not 0 < maximum_plaintext_bytes <= maximum_bytes:
        raise _error("image_capacity")
    if os.path.basename(filename) != filename or not filename.endswith(".upmsimg"):
        raise _error("image_layout")
    if scratch.tell() or scratch.seek(0, os.SEEK_END):
        raise _error("image_scratch")
    try:
        _require_absent(directory, filename + ".partial")
        fd = os.open(filename, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(fd, "rb") as file:
            info = os.fstat(file.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                    or info.st_nlink != 1
                    or stat.S_IMODE(info.st_mode) != 0o600
                    or not len(MAGIC) + _TRAILER_BYTES < info.st_size <= maximum_bytes
                    or file.read(len(MAGIC)) != MAGIC):
                raise _error("image_framing")
            if info.st_size != seal.size:
                raise _error("image_binding")
            stop = info.st_size - _TRAILER_BYTES
            file.seek(stop)
            manifest, signature = file.read(32), file.read(64)
            body = _Ciphertext(file, len(MAGIC), stop)
            for _ in iter(lambda: body.read(_CHUNK), b""):
                pass
            before = body.digest.digest()
            if body.left or before.hex() != seal.ciphertext_digest or manifest.hex() != seal.manifest_digest:
                raise _error("image_binding")
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(kit.signing_public_key)).verify(
                signature, _message(binding, kit.recovery_recipient, manifest, before))
            body = _Ciphertext(file, len(MAGIC), stop)
            pyrage.decrypt_io(body, _Limited(scratch, maximum_plaintext_bytes),
                               [x25519.Identity.from_str(kit.recovery_identity)])
            if body.left or body.digest.digest() != before or os.fstat(file.fileno()).st_nlink != 1:
                raise _error("image_changed")
        return _manifest(scratch, binding, expected_names, manifest)
    except (InvalidSignature, pyrage.DecryptError, pyrage.IdentityError, OSError, ValueError, TypeError, KeyError,
            RecursionError):
        raise _error("image_verification") from None
