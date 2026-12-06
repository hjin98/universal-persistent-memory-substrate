"""Per-unit encryption and the KMS boundary (D4 0.38 §15; algorithms an initial default, §22).

Each deletion unit has its own 256-bit data key. Protected fields and payloads
are sealed with AES-256-GCM; the associated data binds the ciphertext to its
tenant, its unit and its purpose, so a sealed value cannot be moved to another
unit or field and still open. Data keys are wrapped by a scope key held by the
KMS. Unwrapped keys are cached for at most 60 s from their unwrap and dropped
at any barrier on their unit.

``LocalKeyStore`` is profile option (c), a file-based key store on the same
host. It is **not a qualifying KMS** (profile 0.42 §3.6): per-unit erasure is
not claimable with it. It exists so that the implementation and its tests run
before the owner's OpenBao deployment exists (D-126).
"""
from __future__ import annotations

import json
import os
import secrets
import threading
import time
from dataclasses import dataclass
from typing import Callable, Protocol

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from .ids import new_id

FORMAT = b"\x01"          # sealed-value format version
NONCE_BYTES = 12
KEY_BYTES = 32
KEY_CACHE_SECONDS = 60.0  # core §14.2; D4 §15


def _ad(tenant: str, unit: str, purpose: str) -> bytes:
    for part in (tenant, unit, purpose):
        if "|" in part:
            raise ValueError("associated-data parts may not contain '|'")
    return f"upms/v1|{tenant}|{unit}|{purpose}".encode("utf-8")


def seal(key: bytes, tenant: str, unit: str, purpose: str, plaintext: bytes) -> bytes:
    """Encrypt ``plaintext`` for (tenant, unit, purpose); returns format||nonce||ciphertext."""
    nonce = secrets.token_bytes(NONCE_BYTES)
    return FORMAT + nonce + AESGCM(key).encrypt(nonce, plaintext, _ad(tenant, unit, purpose))


def open_sealed(key: bytes, tenant: str, unit: str, purpose: str, sealed: bytes) -> bytes:
    """Decrypt a value from ``seal``; raises ``cryptography.exceptions.InvalidTag`` on any mismatch."""
    if not sealed or sealed[:1] != FORMAT:
        raise ValueError("unknown sealed-value format")
    nonce, body = sealed[1:1 + NONCE_BYTES], sealed[1 + NONCE_BYTES:]
    return AESGCM(key).decrypt(nonce, body, _ad(tenant, unit, purpose))


class Kms(Protocol):
    """What ``upmsd`` needs from a KMS. Only ``upmsd`` holds its credentials (D4 §3.2)."""

    qualifying: bool

    def create_scope_key(self, scope_key_ref: str | None = None) -> str: ...
    def destroy_scope_key(self, scope_key_ref: str) -> bool: ...
    def wrap(self, scope_key_ref: str, data_key: bytes, context: bytes) -> bytes: ...
    def unwrap(self, scope_key_ref: str, wrapped: bytes, context: bytes) -> bytes: ...


class KmsUnavailable(Exception):
    """The KMS cannot unwrap now; reads of affected payloads report payload_unavailable{kms}."""


class ScopeKeyAbsent(KeyError):
    """The KMS holds no scope key of this reference: never created here, or destroyed (§15)."""


