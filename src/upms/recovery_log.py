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
from contextlib import ExitStack, contextmanager, nullcontext, suppress
from dataclasses import dataclass
from typing import Protocol

from . import canonical, crypto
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


class LogError(UpmsError):
    """A log copy is inconsistent in a way reconciliation may not repair: ``recovery_log_unavailable`` with its reason,
    wherever the log is required (F-B59-03). It does not pass by itself, unlike ``CopyUnavailable``."""

    def __init__(self, *_, copy="local", reason="invalid_chain"):
        super().__init__("recovery_log_unavailable", reason=reason)
        self.copy = copy
        self.reason = reason


class CopyUnavailable(UpmsError):
    """A copy of the log does not work now: the off-site one did not acknowledge within its deadline, or the disk of the
    local one failed. It says so where it happens, so that no caller guesses it from an ``OSError`` of its own
    (F-B48-04 to -06). It is ``recovery_log_unavailable``, whose fields a request adds (D4 §14.2)."""

    def __init__(self, *_, copy="offsite", reason="unreachable") -> None:
        super().__init__("recovery_log_unavailable")
        self.copy, self.reason = copy, reason


@contextmanager
def _local_io():
    """The files of the local copy. An operation that fails leaves open what the copy holds."""
    try:
        yield
    except OSError as error:
        raise CopyUnavailable(copy="local", reason="io_error") from error


@contextmanager
def _opened(path, mode="rb"):
    """A file of the local copy. What fails between its opening and its close keeps its own name, also when the close
    fails after it (F-B59-02)."""
    with _local_io():
        file = open(path, mode)
    try:
        yield file
    except BaseException:
        with suppress(OSError):
            file.close()
        raise
    with _local_io():
        file.close()


class PositionConflict(LogError):
    """A copy holds different authenticated bytes at a position."""

    def __init__(self, *args, copy="local_and_offsite"):
        super().__init__(*args, copy=copy, reason="log_conflict")


def refusal(error):
    """The refusal of the start and the restore, which names the copy and the reason."""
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
    """Split a log file into framed records; returns them and the offset where a torn tail starts. Only an append that
    never completed is a torn tail: an incomplete length, or an admissible one whose frame is incomplete (F-R6R-01).
    Any other rest is the last record. No key authenticates it, so no reader takes the log for a shorter one (F-B62-01)."""
    out, off = [], 0
    while off + _LEN.size <= len(raw):
        (n,) = _LEN.unpack_from(raw, off)
        end = off + _LEN.size + n + MAC_BYTES
        if n > MAX_ENTRY_BYTES:
            end = len(raw)
        elif end > len(raw):
            break
        out.append(raw[off:end])
        off = end
    return out, off


def floor(conn, tenant) -> int:
    """The last position that the canonical store names. A log that ends before it is damaged (F-B62-01)."""
    return conn.execute("SELECT greatest(0, (SELECT max(log_position) FROM canonical.idempotency WHERE tenant_id = %(t)s),"
                        " (SELECT max(log_position_applied) FROM canonical.restore_record WHERE tenant_id = %(t)s),"
                        " (SELECT max(log_head) FROM upms_meta.restore_state WHERE tenant_id = %(t)s))",
                        {"t": tenant}).fetchone()[0]


def authenticated_prefix(key: bytes, frames: list[bytes], *, materialize=True) -> list[Entry]:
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
                    state = _assemble(e.body, len(entries), lambda pos: entries[pos - 1].body)
                    if materialize:
                        e = Entry({**e.body, "replayable_state": state}, e.framed)
            except (ValueError, KeyError, TypeError):
                break
        entries.append(e)
        prev = e.digest
    return entries


