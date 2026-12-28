"""Per-unit encryption and the KMS boundary (D4 0.38 §15; algorithms an initial default, §22).

Each deletion unit has its own 256-bit data key. Protected fields and payloads
are sealed with AES-256-GCM; the associated data binds the ciphertext to its
tenant, its unit and its purpose, so a sealed value cannot be moved to another
unit or field and still open. Data keys are wrapped by a scope key held by the
KMS. Unwrapped keys are cached for at most 60 s from the start of the attempt
that asked for them and dropped at any barrier on their unit.

``LocalKeyStore`` is profile option (c), a file-based key store on the same
host. It is **not a qualifying KMS** (profile 0.42 §3.6): per-unit erasure is
not claimable with it. It exists so that the implementation and its tests run
before the owner's OpenBao deployment exists (D-126).
"""
from __future__ import annotations

import errno
import json
import math
import os
import secrets
import threading
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from typing import Callable, Protocol

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from .errors import OUTAGE_CAUSES, UpmsError
from .ids import new_id
from .process import elapsed

FORMAT = b"\x01"          # sealed-value format version
NONCE_BYTES = 12
KEY_BYTES = 32
KEY_CACHE_SECONDS = 60.0  # core §14.2; D4 §15
SHORT_SECONDS = 15        # a cached copy with less left is opened anew rather than taken
EXPIRY_SECONDS = 5        # the longest wait of an expiry timer: its own clock stands still while the host sleeps


def _ad(tenant: str, unit: str, purpose: str) -> bytes:
    for part in (tenant, unit, purpose):
        if "|" in part:
            raise ValueError("associated-data parts may not contain '|'")
    return f"upms/v1|{tenant}|{unit}|{purpose}".encode("utf-8")


def seal(key: bytes, tenant: str, unit: str, purpose: str, plaintext: bytes) -> bytes:
    """Encrypt ``plaintext`` for (tenant, unit, purpose); returns format||nonce||ciphertext."""
    check()
    nonce = secrets.token_bytes(NONCE_BYTES)
    return FORMAT + nonce + AESGCM(key).encrypt(nonce, plaintext, _ad(tenant, unit, purpose))


def open_sealed(key: bytes, tenant: str, unit: str, purpose: str, sealed: bytes) -> bytes:
    """Decrypt a value from ``seal``; raises ``cryptography.exceptions.InvalidTag`` on any mismatch."""
    if not sealed or sealed[:1] != FORMAT:
        raise ValueError("unknown sealed-value format")
    check()
    nonce, body = sealed[1:1 + NONCE_BYTES], sealed[1 + NONCE_BYTES:]
    return AESGCM(key).decrypt(nonce, body, _ad(tenant, unit, purpose))


class Kms(Protocol):
    """What ``upmsd`` needs from a KMS. Only ``upmsd`` holds its credentials (D4 §3.2)."""

    qualifying: bool

    def create_scope_key(self, scope_key_ref: str | None = None) -> str: ...
    def destroy_scope_key(self, scope_key_ref: str) -> bool: ...
    def wrap(self, scope_key_ref: str, data_key: bytes, context: bytes) -> bytes: ...
    def unwrap(self, scope_key_ref: str, wrapped: bytes, context: bytes) -> bytes: ...


class KmsUnavailable(UpmsError):
    """The KMS does not answer now, for whatever reason: ``payload_unavailable{kms}`` (§15). Each operation answers
    it as its other typed errors, so no caller has to know the key store (F-B26-01)."""

    def __init__(self, *_) -> None:
        super().__init__("payload_unavailable", reason="kms")


_DISK_FAULTS = frozenset({errno.EIO, errno.ENODEV, errno.ENXIO, errno.EROFS, errno.ESTALE, errno.EUCLEAN})


def outage(error: Exception) -> dict:
    """The field that names, beside the step it stopped, what the owner can act on: the key store does not answer
    (``kms``), a key is missing (``key``) or the disk fails (``io_error``). Only for the owner's own diagnostics: who
    asks to be authenticated learns none of it (F-B29-09, F-B33-08)."""
    if isinstance(error, UpmsError):
        reason = error.fields.get("reason") if error.code == "payload_unavailable" else error.fields.get("cause")
        cause = {"payload_io": "io_error"}.get(reason, reason)
    else:
        cause = "io_error" if isinstance(error, OSError) and error.errno in _DISK_FAULTS else None
    return {"cause": cause} if cause in OUTAGE_CAUSES else {}


