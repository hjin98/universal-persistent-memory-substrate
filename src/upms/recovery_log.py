"""The recovery log: entries, the local copy, the off-site copy and reconciliation (D4 0.48 §14.1–§14.2).

An entry is canonical JSON (no payload, only identities, kinds, times, reason
classes and access metadata, §14.1) framed with an HMAC-SHA-256 under the log
key. Each entry names its position and the SHA-256 of the previous framed
entry, so the log is a hash chain: an entry is **authenticated** only if its
MAC verifies, its position is the next one and its previous digest matches.

Two copies exist while the online replica is enabled: the local file, appended
and ``fsync``ed, and the off-site copy, a separate service that appends at the
same position idempotently and acknowledges after durability, accepting
``p + 1`` only after ``p``. In modes ``archive`` and ``none`` (D4 0.48 §14.5)
there is no off-site copy: ``RecoveryLog`` and ``reconcile`` take ``None`` for
it, every entry is durable once it is local, and nothing waits (BK-9).

``reconcile`` does start-up steps (a) to (c) of §14.2; step (d), deciding
unresolved operation entries against the canonical store, belongs to the
committer integration and is not in this module.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import struct
import threading
import time
from dataclasses import dataclass
from typing import Protocol

from . import canonical
from .errors import UpmsError

MAC_BYTES = 32
_LEN = struct.Struct(">I")
MAX_ENTRY_BYTES = 1 << 20
COPY_DEADLINE = 5.0

OPERATION_KINDS = frozenset({
    "tombstone", "permission_revision", "scope_config", "restriction_tag", "correction",
    "redaction", "deletion_barrier", "deletion_schedule", "deletion_cancel", "session_grant",
    "restore",
    "attestation",  # D4 0.51 §14.1: typed, content-free attestations.
    # Optional backup (D4 0.48 §14.1): configuration revisions and archive copies.
    "backup_config", "archive_copy",
    # Restore (§14.1, §14.4, §14.6). Replica continuity uses the existing typed
    # attestation operation. Resolution and scope review have their own kinds.
    "restore_resolution", "restore_review",
})
# Core §12.4 kinds that do not occur in this slice; the format reserves them (§14.1).
RESERVED_KINDS = frozenset({
    "quarantine", "access_record", "marker", "objection", "objection_handling", "resolution",
    "sealing_record", "signature", "de_attribution", "block", "transfer",
})
# `disposition` resolves an entry restore left unresolved, after the owner's resolution R, without
# stating whether the operation historically committed (§14.2, §14.4 step 3).
DECISION_KINDS = frozenset({"commit", "void", "disposition"})
PART_KIND = "operation_part"
PART_BYTES = 3 * (MAX_ENTRY_BYTES - 4096) // 4
INLINE_OPERATION_BYTES = MAX_ENTRY_BYTES - 256
VOID_REASONS = frozenset({"revision_changed", "authorization_changed", "target_absent",
                          "preview_changed", "schema"})
GENESIS = "0" * 64


class LogError(Exception):
    """A log copy is inconsistent in a way reconciliation may not repair."""

    def __init__(self, *args, copy="local", reason="invalid_chain"):
        super().__init__(*args)
        self.copy = copy
        self.reason = reason


class CopyUnavailable(Exception):
    """The off-site copy did not acknowledge within its deadline."""


class PositionConflict(LogError):
    """A copy holds different authenticated bytes at a position."""

    def __init__(self, *args, copy="local_and_offsite"):
        super().__init__(*args, copy=copy, reason="log_conflict")


def refusal(error):
    if isinstance(error, CopyUnavailable):
        return UpmsError("recovery_log_unavailable", copy="offsite", reason="unreachable")
    return UpmsError("recovery_log_unavailable", copy=error.copy, reason=error.reason)


@dataclass(frozen=True)
class Entry:
    """One authenticated log entry: its body and its framed bytes."""

    body: dict
    framed: bytes

    @property
    def position(self) -> int:
        return self.body["position"]

    @property
    def digest(self) -> str:
        return hashlib.sha256(self.framed).hexdigest()


def _mac(key: bytes, body_bytes: bytes) -> bytes:
    return hmac.new(key, b"upms/log/v1|" + body_bytes, hashlib.sha256).digest()


def frame(key: bytes, body: dict) -> Entry:
    _validate(body)
    data = canonical.dumps(body)
    if len(data) > MAX_ENTRY_BYTES:
        raise ValueError("log entry too large")
    return Entry(body, _LEN.pack(len(data)) + data + _mac(key, data))


def _validate(body: dict) -> None:
    kind = body.get("kind")
    if kind in DECISION_KINDS:
        if not isinstance(body.get("decides"), int):
            raise ValueError("a decision names the operation entry it decides")
        if kind == "void" and body.get("reason_class") not in VOID_REASONS:
            raise ValueError("a void decision carries one of §14.1's reason classes")
        if kind == "disposition" and not isinstance(body.get("resolution"), int):
            raise ValueError("a disposition names the restore_resolution entry that caused it")
    elif kind in OPERATION_KINDS:
        for f in ("request_binding", "allocated_ids", "needed_refs", "preconditions"):
            if f not in body:
                raise ValueError(f"an operation entry carries {f}")
        check_binding(body["request_binding"])
        if ("replayable_state" in body) == ("state_parts" in body):
            raise ValueError("an operation carries inline state or a part manifest")
    elif kind == PART_KIND:
        if not isinstance(body.get("operation"), str) or type(body.get("number")) is not int:
            raise ValueError("a part names its operation and number")
        if not isinstance(body.get("piece"), str):
            raise ValueError("a part carries a piece of state")
    elif kind in RESERVED_KINDS:
        raise ValueError(f"kind {kind!r} is reserved for a later slice")
    else:
        raise ValueError(f"unknown log entry kind {kind!r}")
    for f in ("position", "previous_digest", "time"):
        if f not in body:
            raise ValueError(f"every entry carries {f}")


def parse(key: bytes, framed: bytes) -> Entry | None:
    """The entry in ``framed`` if it is complete and its MAC verifies, else ``None``."""
    if len(framed) < _LEN.size + MAC_BYTES:
        return None
    (n,) = _LEN.unpack_from(framed)
    if n > MAX_ENTRY_BYTES or len(framed) != _LEN.size + n + MAC_BYTES:
        return None
    data, mac = framed[_LEN.size:_LEN.size + n], framed[_LEN.size + n:]
    if not hmac.compare_digest(mac, _mac(key, data)):
        return None
    try:
        body = json.loads(data)
        if not isinstance(body, dict):
            return None
    except ValueError:
        return None
    return Entry(body, framed)


def check_binding(binding: object) -> None:
    """A request binding holds identities only: the principal and two keyed digests (§14.1)."""
    if not isinstance(binding, dict) or set(binding) != {"principal", "request_ref", "request_digest"}:
        raise ValueError("a request binding is principal, request_ref and request_digest")
    for f in ("request_ref", "request_digest"):
        v = binding[f]
        if not isinstance(v, str) or len(v) != 64 or any(c not in "0123456789abcdef" for c in v):
            raise ValueError(f"{f} must be a keyed digest")


def read_frames(raw: bytes) -> tuple[list[bytes], int]:
    """Split a log file into framed records; returns them and the offset where a torn tail starts."""
    out, off = [], 0
    while off + _LEN.size <= len(raw):
        (n,) = _LEN.unpack_from(raw, off)
        end = off + _LEN.size + n + MAC_BYTES
        if n > MAX_ENTRY_BYTES or end > len(raw):
            break
        out.append(raw[off:end])
        off = end
    return out, off


def authenticated_prefix(key: bytes, frames: list[bytes]) -> list[Entry]:
    """The longest prefix of ``frames`` that is authenticated as a chain from position 1."""
    entries: list[Entry] = []
    prev = GENESIS
    for i, f in enumerate(frames, start=1):
        e = parse(key, f)
        if e is None or e.body.get("position") != i or e.body.get("previous_digest") != prev:
            break
        if "state_parts" in e.body or e.body.get("kind") == PART_KIND:
            try:
                _validate(e.body)
                if "state_parts" in e.body:
                    e = Entry({**e.body, "replayable_state": _assemble(e.body, entries)}, e.framed)
            except (ValueError, KeyError, TypeError):
                break
        entries.append(e)
        prev = e.digest
    return entries


def _assemble(body: dict, entries: list[Entry]) -> dict:
    manifest = body["state_parts"]
    positions = manifest["positions"]
    if not positions or len(positions) != manifest["count"]:
        raise ValueError("invalid operation part count")
    pieces = []
    previous = 0
    for number, position in enumerate(positions):
        if type(position) is not int or not previous < position <= len(entries):
            raise ValueError("invalid operation part position")
        part = entries[position - 1].body
        if (part["kind"], part.get("operation"), part.get("number")) != (PART_KIND, body["result_id"], number):
            raise ValueError("operation part binding mismatch")
        pieces.append(base64.b64decode(part["piece"], validate=True))
        previous = position
    state = b"".join(pieces)
    if hashlib.sha256(state).hexdigest() != manifest["digest"]:
        raise ValueError("operation state digest mismatch")
    document = json.loads(state)
    if not isinstance(document, dict):
        raise ValueError("operation state must be an object")
    return document


def _write_all(fd: int, data: bytes) -> None:
    """Write every byte or raise; ``os.write`` may write fewer bytes than asked (F-I2-05)."""
    view = memoryview(data)
    while view:
        n = os.write(fd, view)
        if n <= 0:
            raise OSError("log write made no progress")
        view = view[n:]


def _fsync_path(path: str) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


class LogCopy(Protocol):
    """A durable copy of the log. The off-site copy is a separate service (§14.3).

    ``sync`` establishes the durability of everything the copy holds (a durable-
    prefix acknowledgement); readable entries are not durable until it succeeds.
    """

    def append(self, position: int, framed: bytes) -> None: ...
    def frames(self) -> list[bytes]: ...
    def sync(self) -> None: ...


class FileLogCopy:
    """A log copy in one append-only file: the local log, or a stand-in for the off-site copy.

    ``append`` is idempotent at a position: the same bytes again succeed; other
    bytes at a held position raise ``PositionConflict``; a position beyond the
    next is refused, so ``p + 1`` is accepted only after ``p``. It returns only
    after every byte is written and ``fsync`` has succeeded, and a retry that
    finds its entry already present synchronizes again before returning, since
    an earlier attempt's durability may have failed after its bytes were written.
    """

    @classmethod
    def open_local(cls, path: str) -> "FileLogCopy":
        """Open the configured instance log, preserving a pre-unification restore log."""
        directory = os.path.dirname(os.path.abspath(path))
        parent = os.path.dirname(directory)
        os.makedirs(directory, mode=0o700, exist_ok=True)
        _fsync_path(parent)        # make the log directory's entry durable, including on retry
        legacy = os.path.join(parent, "recovery.log")
        if os.path.exists(legacy):
            try:
                os.link(legacy, path)
            except FileExistsError:
                if not os.path.samefile(legacy, path):
                    raise LogError("both local log layouts exist; reconcile before opening") from None
            local = cls(path)
            local.sync()
            os.unlink(legacy)
            _fsync_path(parent)
            return local
        return cls(path)

    def __init__(self, path: str) -> None:
        self.path = path
        self._lock = threading.Lock()
        if not os.path.exists(path):
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            os.fsync(fd)
            os.close(fd)
        # The file's directory entry is made durable on every open, so an earlier creation or
        # replacement whose directory synchronization failed is repaired (F-I6-03).
        self._sync_dir()

    def _sync_dir(self) -> None:
        dfd = os.open(os.path.dirname(os.path.abspath(self.path)), os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)

    def frames(self) -> list[bytes]:
        with open(self.path, "rb") as f:
            return read_frames(f.read())[0]

    def sync(self) -> None:
        """Establish the durability of what the copy holds: the file and its directory entry."""
        _fsync_path(self.path)
        self._sync_dir()

    def raw(self) -> bytes:
        with open(self.path, "rb") as f:
            return f.read()

    def append(self, position: int, framed: bytes) -> None:
        with self._lock:
            raw = self.raw()
            held, end = read_frames(raw)
            if position <= len(held):
                if held[position - 1] != framed:
                    raise PositionConflict(position)
                _fsync_path(self.path)           # its durability may not have been established
                return
            if position != len(held) + 1:
                raise LogError(f"position {position} before {len(held) + 1}")
            fd = os.open(self.path, os.O_WRONLY)
            try:
                os.ftruncate(fd, end)            # drop a torn tail before appending
                os.lseek(fd, end, os.SEEK_SET)
                _write_all(fd, framed)
                os.fsync(fd)
            finally:
                os.close(fd)

    def replace_from(self, position: int, frames: list[bytes]) -> None:
        """Rewrite the file as its first ``position - 1`` frames followed by ``frames``."""
        with self._lock:
            held, _ = read_frames(self.raw())
            data = b"".join(held[:position - 1] + frames)
            tmp = self.path + ".tmp"
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            try:
                _write_all(fd, data)
                os.fsync(fd)
            finally:
                os.close(fd)
            with open(tmp, "rb") as f:           # verify before it replaces the log
                if f.read() != data:
                    os.unlink(tmp)
                    raise OSError("log replacement failed verification")
            os.replace(tmp, self.path)
            dfd = os.open(os.path.dirname(os.path.abspath(self.path)), os.O_RDONLY)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)


@dataclass
class ReconcileReport:
    head: int
    copied_to_local: list[int]
    copied_to_offsite: list[int]
    local_tail_discarded: int        # bytes of an unauthenticated local tail dropped
    local_replaced_from: int | None  # first position replaced from the off-site copy


def reconcile(key: bytes, local: FileLogCopy, offsite: LogCopy | None) -> ReconcileReport:
    """Start-up steps (a)–(c) of §14.2: bring both copies to their common authenticated log.

    An entry exists if a complete, authenticated copy of it is present in either
    copy. The local tail that fails authentication is discarded only where the
    off-site copy does not hold that position, and replaced from it otherwise.
    Two different authenticated entries at one position cannot be reconciled
    and raise ``PositionConflict``.
    """
    raw = local.raw()
    local_frames, end = read_frames(raw)
    torn_bytes = len(raw) - end
    loc = authenticated_prefix(key, local_frames)
    # With the replica disabled there is one copy, and (a) and (b) apply to it alone (§14.2).
    off = authenticated_prefix(key, offsite.frames()) if offsite is not None else []
    common = 0
    for a, b in zip(loc, off):
        if a.framed != b.framed:
            raise PositionConflict(a.position)
        common += 1
    replaced_from = None
    if len(loc) < len(local_frames) or torn_bytes:
        # The local log has an unauthenticated tail after its authenticated prefix.
        if len(off) > len(loc):
            replaced_from = len(loc) + 1
        local.replace_from(len(loc) + 1, [])
    to_local = [e.position for e in off[len(loc):]]
    if to_local:
        local.replace_from(len(loc) + 1, [e.framed for e in off[len(loc):]])
    to_offsite = [e.position for e in loc[len(off):]] if offsite is not None else []
    if offsite is not None:
        for e in loc[len(off):]:
            offsite.append(e.position, e.framed)
    local.sync()                                 # what both copies hold is now durable (F-I5-02)
    if offsite is not None:
        offsite.sync()
    return ReconcileReport(head=max(len(loc), len(off)), copied_to_local=to_local,
                           copied_to_offsite=to_offsite,
                           local_tail_discarded=len(raw) - sum(len(e.framed) for e in loc),
                           local_replaced_from=replaced_from)


class RecoveryLog:
    """The log writer owned by ``upmsd`` (§3.2: no other role writes the recovery log).

    ``append`` frames the next entry, appends it locally with ``fsync``, then to
    the off-site copy. If the off-site copy does not acknowledge, the entry
    stays local and ``CopyUnavailable`` is raised; later entries queue behind it
    (``flush_pending`` sends them in order once the copy is reachable).

    ``offsite`` is ``None`` when the online replica is disabled (modes ``archive``
    and ``none``): an entry is then complete once it is durable locally, nothing
    is ever pending, and ``flush_pending`` has nothing to send (D4 0.48 §14.2).
    """

    def __init__(self, key: bytes, local: FileLogCopy, offsite: LogCopy | None) -> None:
        self.key = key
        self.local = local
        self.offsite = offsite
        self._lock = threading.Lock()
        entries = authenticated_prefix(key, local.frames())
        if len(entries) != len(local.frames()):
            raise LogError("unauthenticated local entries: run reconcile first")
        # Readable is not durable (F-I5-02): an append whose synchronization failed before a
        # restart left bytes that read back. Both copies are synchronized before their heads
        # are trusted; if the off-site copy cannot be, every entry counts as pending until it is.
        local.sync()
        self._head = len(entries)
        self._last_digest = entries[-1].digest if entries else GENESIS
        if offsite is None:
            self._offsite_head = self._head
            return
        try:
            offsite.sync()
            self._offsite_head = len(authenticated_prefix(key, offsite.frames()))
        except (CopyUnavailable, OSError):
            self._offsite_head = 0

    def configure_offsite(self, copy: LogCopy | None, *, verified_head: int = 0) -> None:
        with self._lock:
            self.offsite = copy
            self._offsite_head = verified_head if copy is not None else self._head

    def reconcile_offsite(self, copy: LogCopy) -> None:
        with self._lock:
            report = reconcile(self.key, self.local, copy)
            self._reload()
            self.offsite = copy
            self._offsite_head = report.head

    @property
    def head(self) -> int:
        return self._head

    @property
    def pending(self) -> list[int]:
        if self.offsite is None:
            return []
        return list(range(self._offsite_head + 1, self._head + 1))

    def entries(self) -> list[Entry]:
        return authenticated_prefix(self.key, self.local.frames())

    def _reload(self) -> None:
        """Re-establish the head from the local copy after an uncertain append (F-I4-02).

        The local copy's authenticated prefix is what exists; it is synchronized
        before the head moves past an entry whose durability was uncertain.
        """
        self.local.sync()
        entries = authenticated_prefix(self.key, self.local.frames())
        self._head = len(entries)
        self._last_digest = entries[-1].digest if entries else GENESIS

    def append(self, body: dict, *, flush: bool = True) -> Entry:
        """Append locally (durably); then, unless ``flush`` is false, send pending entries off-site."""
        with self._lock:
            entry = frame(self.key, {**body, "position": self._head + 1,
                                     "previous_digest": self._last_digest})
            try:
                self.local.append(entry.position, entry.framed)
            except BaseException:
                try:
                    self._reload()
                except OSError:
                    pass                          # still uncertain; the next call reloads again
                raise
            self._head, self._last_digest = entry.position, entry.digest
            if self.offsite is None:
                self._offsite_head = self._head  # one copy: local durability completes it
        if flush:
            self.flush_pending()
        return entry

    def prepare_operation(self, body: dict, hook) -> dict:
        """Durably append any parts before the caller admits the operation entry."""
        # Account for framing and the position and digest added by append().
        if len(canonical.dumps(body)) <= INLINE_OPERATION_BYTES:
            return body
        state = canonical.dumps(body["replayable_state"])
        compact = {key: value for key, value in body.items() if key != "replayable_state"}
        positions = []
        digest = hashlib.sha256(state).hexdigest()
        for number, start in enumerate(range(0, len(state), PART_BYTES)):
            piece = base64.b64encode(state[start:start + PART_BYTES]).decode("ascii")
            part = self.append({"kind": PART_KIND, "operation": body["result_id"], "number": number,
                                "piece": piece, "time": body["time"]}, flush=False)
            self.flush_pending(through=part.position)
            positions.append(part.position)
            hook("recovery_log.after_operation_part")
        compact["state_parts"] = {"positions": positions, "count": len(positions), "digest": digest}
        return compact

    def flush_pending(self, *, through: int | None = None) -> None:
        """Send queued entries to the off-site copy in position order; raises ``CopyUnavailable``."""
        with self._lock:
            if len(authenticated_prefix(self.key, self.local.frames())) != self._head:
                self._reload()                    # an uncertain append left an entry in the file
            if self.offsite is None:
                self._offsite_head = self._head
                return
            frames = self.local.frames()
            deadline = time.monotonic() + COPY_DEADLINE
            append_until = getattr(self.offsite, "append_until", None)
            end = self._head if through is None else min(through, self._head)
            for pos in range(self._offsite_head + 1, end + 1):
                if append_until is None:
                    self.offsite.append(pos, frames[pos - 1])
                else:
                    append_until(pos, frames[pos - 1], deadline)
                self._offsite_head = pos

    def resolved(self) -> dict[int, Entry]:
        """Operation-entry positions mapped to the decision entry that resolves them."""
        out = {}
        for e in self.entries():
            if e.body["kind"] in DECISION_KINDS:
                if e.body["decides"] in out:
                    raise LogError(f"entry {e.body['decides']} decided twice")
                out[e.body["decides"]] = e
        return out