def _assemble(body: dict, previous_count: int, part_at) -> dict:
    manifest = body["state_parts"]
    positions = manifest["positions"]
    if not positions or len(positions) != manifest["count"]:
        raise ValueError("invalid operation part count")
    pieces = []
    previous = 0
    for number, position in enumerate(positions):
        if type(position) is not int or not previous < position <= previous_count:
            raise ValueError("invalid operation part position")
        part = part_at(position)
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
    def trim(self, head: int, observed: bytes) -> None: ...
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
    @_local_io()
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

    # Entered around the write of each entry: a serving instance's fence refuses it there, once its serving
    # session is lost (§5.4). The file itself cannot refuse.
    while_serving = nullcontext

    def require_serving(self):
        """Admit one off-site entry. The socket transport also checks each partial send."""
        with self.while_serving():
            pass

    @_local_io()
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
        _fsync_path(os.path.dirname(os.path.abspath(self.path)))

    @_local_io()
    def frames(self) -> list[bytes]:
        with open(self.path, "rb") as f:
            return read_frames(f.read())[0]

    @_local_io()
    def sync(self) -> None:
        """Establish the durability of what the copy holds: the file and its directory entry."""
        _fsync_path(self.path)
        self._sync_dir()

    @_local_io()
    def raw(self) -> bytes:
        with open(self.path, "rb") as f:
            return f.read()

    def append(self, position: int, framed: bytes) -> None:
        # ``while_serving`` is the caller's: what fails there is no fault of these files.
        with self._lock:
            raw = self.raw()
            held, end = read_frames(raw)
            if position <= len(held):
                if held[position - 1] != framed:
                    raise PositionConflict(position)
                with _local_io():
                    _fsync_path(self.path)       # its durability may not have been established
                return
            if position != len(held) + 1:
                raise LogError(f"position {position} before {len(held) + 1}")
            with _opened(self.path, "r+b") as file:
                fd = file.fileno()
                with self.while_serving(), _local_io():
                    crypto.admit()               # its last wait is over; what was admitted may finish (D4 §15)
                    os.ftruncate(fd, end)        # drop a torn tail before appending
                    os.lseek(fd, end, os.SEEK_SET)
                    _write_all(fd, framed)
                with _local_io():
                    os.fsync(fd)

    @_local_io()
    def replace_from(self, position: int, frames: list[bytes], *, expected: bytes | None = None) -> None:
        """Rewrite the file as its first ``position - 1`` frames followed by ``frames``."""
        with self._lock:
            raw = self.raw()
            if expected is not None and raw != expected:
                raise LogError("local copy changed during repair")
            self._replace(b"".join(read_frames(raw)[0][:position - 1] + frames))

    @_local_io()
    def trim(self, head: int, observed: bytes) -> None:
        """Discard the checked, unproved suffix at the request of the serving log writer."""
        with self._lock:
            raw = self.raw()
            held, end = read_frames(raw)
            if not 0 <= head < len(held) or hashlib.sha256(raw[:end]).digest() != observed:
                raise LogError("off-site copy changed during repair", copy="offsite")
            self._replace(b"".join(held[:head]))

    def _replace(self, data: bytes) -> None:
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
        self._sync_dir()


@dataclass
class ReconcileReport:
    head: int
    digest: str
    copied_to_local: list[int]
    copied_to_offsite: list[int]
    local_tail_discarded: int        # bytes of an unauthenticated local tail dropped
    local_replaced_from: int | None  # first position replaced from the off-site copy


def _held(key, prefix, *copies):
    """``prefix`` with the entries after it that either copy holds: a break in one is no end if the other has the entry."""
    frames = [entry.framed for entry in prefix]
    last = prefix[-1].digest if prefix else GENESIS
    while True:
        here = {copy[len(frames)] for copy in copies if len(copy) > len(frames)}
        fitting = [entry for entry in (parse(key, framed) for framed in here) if entry is not None
                   and (entry.body.get("position"), entry.body.get("previous_digest")) == (len(frames) + 1, last)]
        if len(fitting) != 1:                        # nothing more, or two entries of one position
            break
        frames.append(fitting[0].framed)
        last = fitting[0].digest
    return authenticated_prefix(key, frames) if len(frames) > len(prefix) else prefix