class ScopeKeyAbsent(UpmsError, KeyError):
    """The KMS answers and holds no scope key of this reference: never created here, or destroyed (§15)."""

    def __init__(self, *_) -> None:
        super().__init__("payload_unavailable", reason="key")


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
        """The stored keys. A store that is missing, inaccessible, nested past the parser's limit or not an object
        is unavailable (core §13), which denies; it is never read as empty (F-R6AR-01, F-R6AS-01, F-R6AT-01)."""
        try:
            with open(self._path) as f:
                keys = json.load(f)
        except (OSError, ValueError, RecursionError):
            keys = None
        if not isinstance(keys, dict):
            raise KmsUnavailable
        return keys

    @staticmethod
    def _decoded(value) -> bytes:
        try:
            return bytes.fromhex(value)
        except (TypeError, ValueError):
            raise KmsUnavailable from None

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
            except (KmsUnavailable, RecursionError):
                return False

    def _receive_state(self, keys: dict) -> None:
        if not self.available:
            raise KmsUnavailable("replica")
        with self._lock:
            self._write(keys)

    def _write(self, keys: dict) -> None:
        try:
            self._replace(keys)
        except OSError:
            raise KmsUnavailable from None

    def _replace(self, keys: dict) -> None:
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
        value = self._load().get(name)
        return None if value is None else self._decoded(value)      # no such secret, or a present JSON null

    def export_scope_keys(self, refs: list[str]) -> dict[str, str]:
        """The named scope keys, hex-encoded, for an archive's key part (§14.5 step 3). A damaged one is refused
        as ``wrap`` and ``unwrap`` refuse it, so no copy ever holds it (F-B29-02)."""
        if not self.available:
            raise KmsUnavailable("export")
        keys = self._load()
        missing = [r for r in refs if r not in keys]
        if missing:
            raise KeyError(missing[0])
        return {r: self._checked(keys[r]).hex() for r in refs}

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
        return self._checked(keys[ref])

    def _checked(self, value) -> bytes:
        key = self._decoded(value)
        if len(key) != KEY_BYTES:
            raise KmsUnavailable
        return key

    def wrap(self, scope_key_ref: str, data_key: bytes, context: bytes) -> bytes:
        check()
        nonce = secrets.token_bytes(NONCE_BYTES)
        return FORMAT + nonce + AESGCM(self._scope_key(scope_key_ref)).encrypt(nonce, data_key, context)

    def unwrap(self, scope_key_ref: str, wrapped: bytes, context: bytes) -> bytes:
        return open_wrapped_key(lambda: self._scope_key(scope_key_ref), wrapped, context)


def open_wrapped_key(scope_key, wrapped: bytes, context: bytes) -> bytes:
    """Open a data key with the same format and binding in the live store and archives."""
    if wrapped[:1] != FORMAT:
        raise ValueError("unknown wrapped-key format")
    check()
    return AESGCM(scope_key()).decrypt(wrapped[1:1 + NONCE_BYTES], wrapped[1 + NONCE_BYTES:], context)


def wrap_context(tenant: str, key_id: str, key_version: int, subject_ref: str) -> bytes:
    """Associated data for wrapping one key version: binds it to its inventory row."""
    return f"upms/v1|wrap|{tenant}|{key_id}|{key_version}|{subject_ref}".encode("utf-8")


@dataclass
class _Cached:
    key: bytes
    unwrapped_at: float


class KeyWithdrawn(Exception):
    """A barrier or purge reached this key's subject after the read began: its wrapped copy may be gone."""


class LeaseEnded(UpmsError):
    """The lease that this very step used has ended. Only this failure is worth a new unwrap (D4 §9.6)."""
    def __init__(self, reason: str) -> None:
        super().__init__("payload_unavailable", reason=reason)


class Attempt:
    """The 60 s of one piece of work (core §14.2). They begin immediately before it first asks for, makes or uses a
    key or an opened copy. A copy that it takes can shorten them. Nothing renews them. One thread uses it at a time:
    another one has it only through ``copy_context``, and whoever starts that one waits for its use of keys."""

    def __init__(self, clock: Callable[[], float]) -> None:
        self.clock, self.started = clock, math.inf
        self.request = self.prove = None        # the request that it answers, and who proves what came of that
        self.used = set()                       # its keys, and the subjects that these opened

    def check(self, at: float = math.inf) -> None:
        """Before each covered act and after each wait; ``at`` is when the 60 s of a copy began that it takes."""
        now = self.clock()
        self.started = min(self.started, at, now)
        if now >= KeyCache.expires_at(self.started):
            raise LeaseEnded("key_deadline")


_ATTEMPT: ContextVar[Attempt | None] = ContextVar("upms_attempt", default=None)


def check() -> None:
    """Every use of a key or of an opened copy asks the attempt that it belongs to, where there is one."""
    if (attempt := _ATTEMPT.get()) is not None:
        attempt.check()