class LocalKeyStore:
    """Profile option (c): scope keys in one file of mode 0600. Not a qualifying KMS."""

    qualifying = False

    def __init__(self, path: str, *, create: bool = True) -> None:
        """``create=False`` opens an existing store only, for a lookup that must change nothing
        (an authentication, F-R6AR-01); a missing store then reads as unavailable."""
        self._path = path
        self._lock = threading.Lock()
        self._secondary = None
        self.available = True  # tests flip this to exercise KMS outage
        if create and not os.path.exists(path):
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as f:
                json.dump({}, f)

    @classmethod
    def create_new(cls, path: str) -> "LocalKeyStore":
        """A new store, claimed exclusively: ``FileExistsError`` if one exists, so a bootstrap
        never opens, let alone rewrites, an existing instance's keys (F-I8AR-01)."""
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump({}, f)
            f.flush()
            os.fsync(f.fileno())
        return cls(path, create=False)

    def _load(self) -> dict:
        with open(self._path) as f:
            return json.load(f)

    def create_scope_key(self, ref: str | None = None) -> str:
        """Create a scope key, durably, under ``ref`` (a rotation names its candidate in canonical
        state first, reading I-67) or under a new identifier."""
        if ref is not None and (not isinstance(ref, str) or "/" in ref or not ref):
            raise ValueError("a scope key's reference is not a secret's name")
        if not self.available:
            raise KmsUnavailable("create")
        with self._lock:
            keys = self._load()
            ref = ref or new_id()
            if ref in keys:
                raise ValueError("a scope key exists under that reference")
            keys[ref] = secrets.token_bytes(KEY_BYTES).hex()
            # Durable, directory included, before any canonical commit cites it (a rotation, I-62).
            self._write(keys)
            return ref

    # Named instance secrets (D4 0.48 §15: the archive signing key is held under the KMS).
    # Their names contain "/", so they never collide with a scope key's identifier.
    def bind_secondary(self, secondary: "LocalKeyStore | None") -> None:
        """Copy the current state before requiring the second member for new keys."""
        with self._lock:
            if secondary is not None:
                if (os.path.realpath(self._path) == os.path.realpath(secondary._path)
                        or (os.path.exists(secondary._path) and os.path.samefile(self._path, secondary._path))):
                    raise KmsUnavailable("replica")
                secondary._receive_state(self._load())
            self._secondary = secondary

    def secondary_current(self) -> bool:
        with self._lock:
            secondary = self._secondary
            if secondary is None or not secondary.available:
                return False
            try:
                return self._load() == secondary._load()
            except (OSError, RecursionError, ValueError):
                return False

    def _receive_state(self, keys: dict) -> None:
        if not self.available:
            raise KmsUnavailable("replica")
        with self._lock:
            try:
                self._write(keys)
            except OSError:
                raise KmsUnavailable("replica") from None

    def _write(self, keys: dict) -> None:
        if self._secondary is not None:
            self._secondary._receive_state(keys)
        tmp = self._path + ".tmp"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(keys, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self._path)
        dfd = os.open(os.path.dirname(os.path.abspath(self._path)), os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)

    def put_secret(self, name: str, value: bytes) -> None:
        if "/" not in name:
            raise ValueError("a secret's name contains '/'")
        with self._lock:
            keys = self._load()
            keys[name] = value.hex()
            self._write(keys)

    def get_secret(self, name: str) -> bytes | None:
        if not self.available:
            raise KmsUnavailable(name)
        try:
            keys = self._load()
            if not isinstance(keys, dict):
                raise ValueError("the store is not an object")
            v = keys.get(name)
            if v is None:
                return None                     # no such secret, or a present JSON null
            if not isinstance(v, str):
                raise ValueError("a secret is not a string")
            return bytes.fromhex(v)
        except (OSError, ValueError, RecursionError):
            # Missing, inaccessible, unreadable or nested past the parser's limit, or a secret that
            # does not decode: the store is unavailable (core §13), which denies; it is never read
            # as empty (F-R6AR-01, F-R6AS-01, F-R6AT-01).
            raise KmsUnavailable(name) from None

    def export_scope_keys(self, refs: list[str]) -> dict[str, str]:
        """The named scope keys, hex-encoded, for an archive's key part (§14.5 step 3)."""
        if not self.available:
            raise KmsUnavailable("export")
        keys = self._load()
        missing = [r for r in refs if r not in keys]
        if missing:
            raise KeyError(missing[0])
        return {r: keys[r] for r in refs}

    def import_scope_keys(self, exported: dict[str, str]) -> None:
        """Load scope keys from an archive into this (fresh) store (§14.4 step 1)."""
        with self._lock:
            keys = self._load()
            for ref, v in exported.items():
                if ref in keys and keys[ref] != v:
                    raise ValueError(f"scope key {ref} differs from the archive's")
                keys[ref] = v
            self._write(keys)

    def has_scope_key(self, ref: str) -> bool:
        if not self.available:
            raise KmsUnavailable(ref)
        return ref in self._load()

    def destroy_scope_key(self, ref: str) -> bool:
        """Remove one scope key version from the store, durably (§15). Named secrets are not scope
        keys and are refused. Returns whether the key was present; removing an absent key is a
        no-op, so a destruction interrupted after its canonical commit completes on retry (I-64)."""
        if "/" in ref:
            raise ValueError("a named secret is not a scope key")
        if not self.available:
            raise KmsUnavailable(ref)
        with self._lock:
            keys = self._load()
            if ref not in keys:
                return False
            del keys[ref]
            self._write(keys)
            return True

    def _scope_key(self, ref: str) -> bytes:
        if not self.available:
            raise KmsUnavailable(ref)
        keys = self._load()
        if ref not in keys:
            raise ScopeKeyAbsent(ref)
        return bytes.fromhex(keys[ref])

    def wrap(self, scope_key_ref: str, data_key: bytes, context: bytes) -> bytes:
        nonce = secrets.token_bytes(NONCE_BYTES)
        return FORMAT + nonce + AESGCM(self._scope_key(scope_key_ref)).encrypt(nonce, data_key, context)

    def unwrap(self, scope_key_ref: str, wrapped: bytes, context: bytes) -> bytes:
        if wrapped[:1] != FORMAT:
            raise ValueError("unknown wrapped-key format")
        key = self._scope_key(scope_key_ref)
        return AESGCM(key).decrypt(wrapped[1:1 + NONCE_BYTES], wrapped[1 + NONCE_BYTES:], context)