def reconcile(key: bytes, local: FileLogCopy, offsite: LogCopy | None, *, known: int = 0,
              known_digest: str | None = None) -> ReconcileReport:
    """Start-up steps (a)–(c) of §14.2: bring both copies to their common authenticated log.

    An entry exists if a complete, authenticated copy of it is present in either
    copy. The local tail that fails authentication is discarded only where the
    off-site copy does not hold that position, and replaced from it otherwise.
    Two different authenticated entries at one position cannot be reconciled
    and raise ``PositionConflict``. The store names ``known`` entries, or a running
    writer has seen them: if neither copy holds them all, nothing is discarded.
    """
    raw = local.raw()
    local_frames, end = read_frames(raw)
    torn_bytes = len(raw) - end
    loc = authenticated_prefix(key, local_frames)
    # With the replica disabled there is one copy, and (a) and (b) apply to it alone (§14.2).
    off_frames = offsite.frames() if offsite is not None else []
    off = authenticated_prefix(key, off_frames)
    longest = _held(key, max((loc, off), key=len), local_frames, off_frames)
    if len(longest) < known:
        raise LogError(reason="invalid_chain")
    if known and known_digest is not None and longest[known - 1].digest != known_digest:
        raise PositionConflict(known)
    for a, b in zip(loc, off):
        if a.framed != b.framed:
            raise PositionConflict(a.position)
    # A break is no license to drop an individually authenticated frame after it.
    for held, prefix in ((local_frames, loc), (off_frames, off)):
        for framed in held[len(prefix):]:
            if (entry := parse(key, framed)) is not None:
                position = entry.body.get("position")
                if not (type(position) is int and 0 < position <= len(longest)
                        and longest[position - 1].framed == framed):
                    raise PositionConflict(position)
    local_tail = len(loc) < len(local_frames) or torn_bytes
    to_local = longest[len(loc):]
    if to_local or local_tail:
        with local.while_serving():
            local.replace_from(len(loc) + 1, [e.framed for e in to_local], expected=raw)
            local.sync()
    else:
        local.sync()
    to_offsite = [e.position for e in longest[len(off):]] if offsite is not None else []
    if offsite is not None:
        if len(off) < len(off_frames):
            if not to_offsite:
                raise LogError(copy="offsite")
            local.require_serving()
            offsite.trim(len(off), hashlib.sha256(b"".join(off_frames)).digest())
        for e in longest[len(off):]:
            local.require_serving()
            offsite.append(e.position, e.framed)
        offsite.sync()
    return ReconcileReport(head=len(longest), digest=longest[-1].digest if longest else GENESIS,
                           copied_to_local=[e.position for e in to_local],
                           copied_to_offsite=to_offsite,
                           local_tail_discarded=len(raw) - sum(len(e.framed) for e in loc),
                           local_replaced_from=len(loc) + 1 if local_tail and to_local else None)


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

    def __init__(self, key: bytes, local: FileLogCopy, offsite: LogCopy | None, *,
                 known: int = 0, known_digest: str | None = None) -> None:
        self.key = key
        self.local = local
        self.offsite = offsite
        self.hook = lambda _: None
        self.on_copy_failure = lambda: None
        self._lock = threading.Lock()
        self._attempts = {}
        self._uncertain = None                    # the entry whose local append may have failed or not
        self._damaged = False
        frames = local.frames()
        entries = authenticated_prefix(key, frames, materialize=False)
        if not known <= len(entries) == len(frames):
            raise LogError("missing or unauthenticated local entries: run reconcile first")
        if known and known_digest is not None and entries[known - 1].digest != known_digest:
            raise PositionConflict(known)
        # Readable is not durable (F-I5-02): an append whose synchronization failed before a
        # restart left bytes that read back. Both copies are synchronized before their heads
        # are trusted; if the off-site copy cannot be, every entry counts as pending until it is.
        local.sync()
        self._index(entries)
        if offsite is None:
            self._offsite_head = self._head
            return
        try:
            offsite.sync()
            self._offsite_head = self._prove_copy(self._offsite_frames(offsite), min_head=known)
        except CopyUnavailable:
            self._offsite_head = 0

    def configure_offsite(self, copy: LogCopy | None, *, verified_head: int = 0) -> None:
        with self._lock:
            self.offsite = copy
            self._offsite_head = verified_head if copy is not None else self._head

    def reconcile_offsite(self, copy: LogCopy) -> None:
        with self._lock:
            report = reconcile(self.key, self.local, copy, known=self._head, known_digest=self._last_digest)
            self._reload(known=report.head)
            self._prove_copy(self._offsite_frames(copy), min_head=report.head)
            self.offsite = copy
            self._offsite_head = report.head
            self._damaged = False

    @property
    def head(self) -> int:
        return self._head

    @property
    def size(self) -> int:
        """The bytes of its entries, without the file."""
        return self._offsets[-1]

    @property
    def frontier(self):
        """Local positions for validating an observation, without waiting for the log copy."""
        if not self._uncertain:
            return self._head, self._last_digest, self._offsite_head

    @property
    def repair_needed(self):
        return self._damaged

    @property
    def pending(self) -> list[int]:
        if self.offsite is None:
            return []
        return list(range(self._offsite_head + 1, self._head + 1))

    def durable_heads(self) -> tuple[int, int]:
        """Capture the local and independently acknowledged second-copy positions."""
        with self._lock:
            if self._damaged:
                raise self._damage()
            return self._head, self._offsite_head if self.offsite is not None else 0

    def entries(self) -> list[Entry]:
        """Every entry. A chain that breaks off is damaged, and never passes for the whole log."""
        head = self._head
        frames = self.local.frames()
        entries = authenticated_prefix(self.key, frames)
        if not head <= len(entries) == len(frames):
            raise self._damage()
        return entries

    def _prove_local(self):
        entries = self.entries()
        if self._head and entries[self._head - 1].digest != self._last_digest:
            raise self._damage()
        return entries

    def _offsite_frames(self, copy):
        try:
            return copy.frames()
        except LogError:
            self._damage()
            raise

    def _prove_copy(self, frames, *, min_head, local=None):
        remote = authenticated_prefix(self.key, frames)
        local = self._prove_local() if local is None else local
        common = min(len(remote), len(local))
        if common and remote[common - 1].digest != local[common - 1].digest:
            self._damage()
            raise PositionConflict(common)
        if not min_head <= len(remote) == len(frames) <= len(local):
            raise self._damage()
        return len(remote)

    def prove_offsite(self, copy, position, digest, required):
        acknowledged = min(required, self._offsite_head)
        try:
            frames = self._offsite_frames(copy)
            # Status may sample the acknowledged prefix while the next send still owns the writer lock.
            local = self.entries()
            if position and (len(local) < position or local[position - 1].digest != digest):
                raise self._damage()
            return self._prove_copy(frames, min_head=acknowledged, local=local) >= required
        except LogError:
            return False

    def _damage(self):
        """Proved damage: nothing more is written before the log has been read as whole (F-B62-01)."""
        self._damaged = True
        return LogError(reason="invalid_chain")

    def _settled(self, *, reprove=True):
        """Before each write."""
        if self._damaged:
            if self.offsite is None:
                self._prove_local()
            else:
                if not reprove:
                    raise self._damage()  # admission under the canonical commit lock cannot wait for off-site I/O
                self._prove_copy(self._offsite_frames(self.offsite), min_head=self._offsite_head)
                self.offsite.sync()
            self._damaged = False
        if self._uncertain:
            self._reload()

    def entry(self, position):
        offsets = self._offsets
        if not 0 < position < len(offsets):
            return None
        with _opened(self.local.path) as file:
            def read(pos):
                parsed = parse(self.key, self._frame_at(file, offsets, pos))
                if parsed is None or parsed.position != pos:
                    raise self._damage()
                return parsed

            entry = read(position)
            if "state_parts" in entry.body:
                state = _assemble(entry.body, position - 1, lambda pos: read(pos).body)
                return Entry({**entry.body, "replayable_state": state}, entry.framed)
            return entry

    @staticmethod
    @_local_io()
    def _frame_at(file, offsets, pos):
        file.seek(offsets[pos - 1])
        return file.read(offsets[pos] - offsets[pos - 1])

    @staticmethod
    def _reference(binding):
        return binding["principal"], binding["request_ref"]

    def pending_position(self, principal, reference):
        # Capture calls this with the commit lock held. It must never wait on
        # a copy or parse unrelated operation parts. ``_reload`` renews the index before it clears the
        # uncertain entry, so that entry is read first.
        entry = self._uncertain
        if (entry is not None and entry.body["kind"] in OPERATION_KINDS
                and self._reference(entry.body["request_binding"]) == (principal, reference)):
            raise CopyUnavailable(copy="local", reason="io_error")
        return next(iter(self._pending_operations.get((principal, reference), ())), None)

    def unresolved_positions(self):
        return sorted(pos for positions in self._pending_operations.copy().values() for pos in positions)

    def _record(self, entry, pending, references, decisions):
        body = entry.body
        if body["kind"] in OPERATION_KINDS:
            ref = self._reference(body["request_binding"])
            pending[ref] = (*pending.get(ref, ()), entry.position)
            references[entry.position] = ref
        elif body["kind"] in DECISION_KINDS:
            pos = body["decides"]
            duplicate = pos in decisions
            decisions[pos] = entry
            ref = references.pop(pos, None)
            if ref is not None:
                rest = tuple(p for p in pending[ref] if p != pos)
                if rest:
                    pending[ref] = rest
                else:
                    del pending[ref]
            return duplicate
        return False

    def _index(self, entries):
        pending, references, decisions = {}, {}, {}
        offsets = [0]
        duplicate = False
        for entry in entries:
            offsets.append(offsets[-1] + len(entry.framed))
            duplicate |= self._record(entry, pending, references, decisions)
        self._offsets = offsets
        self._pending_operations = pending
        self._pending_bindings = references
        self._decisions, self._duplicate_decision = decisions, duplicate
        self._head = len(entries)
        self._last_digest = entries[-1].digest if entries else GENESIS

    def _reload(self, *, known: int = 0) -> None:
        """Re-establish the head from the local copy after an uncertain append (F-I4-02).

        The local copy's authenticated prefix is what exists; it is synchronized
        before the head moves past an entry whose durability was uncertain.
        """
        raw = self.local.raw()
        frames, end = read_frames(raw)
        entries = authenticated_prefix(self.key, frames, materialize=False)
        if (not max(self._head, known) <= len(entries) == len(frames)
                or self._head and entries[self._head - 1].digest != self._last_digest):
            raise self._damage()
        if self._uncertain is not None:
            # A failed local write was never eligible for the off-site copy. Keep the
            # known prefix and settle only the position that this writer attempted.
            if (len(entries) > self._head and
                    (len(entries) != self._uncertain.position or entries[-1].framed != self._uncertain.framed)):
                raise self._damage()
        with self.local.while_serving():             # whoever settles changes the files only as a writer may (§5.4)
            if self._uncertain is not None and end != len(raw):
                self.local.replace_from(len(entries) + 1, [], expected=raw)
            self.local.sync()
        self._index(entries)
        self._uncertain = None

    def settle(self) -> None:
        """Show whether the entry of an uncertain append exists, before a request asks for its own (D4 §6.2)."""
        with self._lock:
            if self._uncertain:
                self._reload()

    def append(self, body: dict, *, flush: bool = True, admission=None, check=None) -> Entry:
        """Append locally (durably); then, unless ``flush`` is false, send pending entries off-site."""
        with self._lock, ExitStack() as guarded:
            self._settled(reprove=flush)
            if self._head:                      # nothing is written behind a damaged entry
                with _opened(self.local.path) as file:
                    if hashlib.sha256(self._frame_at(file, self._offsets, self._head)).hexdigest() != self._last_digest:
                        raise self._damage()
            self.hook("log.before_local_append")
            if check is not None:
                guarded.enter_context(check())
            if admission is not None:
                body = {**body, "admitted_at": admission()}
            entry = frame(self.key, {**body, "position": self._head + 1,
                                     "previous_digest": self._last_digest})
            if body["kind"] in DECISION_KINDS:          # it states what happened (D4 §15)
                guarded.enter_context(crypto.apart())
            try:
                self.local.append(entry.position, entry.framed)
            except BaseException:
                self._uncertain = entry
                try:
                    self._reload()
                except CopyUnavailable:
                    pass                          # still uncertain; the next call reloads again
                raise
            self._offsets.append(self._offsets[-1] + len(entry.framed))
            self._duplicate_decision |= self._record(
                entry, self._pending_operations, self._pending_bindings, self._decisions)
            self._head, self._last_digest = entry.position, entry.digest
            if self.offsite is None:
                self._offsite_head = self._head  # one copy: local durability completes it
            self.hook("log.after_local_append")
        if flush:
            self.flush_pending()
        return entry

    def retry_operation(self, binding, takes=lambda at: True):
        """What an earlier try made for the entry, if its parts are there and ``takes`` still has time for it."""
        attempt = self._attempts.get(self._reference(binding))
        if attempt is None:
            return None
        body, positions, started = attempt
        if positions:
            # The last part may have failed. Its place then holds nothing, or another entry.
            part = self.entry(positions[-1])
            if part is None or (part.body.get("operation"), part.body.get("number")) != (
                    body["result_id"], len(positions) - 1):
                positions.pop()
        if not positions:
            self.finish_preparation(binding)
            return None                          # nothing of it is there, so it reserves nothing (F-B40-03)
        if body["request_binding"] != binding:
            raise UpmsError("idempotency_conflict")
        if not takes(started):
            self.finish_preparation(binding)
            return None                          # it is made anew: a kept body renews nothing (D4 §15)
        crypto.admit(started)
        return body

    def finish_preparation(self, binding):
        self._attempts.pop(self._reference(binding), None)

    def prepare_operation(self, body: dict, hook) -> dict:
        """Durably append any parts before the caller admits the operation entry."""
        # Account for framing and the position and digest added by append().
        if len(canonical.dumps(body)) <= INLINE_OPERATION_BYTES:
            return body
        state = canonical.dumps(body["replayable_state"])
        compact = {key: value for key, value in body.items() if key != "replayable_state"}
        reference = self._reference(body["request_binding"])
        # Until the operation entry is there, a repeat after any failure goes on with these parts.
        _, positions, _ = self._attempts.setdefault(reference, (body, [], crypto.started()))
        digest = hashlib.sha256(state).hexdigest()
        if self._head > self._offsite_head:
            self.flush_pending()
        for number, start in enumerate(range(len(positions) * PART_BYTES, len(state), PART_BYTES),
                                       start=len(positions)):
            piece = base64.b64encode(state[start:start + PART_BYTES]).decode("ascii")
            positions.append(self._head + 1)
            positions[-1] = self.append({"kind": PART_KIND, "operation": body["result_id"], "number": number,
                                         "piece": piece, "time": body["time"]}, flush=False).position
            self.flush_pending(through=positions[-1])
            hook("recovery_log.after_operation_part")
        compact["state_parts"] = {"positions": positions, "count": len(positions), "digest": digest}
        return compact

    def flush_pending(self, *, through: int | None = None) -> None:
        """Send queued entries to the off-site copy in position order; raises ``CopyUnavailable``."""
        with self._lock, crypto.apart():
            self._settled()
            if self.offsite is None:
                self._offsite_head = self._head
                return
            deadline = time.monotonic() + COPY_DEADLINE
            append_until = getattr(self.offsite, "append_until", None)
            end = self._head if through is None else min(through, self._head)
            if self._offsite_head < end:
                with _opened(self.local.path) as file:
                    previous = (hashlib.sha256(self._frame_at(file, self._offsets, self._offsite_head)).hexdigest()
                                if self._offsite_head else GENESIS)
                    for pos in range(self._offsite_head + 1, end + 1):
                        framed = self._frame_at(file, self._offsets, pos)
                        entry = parse(self.key, framed)
                        if entry is None or entry.position != pos or entry.body["previous_digest"] != previous:
                            raise self._damage()
                        try:
                            self.hook("log.before_offsite_send")
                            self.local.require_serving()
                            if append_until is None:
                                self.offsite.append(pos, framed)
                            else:
                                append_until(pos, framed, deadline)
                            self.hook("log.drop_offsite_ack")
                        except Exception as error:
                            self.on_copy_failure()
                            if isinstance(error, LogError):
                                self._damage()
                                if isinstance(error, PositionConflict):
                                    self._prove_copy(self._offsite_frames(self.offsite), min_head=self._offsite_head)
                            raise
                        previous = entry.digest
                        self._offsite_head = pos
                        self.hook("log.after_offsite_ack")

    def resolved(self) -> dict[int, Entry]:
        """Operation-entry positions mapped to the decision entry that resolves them."""
        if self._duplicate_decision:
            raise LogError("entry decided twice")
        return self._decisions.copy()