def started() -> float:
    """When the 60 s of the work that runs here began: ``inf`` where it has used no key and no opened copy."""
    attempt = _ATTEMPT.get()
    return math.inf if attempt is None else attempt.started


def uses(*refs) -> set[str]:
    """Adds what the work that runs here uses, before it opens it; answers with all that it has used."""
    used = set() if (attempt := _ATTEMPT.get()) is None else attempt.used
    used.update(refs)
    return used


def admit(at: float = math.inf) -> None:
    """Asked where a commit, a log entry or a file is accepted, and where an answer is finished (D4 §15): by whoever
    accepts it, after its last wait. Work that has used no key has no time to pass, unless it takes something whose
    time began ``at``."""
    if min(at, started()) < math.inf:
        _ATTEMPT.get().check(at)


@contextmanager
def transaction(conn):
    """A transaction of ``conn`` that is accepted in time: the check is the last act before its COMMIT."""
    with conn.transaction():
        yield
        admit()


@contextmanager
def apart():
    """What records or sends what has happened has no time of the work around it to pass (D4 §15)."""
    token = _ATTEMPT.set(None)
    try:
        yield
    finally:
        _ATTEMPT.reset(token)


def answers(request_id: str, prove: Callable[[Exception], None]) -> None:
    """If this work answers that request, a reply that is too late or cannot be opened says what ``prove`` finds: it
    raises the refusal that it is given, with the outcome where that is proved (D4 §14.2)."""
    attempt = _ATTEMPT.get()
    if attempt is not None and attempt.request == request_id:
        attempt.prove = prove


def answering(request_id: str | None, prove: Callable[[Exception], None] | None = None):
    """This work goes on with the step of another request, of which only that one's own proof says anything
    (D4 §14.4 step 3). Returns the request and the proof before."""
    attempt = _ATTEMPT.get()
    if attempt is not None:
        before, (attempt.request, attempt.prove) = (attempt.request, attempt.prove), (request_id, prove)
        return before
    return None, None


def late(error: UpmsError) -> UpmsError:
    """The refusal of a reply that is too late or cannot be opened, with what is proved of its request."""
    refusal, attempt = UpmsError(error.code, **error.fields), _ATTEMPT.get()
    try:
        if attempt is not None and attempt.prove is not None:
            attempt.prove(refusal)
    except UpmsError as proved:
        return proved
    return refusal


def new_key() -> bytes:
    check()
    return os.urandom(KEY_BYTES)


# The count of invalidations at which the read that runs here began, or ``None``.
_READ_SINCE: ContextVar[tuple["KeyCache", int] | None] = ContextVar("upms_key_read_since", default=None)


def check_read(subject_ref: str) -> None:
    if read := _READ_SINCE.get():
        cache, _ = read
        with cache._lock:
            if cache._closed:
                raise KeyWithdrawn()
            cache._check_read(subject_ref)