def wrap_context(tenant: str, key_id: str, key_version: int, subject_ref: str) -> bytes:
    """Associated data for wrapping one key version: binds it to its inventory row."""
    return f"upms/v1|wrap|{tenant}|{key_id}|{key_version}|{subject_ref}".encode("utf-8")


@dataclass
class _Cached:
    key: bytes
    unwrapped_at: float


class KeyCache:
    """Unwrapped keys, each kept at most ``KEY_CACHE_SECONDS`` from its unwrap (D4 §15, R-14).

    ``drop_subject`` implements barrier invalidation: it removes every cached
    key protecting the subject before any new release. Each subject has an
    invalidation count; an unwrap that overlaps a ``drop_subject`` for its
    subject is discarded and done again, so a key unwrapped before a barrier is
    neither cached nor returned after it (F-I1-02).

    ``get`` returns the key with the time of the unwrap that produced it, so a
    holder can keep the copy only until ``expires_at(unwrapped_at)``.
    """

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self.clock = clock
        self._lock = threading.Lock()
        self._entries: dict[tuple[str, int], tuple[str, _Cached]] = {}
        self._invalidations: dict[str, int] = {}
        self._expiry: threading.Timer | None = None
        self._closed = False

    @staticmethod
    def expires_at(unwrapped_at: float) -> float:
        return unwrapped_at + KEY_CACHE_SECONDS

    def get_with_time(self, key_id: str, version: int, subject_ref: str,
                      unwrap: Callable[[], bytes], *, fresh=False) -> tuple[bytes, float]:
        while True:
            with self._lock:
                if self._closed:
                    raise KmsUnavailable()
                now = self.clock()
                hit = self._entries.get((key_id, version))
                if not fresh and hit and now - hit[1].unwrapped_at < KEY_CACHE_SECONDS:
                    return hit[1].key, hit[1].unwrapped_at
                self._entries.pop((key_id, version), None)
                seen = self._invalidations.get(subject_ref, 0)
            key = unwrap()  # outside the lock: the KMS may be slow
            at = self.clock()
            with self._lock:
                if self._closed:
                    raise KmsUnavailable()
                if self._invalidations.get(subject_ref, 0) == seen:
                    self._entries[(key_id, version)] = (subject_ref, _Cached(key, at))
                    if self.clock is time.monotonic and self._expiry is None:
                        self._schedule_expiry(max(0.0, self.expires_at(at) - self.clock()))
                    return key, at
            # A barrier on the subject overlapped this unwrap: discard it and unwrap again.

    def get(self, key_id: str, version: int, subject_ref: str,
            unwrap: Callable[[], bytes]) -> bytes:
        return self.get_with_time(key_id, version, subject_ref, unwrap)[0]

    def drop_subject(self, subject_ref: str) -> None:
        with self._lock:
            self._invalidations[subject_ref] = self._invalidations.get(subject_ref, 0) + 1
            for k in [k for k, (s, _) in self._entries.items() if s == subject_ref]:
                del self._entries[k]

    def _schedule_expiry(self, delay: float) -> None:
        self._expiry = threading.Timer(delay, self._expire)
        self._expiry.daemon = True
        self._expiry.start()

    def _expire(self) -> None:
        with self._lock:
            self._expiry = None
            now = self.clock()
            self._purge_expired(now)
            first = min((c.unwrapped_at for _, c in self._entries.values()), default=None)
            if first is not None:
                self._schedule_expiry(self.expires_at(first) - now)

    def _purge_expired(self, now: float) -> None:
        for key in [key for key, (_, entry) in self._entries.items() if now >= self.expires_at(entry.unwrapped_at)]:
            del self._entries[key]

    def purge_expired(self) -> None:
        with self._lock:
            self._purge_expired(self.clock())

    def close(self) -> None:
        with self._lock:
            self._closed = True
            self._entries.clear()
            if self._expiry is not None:
                self._expiry.cancel()
                self._expiry = None