class KeyCache:
    """Unwrapped keys, each kept at most ``KEY_CACHE_SECONDS`` from the start of the attempt that
    asked for it (D4 §15, R-14). A reply that comes later is neither kept nor returned.

    ``drop_subject`` implements barrier invalidation: it removes every cached
    key protecting the subject before any new release. A reply overtaken by a
    subject invalidation is discarded. Further eligible use starts a new unwrap
    under fresh authorization (D4 §15, Amendment 21). A read that keeps wrapped keys
    from one snapshot runs under ``reading`` and gets no key of a subject dropped since (F-B32-02).

    ``get_with_time`` returns the key with the time from which its 60 s count, so
    a holder can keep the copy only until ``expires_at(unwrapped_at)``.
    """

    def __init__(self, clock: Callable[[], float] = elapsed) -> None:
        self.clock = clock
        self._lock = threading.Lock()
        self._entries: dict[tuple[str, int], tuple[str, _Cached]] = {}
        self._invalidations: dict[str, int] = {}     # subject -> the count of all invalidations at its last one
        self._invalidated = 0
        self._expiry: threading.Timer | None = None
        self._closed = False

    @staticmethod
    def expires_at(unwrapped_at: float) -> float:
        return unwrapped_at + KEY_CACHE_SECONDS

    @contextmanager
    def attempt(self, given: Attempt | None = None):
        """``given``, or the attempt that this work belongs to, or else a new one for this block. A new one is given
        only to work that uses nothing opened outside it."""
        token = _ATTEMPT.set(given or _ATTEMPT.get() or Attempt(self.clock))
        try:
            yield _ATTEMPT.get()
        finally:
            _ATTEMPT.reset(token)

    def timed(self, act: Callable[[], object], at: float = math.inf) -> tuple[object, float]:
        """What ``act`` gets or makes, with the time from which its 60 s count. A late reply is refused."""
        with self.attempt() as attempt:
            attempt.check(at)
            try:
                result = act()
            except Exception:
                attempt.check()                 # what ended before its verdict is no damage, absence or outage
                raise
            attempt.check()
            return result, attempt.started

    def takes(self, at: float) -> bool:
        """Whether this work takes a copy whose 60 s began at ``at``. One near its end would soon end all of it."""
        attempt = _ATTEMPT.get()
        return (attempt is not None and attempt.started <= at
                or self.expires_at(at) - self.clock() >= SHORT_SECONDS)

    def get_with_time(self, key_id: str, version: int, subject_ref: str,
                      unwrap: Callable[[], bytes]) -> tuple[bytes, float]:
        with self.attempt() as attempt:         # one time for all of it, also where nothing is around it
            return self._get_with_time(attempt, key_id, version, subject_ref, unwrap)

    def _get_with_time(self, attempt, key_id, version, subject_ref, unwrap):
        with self._lock:
            seen = self._invalidations.get(subject_ref, 0)
        anew = True
        while True:
            with self._lock:
                self._check_unwrap(subject_ref, seen)
                hit = self._entries.get((key_id, version))
                if hit and self.clock() >= self.expires_at(hit[1].unwrapped_at):
                    del self._entries[key_id, version]
                    hit = None
                if hit and (not anew or self.takes(hit[1].unwrapped_at)):
                    return self.timed(lambda: hit[1].key, hit[1].unwrapped_at)
                was_cached = hit is not None
                del hit
            try:
                return self._accepted(attempt, subject_ref, seen, unwrap, (key_id, version))
            except KmsUnavailable:
                if not was_cached or not anew:
                    raise
                anew = False                  # the copy near its end still serves until then (KMS-1)

    def unwrap_uncached(self, subject_ref: str, unwrap: Callable[[], bytes]) -> tuple[bytes, float]:
        with self._lock:
            seen = self._invalidations.get(subject_ref, 0)
            self._check_unwrap(subject_ref, seen)
        with self.attempt() as attempt:
            return self._accepted(attempt, subject_ref, seen, unwrap)

    def _accepted(self, attempt, subject_ref, seen, unwrap, entry=None):
        """The key that ``unwrap`` gets. It is taken, and kept as ``entry``, only if under one hold of the lock neither
        its time has ended nor a removal has come."""
        key, at = self.timed(unwrap)            # outside the lock: the KMS may be slow
        try:
            with self._lock:
                if entry is not None and self.clock is elapsed and self._expiry is None:
                    self._schedule_expiry(max(0.0, self.expires_at(at) - self.clock()))     # its start is a wait
                self._check_unwrap(subject_ref, seen)
                attempt.check()
                if entry is not None:
                    self._entries[entry] = (subject_ref, _Cached(key, at))
                return key, at
        finally:
            del key

    def _check_unwrap(self, subject_ref: str, seen: int) -> None:
        if self._closed:
            raise KmsUnavailable()
        self._check_read(subject_ref)
        if self._invalidations.get(subject_ref, 0) != seen:
            # A late KMS reply supplies neither a key nor authority to retry the old unwrap.
            raise UpmsError("payload_unavailable", reason="key")

    def get(self, key_id: str, version: int, subject_ref: str,
            unwrap: Callable[[], bytes]) -> bytes:
        return self.get_with_time(key_id, version, subject_ref, unwrap)[0]

    def holds(self, key_id: str, version: int) -> bool:
        """Whether the cache holds an unexpired copy of the key version."""
        with self._lock:
            self._purge_expired(self.clock())
            return (key_id, version) in self._entries

    def invalidated(self) -> int:
        with self._lock:
            return self._invalidated

    @contextmanager
    def reading(self, since=None):
        """Bind opened material to the invalidation count before its snapshot."""
        token = _READ_SINCE.set((self, self.invalidated() if since is None else since))
        try:
            yield
        finally:
            _READ_SINCE.reset(token)

    def _check_read(self, subject_ref: str) -> None:
        read = _READ_SINCE.get()
        since = read[1] if read is not None and read[0] is self else None
        if since is not None and self._invalidations.get(subject_ref, 0) > since:
            raise KeyWithdrawn()

    def drop_subject(self, subject_ref: str) -> None:
        with self._lock:
            self._invalidated += 1
            self._invalidations[subject_ref] = self._invalidated
            for k in [k for k, (s, _) in self._entries.items() if s == subject_ref]:
                del self._entries[k]

    def _schedule_expiry(self, delay: float) -> None:
        self._expiry = threading.Timer(min(delay, EXPIRY_SECONDS), self._expire)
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
