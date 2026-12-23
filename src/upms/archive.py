"""Portable archives: the recovery kit, the build, the format and validation.

D4 0.48 §14.5 ("Archive content and cut", the format of §22), §14.4 step 1 and
§15 (recovery key pair and archive signing key); core 6.29 §12.7.

**Kit.** Enabling archives generates an X25519 recovery key pair (``age``) and
an Ed25519 archive signing key. The kit is the recovery private key, the
signing public key and the instance identity; it is shown to the owner once and
never stored by UPMS (BK-8). Archives are encrypted to the public half, so the
writer runs unattended without the secret that reads them.

**Admission and lifetime.** Before anything is staged, and again before each
write, the build checks the instance's allocation and the host volume against
the reserve (``Admission``; D4 §16). The checks observe space; they do not
reserve it, so a concurrent writer can still consume space between a check and
its write (reading I-31). The build checks that its deadline has not passed and
that its pin's session still holds the pin (``_check_deadline``) at each of these
boundaries, and only there: before each ``pg_dump``, before each payload read,
before the key export, before the configuration read, before the key part's
write, before the prefix wait, before the log part's write, before step 5, before
compression, before encryption, before the final file, and when the build ends.
A call already running at the deadline (a dump, a read, a write, a query) is not
interrupted; the build stops at the next boundary (reading I-20, F-I5U-05).

**Build** (``build``), in §14.5's five steps:

1. *Database*: a repeatable-read, read-only transaction exports its snapshot;
   the tenant's ``last_position`` visible to it is the **cut** ``c``. ``pg_dump``
   writes the data of every canonical table and of ``upms_meta.tenant`` at that
   snapshot (data only; the schema is recreated by the migrations of the
   manifest's schema version). Serving-plane tables are left out.
2. *Payloads*: every payload object referenced by an event in the snapshot,
   except those of tombstoned units, read through the object store with its
   digest check. An **archive pin** (``upms_meta.archive_pin``) is held from
   before the snapshot until the build ends, by a session advisory lock of the
   build's own connection; purge and key destruction must defer removals while
   it is held (``pinned``). A referenced
   object that is missing all the same fails the build with
   ``archive_failed{incomplete}``, and nothing is published.
3. *Keys*: the scope keys every scope and live key-inventory row names, the log
   key and the archive signing private key, encrypted to the recovery key in
   memory before the part is written (``keys/keys.json.age``), so no unwrapped
   key is ever in staging. The key inventory itself (wrapped data keys) is in
   the database part.
4. *Log*: a **decision-closed prefix** ``P`` (SC-D443-01, F-D444-01): ``P = H``
   is set before any wait; the writer waits for the decisions of the operation
   entries at or before ``P``, raises ``P`` to the highest decision received
   and repeats, until the prefix closes or the deadline (10 min) passes. At
   expiry ``P`` is frozen and ``undecided`` lists every operation entry at or
   before ``P`` without a decision at or before ``P``. The closure is ``closed``
   or ``undecided`` with those positions.
5. *Configuration*: the backup-configuration revisions at the cut and the
   instance identity.

**Format.** The parts form a tar stream with ``manifest.json`` first, then
``db/``, ``payloads/``, ``keys/``, ``log/`` and ``config/``; it is compressed with
zstd (level 3) and encrypted with ``age`` to the recovery public key. The outer
file is::

    b"UPMSARC1\\n" + header JSON + b"\\n" + age ciphertext + signature (64 bytes) + b"UPMSSIG1"

The header names only the format and the archive identity. The Ed25519
signature covers ``b"upms/archive/v1|" + archive identity + SHA-256(ciphertext)``,
so a target or provider cannot alter or forge an archive undetected. It proves
no freshness (§14.5).

**Validation** (``validate``), in §14.4 step 1's order: the outer signature
against the kit (``archive_signature_invalid``); decryption with the recovery
private key (``recovery_key_mismatch``); the manifest's archive identity and
instance against the outer identity and the kit (``archive_identity_mismatch``);
every part's digest and the presence of every required part
(``archive_failed{verification_failed}``, reading I-17). Discovery applies the
whole of it to every candidate.
"""
from __future__ import annotations

import datetime as _dt
import errno
import hashlib
import json
import os
import re
import secrets
import shutil
import stat
import subprocess
import tarfile
import time
from dataclasses import dataclass, field, replace
from contextlib import ExitStack, contextmanager, nullcontext
from io import BufferedReader, RawIOBase, TextIOWrapper
from typing import Callable

import psycopg
import pyrage
import zstandard
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from pyrage import x25519

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import crypto, recovery_log as rl
from .capture import parse_payload_ref
from .db import migrate
from .errors import UpmsError
from .objectstore import ObjectStore, ObjectUnavailable

FORMAT = 1
MAGIC = b"UPMSARC1\n"
TRAILER = b"UPMSSIG1"
SIG_BYTES = 64
MAX_HEADER = 4096
ZSTD_LEVEL = 3                       # §22
PIN_SECONDS = 2 * 3600               # §14.5 step 2, initial default
PREFIX_DEADLINE_SECONDS = 600        # §14.5 step 4, initial default
KEYS_PART = "keys/keys.json.age"     # encrypted to the recovery key on its own (F-I5B-03)
_DB_DUMP_PARTS = ("db/canonical.dump", "db/tenant.dump")
REQUIRED_PARTS = (*_DB_DUMP_PARTS, KEYS_PART, "log/log.bin",
                  "config/backup_config.json", "config/instance.json")
_ARCHIVE_ID = re.compile(r"^[0-9a-f]{32}$")
NAME = re.compile(r"^upms-(?P<instance>[A-Za-z0-9-]{1,64})-(?P<ts>\d{8}T\d{6}Z)-(?P<id8>[0-9a-f]{8})\.upmsarc$")
_PAYLOAD = re.compile(r"^payloads/[a-z2-7]{26}$")
SIGNING_SECRET = "archive/signing_key"


def _sign_message(archive_id: str, ciphertext_digest: bytes) -> bytes:
    return b"upms/archive/v1|" + archive_id.encode("ascii") + ciphertext_digest


def new_archive_id() -> str:
    return secrets.token_hex(16)


def archive_name(instance: str, created: _dt.datetime, archive_id: str) -> str:
    """``upms-⟨instance⟩-⟨UTC yyyymmddThhmmssZ⟩-⟨first 8 hex digits⟩.upmsarc`` (§14.5)."""
    name = f"upms-{instance}-{created.astimezone(_dt.timezone.utc):%Y%m%dT%H%M%SZ}-{archive_id[:8]}.upmsarc"
    if NAME.fullmatch(name) is None:
        raise ValueError("an instance identity is 1 to 64 letters, digits and hyphens")
    return name


def name_time(name: str) -> _dt.datetime | None:
    m = NAME.fullmatch(name)
    if m is None:
        return None
    try:                            # a name is an untrusted hint: an impossible date is no date
        return _dt.datetime.strptime(m["ts"], "%Y%m%dT%H%M%SZ").replace(tzinfo=_dt.timezone.utc)
    except ValueError:
        return None


# ==================================================================== the kit (§15)

@dataclass(frozen=True)
class Kit:
    """What the owner keeps: the recovery private key, the signing public key, the instance."""

    instance: str
    recovery_identity: str           # AGE-SECRET-KEY-1…
    signing_public_key: str          # 64 hex digits (Ed25519 raw public key)

    @property
    def recovery_recipient(self) -> str:
        return str(x25519.Identity.from_str(self.recovery_identity).to_public())

    def dumps(self) -> str:
        return ("UPMS recovery kit, format 1\n"
                "Keep this offline. With an archive of this instance it opens every record in it.\n"
                f"instance: {self.instance}\n"
                f"recovery-key: {self.recovery_identity}\n"
                f"signing-public-key: {self.signing_public_key}\n")

    @classmethod
    def parse(cls, text: str) -> "Kit":
        fields = {}
        for line in text.splitlines():
            k, sep, v = line.partition(": ")
            if sep and k in ("instance", "recovery-key", "signing-public-key"):
                if k in fields:
                    raise ValueError(f"the kit names {k} twice")
                fields[k] = v.strip()
        if set(fields) != {"instance", "recovery-key", "signing-public-key"}:
            raise ValueError("a kit names the instance, the recovery key and the signing public key")
        kit = cls(fields["instance"], fields["recovery-key"], fields["signing-public-key"])
        x25519.Identity.from_str(kit.recovery_identity)                 # well formed
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(kit.signing_public_key))
        return kit


def generate_kit(instance: str) -> tuple[Kit, bytes]:
    """A new recovery key pair and archive signing key: (the kit, the signing private key)."""
    identity = x25519.Identity.generate()
    signing = Ed25519PrivateKey.generate()
    public = signing.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    raw = signing.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                                serialization.NoEncryption())
    return Kit(instance, str(identity), public.hex()), raw


def signing_public_hex(signing_private: bytes) -> str:
    return Ed25519PrivateKey.from_private_bytes(signing_private).public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


# ==================================================================== the archive pin (§14.5 step 2)

def pin_lock_key(archive_id: str) -> int:
    return int(archive_id[:15], 16)            # 60 bits: a positive bigint advisory-lock key


def pinned(conn: psycopg.Connection, tenant_id: str) -> bool:
    """Whether an open build pins the tenant's payloads and key versions now.

    Purge and key destruction call this before removing a payload object or a key
    version, and defer while it holds. A pin holds exactly while its build's session
    holds the pin's advisory lock, so it cannot outlive a crashed build. If that session
    is lost, the pin lapses while the build may still be running; the build sees this at
    its next check and stops with ``pin_lost`` (F-I5R-07, F-I5S-05)."""
    return conn.execute(
        "SELECT EXISTS (SELECT 1 FROM upms_meta.archive_pin p JOIN pg_locks l"
        " ON l.locktype = 'advisory' AND l.granted AND l.objsubid = 1"
        " AND ((l.classid::bigint << 32) | l.objid::bigint) = p.lock_key"
        " WHERE p.tenant_id = %s)", (tenant_id,)).fetchone()[0]


# ==================================================================== build

@dataclass
class Built:
    path: str                       # the signed archive file in the staging directory
    archive_id: str
    name: str
    cut: int
    cut_at: _dt.datetime            # when the snapshot was taken: what was committed after is not in it
    created_at: _dt.datetime
    closure: dict
    size: int
    sha256: str                     # of the whole archive file
    manifest: dict


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _write_file(path: str, data: bytes) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


# ==================================================================== disk admission (§14.5, §16)

GIB = 1 << 30


def reserve_for(allocation_bytes: int | None) -> int:
    """§16: max(2 GiB, 20% of allocated capacity)."""
    return max(2 * GIB, (allocation_bytes or 0) // 5)


def tree_size(path: str) -> int:
    total = 0
    def unreadable(error):
        if not isinstance(error, (FileNotFoundError, NotADirectoryError)):
            raise error

    for d, _, files in os.walk(path, onerror=unreadable):
        for f in files:
            try:
                total += os.lstat(os.path.join(d, f)).st_size
            except (FileNotFoundError, NotADirectoryError):
                pass
    return total


@dataclass
class Admission:
    """The instance's allocation and its reserve (D4 §16), checked against both the measured
    size of the data directory and the host volume's free space (F-I5B-07)."""

    data_dir: str
    allocation_bytes: int | None = None
    disk: object = None
    writes_inside_allocation: bool = False

    @contextmanager
    def sampled(self, writes_dir, disk=None):
        """Use current allocation measurements without walking inside a snapshot."""
        if self.allocation_bytes is None:
            yield self
            return
        root = os.path.realpath(self.data_dir)
        inside = os.path.commonpath((root, os.path.realpath(writes_dir))) == root
        if disk is not None:
            yield replace(self, disk=disk, writes_inside_allocation=inside)
        else:
            from .resources import Disk

            disk = Disk(self.data_dir, self.allocation_bytes)
            with disk.monitoring():
                yield replace(self, disk=disk, writes_inside_allocation=inside)

    def headroom(self) -> int:
        """Bytes that may still be written before either space falls to the reserve."""
        if self.disk is not None:
            room = self.disk.status()["headroom_bytes"]
            if room is None:
                raise UpmsError("archive_failed", reason="disk_reserve")
            return room
        reserve = reserve_for(self.allocation_bytes)
        room = self.free_bytes() - reserve
        if self.allocation_bytes is not None:
            room = min(room, self.allocation_bytes - tree_size(self.data_dir) - reserve)
        return room

    def require(self, need: int) -> None:
        if self.headroom() < need:
            raise UpmsError("archive_failed", reason="disk_reserve")

    @contextmanager
    def staging(self, need: int):
        self.require(need)
        if self.disk is None:
            yield lambda written: None
        else:
            try:
                with self.disk.staging(need, inside=self.writes_inside_allocation) as account:
                    yield account
            except UpmsError as error:
                if error.code != "disk_reserve":
                    raise
                raise UpmsError("archive_failed", reason="disk_reserve") from None

    def volume_headroom(self) -> int:
        """Bytes that may still be written on the host volume before its free space falls to the reserve."""
        return self.free_bytes() - reserve_for(self.allocation_bytes)

    def free_bytes(self) -> int:
        st = os.statvfs(self.data_dir)
        return st.f_bavail * st.f_frsize

    def require_volume(self, need: int) -> None:
        """For a write outside the allocation on the protected host volume (F-I5T-05)."""
        if self.volume_headroom() < need:
            raise UpmsError("archive_failed", reason="disk_reserve")


def staging_estimate(conn: psycopg.Connection, tenant_id: str, log_bytes: int) -> int:
    """An estimate of what one build stages at once: the database size, the payloads, the log
    copy, the key and configuration parts, and room for the compressed and the encrypted stream.
    It is not a proven bound (a data-only dump's text form can exceed its tables' size on disk).
    The checks before each write observe free space; they stop a build that would start a write
    at the reserve, but reserve nothing against a concurrent writer (reading I-31)."""
    db, payloads = conn.execute(
        "SELECT pg_database_size(current_database()),"
        " coalesce((SELECT sum(payload_bytes) + 64 * count(*) FROM canonical.event"
        "           WHERE tenant_id = %s), 0)", (tenant_id,)).fetchone()
    parts = int(db) + int(payloads) + log_bytes + (1 << 20)
    return 3 * parts


def _pg_dump(pg_bin: str, conninfo: str, snapshot: str, out: str, selector: list[str],
             timeout: float) -> None:
    try:
        p = subprocess.run([os.path.join(pg_bin, "pg_dump"), "-d", conninfo, f"--snapshot={snapshot}",
                            "--data-only", "-Fc", "--no-owner", "--no-privileges", *selector, "-f", out],
                           capture_output=True, text=True, timeout=max(timeout, 1))
    except subprocess.TimeoutExpired:
        raise UpmsError("archive_failed", reason="incomplete", part="db", detail="deadline") from None
    if p.returncode != 0:
        raise UpmsError("archive_failed", reason="incomplete", part="db",
                        detail="pg_dump")


def _dump_canonical_snapshot(pg_bin, conninfo, snapshot, out, timeout):
    # SC-I14AR-C01. The canonical dump includes key_inventory with all wrapped
    # forms, including destroy_pending. Any future filtering belongs here, using
    # this same exported snapshot for the replacement key_inventory rows.
    _pg_dump(pg_bin, conninfo, snapshot, out, ["-n", "canonical"], timeout=timeout)


def decision_closed_prefix(log: rl.RecoveryLog, *, deadline_s: float = PREFIX_DEADLINE_SECONDS,
                           poll_s: float = 0.2, clock: Callable[[], float] = time.monotonic,
                           sleep: Callable[[float], None] = time.sleep) -> tuple[int, list[int]]:
    """§14.5 step 4: ``(P, undecided)``. ``P = H`` before any wait; one deadline covers every
    wait and extension; at expiry ``P`` is frozen (F-D444-01)."""
    p = log.head
    end = clock() + deadline_s
    while True:
        entries = log.entries()
        ops = {e.position for e in entries[:p] if e.body["kind"] in rl.OPERATION_KINDS}
        decision_at = {}
        for e in entries:
            if e.body["kind"] in rl.DECISION_KINDS:
                decision_at.setdefault(e.body["decides"], e.position)
        undecided = sorted(o for o in ops if decision_at.get(o, p + 1) > p)
        if not undecided:
            return p, []
        if clock() >= end:
            return p, undecided
        # Raise P to the highest decision received for an entry at or before P (§14.5 step 4).
        raised = max((decision_at[o] for o in undecided if o in decision_at), default=p)
        if raised > p:
            p = raised
            continue                    # the extension may add entries: check again at once
        sleep(poll_s)


PIN_MARGIN_SECONDS = 300            # a build aborts this long before its pin would lapse


def build(*, conninfo: str, tenant_id: str, instance: str, store: ObjectStore, kms,
          log: rl.RecoveryLog, log_key: bytes, recovery_public_key: str, staging_root: str,
          pg_bin: str, admission: Admission, snapshot_disk=None,
          prefix_deadline_s: float = PREFIX_DEADLINE_SECONDS,
          poll_s: float = 0.2, protection_view=None,
          hook: Callable[[str], None] = lambda point: None,
          clock: Callable[[], float] = time.monotonic,
          archive_id: str | None = None, created: _dt.datetime | None = None,
          pin_seconds: float = PIN_SECONDS, build_seconds: float | None = None) -> Built:
    """Build one signed archive in ``staging_root``; see the module docstring for the steps.

    The caller admits the whole build first (``Admission.require(staging_estimate(…))``). The
    build then checks, before each write whose size it knows (a payload, the key, log,
    configuration and manifest parts, the compressed and the encrypted stream, the final file),
    that the write fits above the reserve, and before each ``pg_dump`` that the database's
    size does; it stops with ``archive_failed{disk_reserve}`` otherwise. It stops with
    ``archive_failed{incomplete}`` at its deadline or once its pin is lost, checked at the
    boundaries the module docstring lists."""
    signing_private = kms.get_secret(SIGNING_SECRET)
    if signing_private is None:
        raise UpmsError("archive_failed", reason="incomplete", part="signing_key")
    archive_id = archive_id or new_archive_id()
    if _ARCHIVE_ID.fullmatch(archive_id) is None:
        raise ValueError("an archive identity is 32 hex digits")
    created = created or _dt.datetime.now(_dt.timezone.utc)
    name = archive_name(instance, created, archive_id)
    budget = pin_seconds - PIN_MARGIN_SECONDS
    if build_seconds is not None:
        budget = min(budget, build_seconds)
    deadline = clock() + budget
    with psycopg.connect(conninfo, autocommit=True) as meta:
        workdir = os.path.join(staging_root, archive_id)
        os.mkdir(workdir, 0o700)
        # The pin is taken before the snapshot exists, so no removal can slip between them, and it
        # is held by this session's advisory lock for the build's whole life (F-I5R-07).
        key = pin_lock_key(archive_id)
        meta.execute("SELECT pg_advisory_lock(%s)", (key,))
        meta.execute("DELETE FROM upms_meta.archive_pin p WHERE tenant_id = %s AND NOT EXISTS"
                     " (SELECT 1 FROM pg_locks l WHERE l.locktype = 'advisory' AND l.granted"
                     "  AND l.objsubid = 1 AND ((l.classid::bigint << 32) | l.objid::bigint) = p.lock_key)",
                     (tenant_id,))                # rows of crashed builds, whose locks have ended
        meta.execute("INSERT INTO upms_meta.archive_pin (archive_id, tenant_id, cut, lock_key, expires_at)"
                     " SELECT %s, tenant_id, last_position, %s, clock_timestamp() + make_interval(secs => %s)"
                     " FROM upms_meta.tenant WHERE tenant_id = %s",
                     (archive_id, key, pin_seconds, tenant_id))
        try:
            hook("archive.after_pin")
            built = _build(conninfo=conninfo, tenant_id=tenant_id, instance=instance, store=store,
                           kms=kms, log=log, log_key=log_key, signing_private=signing_private,
                           recovery_public_key=recovery_public_key, workdir=workdir, pg_bin=pg_bin,
                           prefix_deadline_s=prefix_deadline_s, poll_s=poll_s,
                           hook=hook, clock=clock, protection_view=protection_view,
                           archive_id=archive_id, created=created, name=name, meta=meta, pin_key=key,
                           admission=admission, snapshot_disk=snapshot_disk, deadline=deadline)
        except BaseException:
            shutil.rmtree(workdir, ignore_errors=True)
            raise
        finally:
            try:
                meta.execute("DELETE FROM upms_meta.archive_pin WHERE archive_id = %s", (archive_id,))
                meta.execute("SELECT pg_advisory_unlock(%s)", (key,))
            except psycopg.Error:
                pass                     # a lost session has released its lock; the next build drops the row
    return built


def _check_deadline(clock, deadline, meta: psycopg.Connection | None = None, key: int | None = None) -> None:
    """The build stops at its deadline, and as soon as its session no longer holds the pin: a
    lost session has released the pin, so payloads read after it are unprotected (F-I5S-05)."""
    if clock() >= deadline:
        raise UpmsError("archive_failed", reason="incomplete", detail="pin_deadline")
    if meta is not None:
        try:
            held = meta.execute(
                "SELECT EXISTS (SELECT 1 FROM pg_locks WHERE pid = pg_backend_pid() AND locktype = 'advisory'"
                " AND granted AND objsubid = 1 AND ((classid::bigint << 32) | objid::bigint) = %s)",
                (key,)).fetchone()[0]
        except psycopg.Error:
            held = False
        if not held:
            raise UpmsError("archive_failed", reason="incomplete", detail="pin_lost")


def _encrypt_bytes(data: bytes, recipient: str) -> bytes:
    return pyrage.encrypt(data, [x25519.Recipient.from_str(recipient)])


def _build(*, conninfo, tenant_id, instance, store, kms, log, log_key, signing_private,
           recovery_public_key, workdir, pg_bin, prefix_deadline_s, poll_s, hook,
           clock, archive_id, created, name, meta, admission, deadline,
           snapshot_disk=None, pin_key=None, protection_view=None) -> Built:
    from .backup import protection

    parts = os.path.join(workdir, "parts")
    for d in ("", "db", "payloads", "keys", "log", "config"):
        os.makedirs(os.path.join(parts, d), mode=0o700, exist_ok=True)
    # Step 1: the snapshot and its cut.
    # The loss boundary is read before the snapshot exists: every commit acknowledged before it
    # completed before the snapshot and is in it, and what was acknowledged later may be
    # missing (F-I5R-05). The commit-position cut stays the exact boundary.
    cut_at = meta.execute("SELECT clock_timestamp()").fetchone()[0]
    with (admission.sampled(workdir, snapshot_disk) as snapshot_admission,
          psycopg.connect(conninfo, autocommit=True) as snap):
        snap.execute("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
        snapshot = snap.execute("SELECT pg_export_snapshot()").fetchone()[0]
        hook("archive.after_export")
        cut = snap.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                           (tenant_id,)).fetchone()[0]
        meta.execute("UPDATE upms_meta.archive_pin SET cut = %s WHERE archive_id = %s", (cut, archive_id))
        schema = [list(r) for r in snap.execute(
            "SELECT version, digest FROM upms_migration.record WHERE state = 'applied' ORDER BY version")]
        tables = [r[0] for r in snap.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'canonical'"
            " AND table_type = 'BASE TABLE' ORDER BY table_name")]
        counts = {t: snap.execute(f'SELECT count(*) FROM canonical."{t}"').fetchone()[0] for t in tables}
        hook("archive.after_snapshot")
        db_size = meta.execute("SELECT pg_database_size(current_database())").fetchone()[0]
        _check_deadline(clock, deadline, meta, pin_key)
        dump = os.path.join(parts, "db", "canonical.dump")
        with snapshot_admission.staging(int(db_size)) as account:  # estimate, not a bound (I-31)
            _dump_canonical_snapshot(pg_bin, conninfo, snapshot, dump, deadline - clock())
            account(os.path.getsize(dump))
        snapshot_admission.require(0)
        _check_deadline(clock, deadline, meta, pin_key)
        dump = os.path.join(parts, "db", "tenant.dump")
        with snapshot_admission.staging(int(db_size)) as account:
            _pg_dump(pg_bin, conninfo, snapshot, dump,
                     ["-t", "upms_meta.tenant"], timeout=deadline - clock())
            account(os.path.getsize(dump))
        snapshot_admission.require(0)
        # Step 2: payloads referenced at the cut, except tombstoned units.
        refs = [r[0] for r in snap.execute(
            "SELECT e.payload_ref FROM canonical.event e WHERE e.tenant_id = %s AND NOT EXISTS"
            " (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
            "  AND t.logical_or_revision_id = e.revision_id) ORDER BY e.revision_id", (tenant_id,))]
        hook("archive.before_payloads")
        payload_bytes = 0
        units = []
        for ref in refs:
            _check_deadline(clock, deadline, meta, pin_key)
            unit, digest, _run = parse_payload_ref(ref)
            try:
                data = store.get(unit, digest)
            except ObjectUnavailable:
                raise UpmsError("archive_failed", reason="incomplete", part="payloads") from None
            with snapshot_admission.staging(len(data)):
                _write_file(os.path.join(parts, "payloads", unit), data)
            units.append(unit)
            payload_bytes += len(data)
        # Step 3: keys. Every scope key a scope or a live key version names. No step starts
        # after the deadline or once the pin is lost (F-I5T-06).
        _check_deadline(clock, deadline, meta, pin_key)
        scope_refs = sorted({r[0] for r in snap.execute(
            "SELECT scope_key_ref FROM canonical.scope WHERE tenant_id = %s UNION"
            " SELECT scope_key_ref FROM canonical.key_inventory WHERE tenant_id = %s"
            " AND state <> 'destroyed'", (tenant_id, tenant_id))})
        try:
            scope_keys = kms.export_scope_keys(scope_refs)
        except KeyError:
            raise UpmsError("archive_failed", reason="incomplete", part="keys") from None
        # Step 5's configuration is read at the same snapshot.
        _check_deadline(clock, deadline, meta, pin_key)
        config = [{"revision_no": r[0], "replica_enabled": r[1], "targets": r[2],
                   "recovery_public_key": r[3], "signing_public_key": r[4]}
                  for r in snap.execute(
                      "SELECT revision_no, replica_enabled, targets, recovery_public_key,"
                      " signing_public_key FROM canonical.backup_config WHERE tenant_id = %s"
                      " ORDER BY revision_no", (tenant_id,))]
        if protection_view is None:
            protection_at_cut = protection(snap, tenant_id, now=cut_at)
        else:
            protection_at_cut = protection_view(snap, now=cut_at)
        snap.execute("COMMIT")
    # The key part is encrypted to the recovery key before it is written: no unwrapped key is
    # ever on disk, even if the process dies before the archive is sealed (F-I5B-03).
    keys = json.dumps({"scope_keys": scope_keys, "log_key": log_key.hex(),
                       "archive_signing_key": signing_private.hex()}, sort_keys=True).encode()
    sealed_keys = _encrypt_bytes(keys, recovery_public_key)
    _check_deadline(clock, deadline, meta, pin_key)
    admission.require(len(sealed_keys))
    _write_file(os.path.join(parts, KEYS_PART), sealed_keys)
    del keys, scope_keys
    # Step 4: the decision-closed log prefix, within the build's deadline.
    _check_deadline(clock, deadline, meta, pin_key)
    p, undecided = decision_closed_prefix(log, deadline_s=max(0.0, min(prefix_deadline_s, deadline - clock())),
                                          poll_s=poll_s, clock=clock)
    entries = log.entries()[:p]
    log_bytes = b"".join(e.framed for e in entries)
    _check_deadline(clock, deadline, meta, pin_key)
    admission.require(len(log_bytes))
    _write_file(os.path.join(parts, "log", "log.bin"), log_bytes)
    del log_bytes
    closure = {"closure": "undecided", "positions": undecided} if undecided else {"closure": "closed"}
    # Step 5: configuration and instance identity.
    _check_deadline(clock, deadline, meta, pin_key)
    config_bytes = json.dumps(config, sort_keys=True).encode()
    admission.require(len(config_bytes) + 4096)
    _write_file(os.path.join(parts, "config", "backup_config.json"), config_bytes)
    _write_file(os.path.join(parts, "config", "instance.json"),
                json.dumps({"instance": instance, "tenant_id": tenant_id}, sort_keys=True).encode())
    files = sorted(os.path.relpath(os.path.join(d, f), parts)
                   for d, _, fs in os.walk(parts) for f in fs)
    digests = {f: _sha256_file(os.path.join(parts, f)) for f in files}
    targets = config[-1]["targets"] if config else []
    manifest = {
        "format": FORMAT, "instance": instance, "tenant_id": tenant_id, "archive_id": archive_id,
        "cut": cut, "cut_at": cut_at.isoformat(), "created_at": created.isoformat(),
        "effective_mode": protection_at_cut["mode"],
        "protection": {field: protection_at_cut[field]
                       for field in ("replica_synchronized", "would_lose", "warnings")},
        "log": {"first": 1 if p else 0, "last": p, "undecided": undecided},
        "closure": closure, "schema": schema, "row_counts": counts,
        "payloads": len(units), "payload_units": units, "payload_bytes": payload_bytes,
        "parts": digests, "targets": [t["target_id"] for t in targets],
    }
    manifest_bytes = json.dumps(manifest, sort_keys=True).encode()
    admission.require(len(manifest_bytes))
    _write_file(os.path.join(parts, "manifest.json"), manifest_bytes)
    hook("archive.before_encrypt")
    _check_deadline(clock, deadline, meta, pin_key)
    # The compressed tar holds the parts plus 512-byte headers and padding per member; zstd
    # adds at most its block overhead. The age stream adds 16 bytes per 64 KiB chunk.
    parts_size = tree_size(parts)
    stream_bound = parts_size + 1024 * (len(files) + 2) + parts_size // 100 + (1 << 20)
    admission.require(stream_bound)
    # Tar (manifest first), zstd, age.
    plain = os.path.join(workdir, "archive.tar.zst")
    with open(plain, "wb") as raw:
        with zstandard.ZstdCompressor(level=ZSTD_LEVEL).stream_writer(raw, closefd=False) as z:
            with tarfile.open(fileobj=z, mode="w|", format=tarfile.PAX_FORMAT) as tar:
                for f in ["manifest.json"] + files:
                    info = tar.gettarinfo(os.path.join(parts, f), arcname=f)
                    info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    info.mtime = 0
                    info.mode = 0o600
                    with open(os.path.join(parts, f), "rb") as src:
                        tar.addfile(info, src)
        raw.flush()
        os.fsync(raw.fileno())
    shutil.rmtree(parts)
    _check_deadline(clock, deadline, meta, pin_key)
    admission.require(os.path.getsize(plain) + os.path.getsize(plain) // 1000 + (1 << 16))
    cipher = os.path.join(workdir, "archive.age")
    with open(plain, "rb") as src, open(cipher, "wb") as dst:
        pyrage.encrypt_io(src, dst, [x25519.Recipient.from_str(recipient_or_raise(recovery_public_key))])
    os.unlink(plain)
    digest = bytes.fromhex(_sha256_file(cipher))
    signature = Ed25519PrivateKey.from_private_bytes(signing_private).sign(_sign_message(archive_id, digest))
    out = os.path.join(workdir, name)
    _check_deadline(clock, deadline, meta, pin_key)
    admission.require(os.path.getsize(cipher) + 4096)
    header = json.dumps({"format": FORMAT, "archive_id": archive_id}, sort_keys=True).encode()
    with open(out, "wb") as dst, open(cipher, "rb") as src:
        dst.write(MAGIC + header + b"\n")
        shutil.copyfileobj(src, dst, 1 << 20)
        dst.write(signature + TRAILER)
        dst.flush()
        os.fsync(dst.fileno())
    os.unlink(cipher)
    _check_deadline(clock, deadline, meta, pin_key)
    return Built(path=out, archive_id=archive_id, name=name, cut=cut, cut_at=cut_at, created_at=created,
                 closure=closure, size=os.path.getsize(out), sha256=_sha256_file(out),
                 manifest=manifest)


def recipient_or_raise(recipient: str) -> str:
    x25519.Recipient.from_str(recipient)
    return recipient


# ==================================================================== validation (§14.4 step 1)

@dataclass(frozen=True)
class FileBinding:
    path: str
    file_identity: tuple[int, int, int, int]
    digest: str

    @classmethod
    def measure(cls, path: str) -> "FileBinding":
        path = os.path.abspath(path)
        try:
            with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as file:
                before = os.fstat(file.fileno())
                if not stat.S_ISREG(before.st_mode):
                    raise UpmsError("archive_failed", reason="verification_failed", part="selection")
                digest = hashlib.file_digest(file, "sha256").hexdigest()
                after = os.stat(path, follow_symlinks=False)
                identity = (before.st_dev, before.st_ino, before.st_size, before.st_ctime_ns)
                if identity != (after.st_dev, after.st_ino, after.st_size, after.st_ctime_ns):
                    raise UpmsError("archive_failed", reason="verification_failed", part="selection")
        except OSError:
            raise UpmsError("archive_failed", reason="verification_failed", part="selection") from None
        return cls(path, identity, digest)

    def require_current(self, basename: str) -> None:
        if basename != os.path.basename(self.path) or self.measure(self.path) != self:
            raise UpmsError("archive_failed", reason="verification_failed", part="selection")


@dataclass
class Validated:
    archive_id: str
    manifest: dict
    root: str                       # the decrypted parts, under the caller's work directory
    files: list[str] = field(default_factory=list)
    kit_signing_public_key: str = ""
    _identity: str = field(default="", repr=False)   # the recovery private key, in memory only
    file_binding: FileBinding | None = None
    _selection_fd: int | None = field(default=None, repr=False)

    def part(self, name: str) -> str:
        if self._selection_fd is not None:
            raise UpmsError("archive_failed", reason="verification_failed", part="selection")
        return os.path.join(self.root, name)

    def open_part(self, name: str):
        if self._selection_fd is None:
            return open(self.part(name), "rb")
        _require_selection(self._selection_launcher, self._selection_fd)
        return _selection_file(self._selection_fd, "parts/" + name, "rb")

    def keys(self) -> dict:
        """The decrypted key part: scope keys, the log key and the signing private key."""
        data = self.read_part(KEYS_PART)
        try:
            return json.loads(pyrage.decrypt(data, [x25519.Identity.from_str(self._identity)]))
        except (pyrage.DecryptError, ValueError):
            raise UpmsError("archive_failed", reason="verification_failed", part=KEYS_PART) from None

    def read_part(self, name: str) -> bytes:
        with self.open_part(name) as part:
            data = part.read()
        if (self._selection_fd is not None
                and hashlib.sha256(data).hexdigest() != self.manifest["parts"][name]):
            raise UpmsError("archive_failed", reason="verification_failed", part=name)
        return data


class _Range:
    """A reader over ``[start, end)`` of an open file."""

    def __init__(self, f, start: int, end: int) -> None:
        self.f, self.left = f, end - start
        f.seek(start)

    def read(self, n: int = -1) -> bytes:
        if n is None or n < 0 or n > self.left:
            n = self.left
        b = self.f.read(n)
        self.left -= len(b)
        return b

    def readinto(self, buf) -> int:
        b = self.read(len(buf))
        buf[:len(b)] = b
        return len(b)


def ownership(head: bytes, archive_id: str) -> str:
    """Whose bytes a name holds, from its first ``len(MAGIC) + MAX_HEADER`` bytes (F-I5S-01).

    ``"ours"``: an archive header naming ``archive_id``. ``"other"``: anything that cannot be
    the start of that archive. ``"unknown"``: too short to tell (an empty file, or a prefix of
    an archive header), which cleanup never deletes."""
    if len(head) < len(MAGIC):
        return "unknown" if MAGIC.startswith(head) else "other"
    if not head.startswith(MAGIC):
        return "other"
    rest = head[len(MAGIC):]
    if b"\n" not in rest:
        return "unknown" if len(rest) < MAX_HEADER else "other"
    try:
        header = json.loads(rest.split(b"\n", 1)[0])
    except ValueError:
        return "other"
    if isinstance(header, dict) and header.get("format") == FORMAT and header.get("archive_id") == archive_id:
        return "ours"
    return "other"


def read_header(path: str) -> tuple[str, int, int, bytes]:
    """``(archive_id, ciphertext start, ciphertext end, signature)``; malformed framing is
    ``archive_signature_invalid``, since nothing in it can be authenticated."""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        head = f.read(len(MAGIC) + MAX_HEADER)
        if not head.startswith(MAGIC) or b"\n" not in head[len(MAGIC):]:
            raise UpmsError("archive_signature_invalid", reason="framing")
        line = head[len(MAGIC):].split(b"\n", 1)[0]
        try:
            header = json.loads(line)
        except ValueError:
            raise UpmsError("archive_signature_invalid", reason="framing") from None
        start = len(MAGIC) + len(line) + 1
        end = size - SIG_BYTES - len(TRAILER)
        if not isinstance(header, dict) or header.get("format") != FORMAT \
                or not isinstance(header.get("archive_id"), str) \
                or _ARCHIVE_ID.fullmatch(header["archive_id"]) is None or end <= start:
            raise UpmsError("archive_signature_invalid", reason="framing")
        f.seek(end)
        sig = f.read(SIG_BYTES)
        if f.read() != TRAILER:
            raise UpmsError("archive_signature_invalid", reason="framing")
    return header["archive_id"], start, end, sig


def verify_signature(path: str, kit: Kit) -> str:
    """The outer signature against the kit's signing public key; returns the archive identity."""
    return verify_signed_copy(path, kit.signing_public_key)


def verify_signed_copy(path: str, signing_public: str) -> str:
    archive_id, start, end, sig = read_header(path)
    h = hashlib.sha256()
    with open(path, "rb") as f:
        r = _Range(f, start, end)
        for b in iter(lambda: r.read(1 << 20), b""):
            h.update(b)
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(signing_public)).verify(
            sig, _sign_message(archive_id, h.digest()))
    except (InvalidSignature, ValueError):
        raise UpmsError("archive_signature_invalid") from None
    return archive_id


def _safe_member(name: str) -> bool:
    parts = name.split("/")
    return (bool(name) and not name.startswith("/") and ".." not in parts and "." not in parts
            and "" not in parts and len(name) < 512)


def _is_int(v, lo=0) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v >= lo


def _is_time(v) -> bool:
    try:
        return isinstance(v, str) and _dt.datetime.fromisoformat(v).tzinfo is not None
    except ValueError:
        return False


def check_manifest(m: object) -> None:
    """Every field restore and discovery read has its type and invariants (F-I5R-08)."""
    if isinstance(m, dict) and m.get("purpose") == "forensic_only":
        raise UpmsError("archive_failed", reason="forensic_only", part="manifest")
    ok = isinstance(m, dict)
    ok = ok and m.get("format") == FORMAT and isinstance(m.get("instance"), str) \
        and isinstance(m.get("tenant_id"), str) and _is_int(m.get("cut")) \
        and _is_time(m.get("cut_at")) and _is_time(m.get("created_at")) \
        and m.get("effective_mode") in ("none", "archive", "replica")
    if ok and "protection" in m:
        protection = m["protection"]
        ok = (isinstance(protection, dict)
              and set(protection) == {"replica_synchronized", "would_lose", "warnings"}
              and isinstance(protection["replica_synchronized"], bool)
              and isinstance(protection["would_lose"], dict)
              and protection["would_lose"].get("row") in ("replica", "verified_off_machine", "declared_only", "none")
              and protection["replica_synchronized"] == (protection["would_lose"]["row"] == "replica")
              and (not protection["replica_synchronized"] or m["effective_mode"] == "replica")
              and isinstance(protection["warnings"], list)
              and all(isinstance(warning, str) for warning in protection["warnings"]))
    log = m.get("log") if ok else None
    ok = ok and isinstance(log, dict) and set(log) == {"first", "last", "undecided"} \
        and _is_int(log["first"]) and _is_int(log["last"]) and isinstance(log["undecided"], list) \
        and all(_is_int(u, 1) and u <= log["last"] for u in log["undecided"])
    c = m.get("closure") if ok else None
    ok = ok and (c == {"closure": "closed"} and not log["undecided"]
                 or c == {"closure": "undecided", "positions": log["undecided"]} and bool(log["undecided"]))
    ok = ok and isinstance(m.get("schema"), list) and bool(m["schema"]) \
        and all(isinstance(s, list) and len(s) == 2 and _is_int(s[0], 1) and isinstance(s[1], str)
                for s in m["schema"])
    ok = ok and isinstance(m.get("row_counts"), dict) \
        and all(isinstance(k, str) and _is_int(v) for k, v in m["row_counts"].items())
    ok = ok and _is_int(m.get("payloads")) and _is_int(m.get("payload_bytes")) \
        and isinstance(m.get("payload_units"), list) \
        and all(isinstance(u, str) and re.fullmatch(r"[a-z2-7]{26}", u) for u in m["payload_units"]) \
        and isinstance(m.get("parts"), dict) and isinstance(m.get("targets"), list)
    if not ok:
        raise UpmsError("archive_failed", reason="verification_failed", part="manifest")


class _OutputReader(RawIOBase):
    def __init__(self, chunks):
        self.chunks = iter(chunks)
        self.pending = memoryview(b"")

    def readable(self):
        return True

    def readinto(self, buffer):
        if not self.pending:
            self.pending = memoryview(next(self.chunks, b""))
        size = min(len(buffer), len(self.pending))
        buffer[:size] = self.pending[:size]
        self.pending = self.pending[size:]
        return size


def _copy_rows(lines, table, columns):
    rows, cols, finished = [], None, False
    for line in lines:
        line = line.removesuffix("\n")
        if finished:
            continue
        if cols is None:
            m = re.match(rf"^COPY canonical\.{table} \((.*)\) FROM stdin;$", line)
            if m:
                cols = [c.strip().strip('"') for c in m.group(1).split(",")]
            continue
        if line == "\\.":
            finished = True
            continue
        fields = line.split("\t")
        if len(fields) != len(cols):
            raise UpmsError("archive_failed", reason="verification_failed", part="db/canonical.dump")
        rows.append(tuple(fields[cols.index(c)] for c in columns))
    return rows


def _copy_column(pg_bin: str, dump: str, table: str, columns: list[str], *,
                 launcher=None, selection_fd=None, digest=None) -> list[tuple[str, ...]]:
    """The named columns of one table's rows in a data-only custom-format dump."""
    if launcher is None:
        from .upgrade import require_legacy_programs

        require_legacy_programs()
        p = subprocess.run([os.path.join(pg_bin, "pg_restore"), "-f", "-", "--data-only", "-n", "canonical",
                            "-t", table, dump], capture_output=True, text=True)
        if p.returncode != 0:
            raise UpmsError("archive_failed", reason="verification_failed", part="db/canonical.dump")
        return _copy_rows(p.stdout.split("\n"), table, columns)

    from .gateb_b3_helper import child_output, stream_timeout

    _require_selection(launcher, selection_fd)
    with _selection_file(selection_fd, dump, "rb") as source, launcher.start_selection_read(table) as child:
        try:
            checked = _PartStream(source, digest, dump)
            chunks = child_output(child, checked, timeout=stream_timeout(child.slot))
            with TextIOWrapper(BufferedReader(_OutputReader(chunks)), encoding="utf-8", newline="\n") as output:
                rows = _copy_rows(output, table, columns)
            checked.require_digest()
            if child.wait(timeout=10) == 0:
                return rows
            raise UpmsError("archive_failed", reason="verification_failed", part="db/canonical.dump")
        finally:
            if child.poll() is None:
                child.kill()


def snapshot_payload_units(pg_bin: str, dump: str, *, launcher=None, selection_fd=None, digest=None) -> list[str]:
    """The payload units the database part references: every event's unit not tombstoned."""
    tomb = {r[0] for r in _copy_column(pg_bin, dump, "tombstone", ["logical_or_revision_id"],
                                      launcher=launcher, selection_fd=selection_fd, digest=digest)}
    units = []
    for (ref,) in _copy_column(pg_bin, dump, "event", ["payload_ref"],
                               launcher=launcher, selection_fd=selection_fd, digest=digest):
        unit = parse_payload_ref(ref)[0]
        if unit not in tomb:
            units.append(unit)
    return sorted(units)


class _ExpansionLimit:
    def __init__(self, stream, maximum):
        self.stream = stream
        self.remaining = maximum

    def read(self, size):
        data = self.stream.read(min(size, self.remaining + 1))
        if len(data) > self.remaining:
            raise UpmsError("archive_failed", reason="verification_failed", part="decompressed_size")
        self.remaining -= len(data)
        return data


@contextmanager
def _selection_parent(root, name, *, create=False):
    if not _safe_member(name):
        raise UpmsError("archive_failed", reason="verification_failed", part="selection")
    root_info = os.fstat(root)
    components = name.split("/")
    with ExitStack() as stack:
        parent = root
        for component in components[:-1]:
            if create:
                try:
                    os.mkdir(component, 0o700, dir_fd=parent)
                except FileExistsError:
                    pass
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            stack.callback(os.close, child)
            info = os.fstat(child)
            if (info.st_dev, info.st_uid, stat.S_IMODE(info.st_mode)) != (
                    root_info.st_dev, root_info.st_uid, 0o700):
                raise UpmsError("archive_failed", reason="verification_failed", part="selection")
            parent = child
        yield parent, components[-1]


def _selection_file(root, name, mode):
    with _selection_parent(root, name, create=mode == "xb") as (parent, base):
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL if mode == "xb" else os.O_RDONLY
        fd = os.open(base, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=parent)
        with ExitStack() as cleanup:
            cleanup.callback(os.close, fd)
            info = os.fstat(fd)
            directory = os.fstat(parent)
            if (info.st_mode != stat.S_IFREG | 0o600 or info.st_nlink != 1
                    or (info.st_dev, info.st_uid) != (directory.st_dev, directory.st_uid)):
                raise UpmsError("archive_failed", reason="verification_failed", part="selection")
            file = os.fdopen(fd, mode)
            cleanup.pop_all()
            return file


class _PartStream:
    def __init__(self, stream, digest, name):
        self.stream, self.digest, self.name = stream, digest, name
        self.hash = hashlib.sha256()

    def read(self, size):
        data = self.stream.read(size)
        self.hash.update(data)
        return data

    def require_digest(self):
        # Some readers exit once they have their selected table. Verify the
        # remaining bytes on this same descriptor after the child closes input.
        while self.read(65536):
            pass
        if self.hash.hexdigest() != self.digest:
            raise UpmsError("archive_failed", reason="verification_failed", part=self.name)


def _require_selection(launcher, fd):
    if fd is None or launcher.selection_fd != fd:
        raise UpmsError("archive_failed", reason="verification_failed", part="selection")


def validate(path: str, kit: Kit, workdir: str, *, pg_bin: str, bind_file: bool = False,
             maximum_decompressed_bytes: int | None = None, maximum_members: int | None = None,
             launcher=None) -> Validated:
    """Validate the ordinary archive and bound expansion before using its members."""
    for limit in (maximum_decompressed_bytes, maximum_members):
        if limit is not None and (type(limit) is not int or limit <= 0):
            raise ValueError("archive limit must be a positive integer")
    if launcher is None:
        from .upgrade import require_legacy_programs

        require_legacy_programs()
        return _validate(path, kit, workdir, pg_bin, bind_file, maximum_decompressed_bytes, maximum_members, None)
    if maximum_decompressed_bytes is None or maximum_members is None:
        raise UpmsError("archive_failed", reason="verification_failed", part="selection")
    from .gateb_b3_workload import SELECTION_SCOPE

    with launcher.write_phase(SELECTION_SCOPE):
        if (os.fspath(workdir) != os.fspath(launcher.selection_path())
                or os.fspath(launcher.prepare_selection()) != os.fspath(workdir)):
            raise UpmsError("archive_failed", reason="verification_failed", part="selection")
        return _validate(path, kit, workdir, pg_bin, bind_file, maximum_decompressed_bytes, maximum_members,
                         launcher, launcher.selection_fd)


def _validate(path, kit, workdir, pg_bin, bind_file, maximum_decompressed_bytes, maximum_members, launcher,
              selection=None):
    """The complete validation of §14.4 step 1, decrypting into ``workdir`` (a new directory).

    Beyond the signature, decryption, identities and digests, it checks the manifest's schema
    and that the archive holds exactly the payload objects the database part references,
    read from the dump itself rather than from another summary (F-I5R-09)."""
    from .gateb_b3_capacity import ORDINARY_DUMP_CEILING

    # Image selection binds the exact protected ordinary archive bytes as
    # well as their signed contents. Its caller excludes archive writers.
    if launcher is not None:
        _require_selection(launcher, selection)
    if bind_file:
        binding = FileBinding.measure(path)
    archive_id = verify_signature(path, kit)
    if selection is None:
        os.makedirs(workdir, mode=0o700, exist_ok=False)

    def work_file(name, mode):
        if selection is None:
            return open(os.path.join(workdir, name), mode)
        _require_selection(launcher, selection)
        return _selection_file(selection, name, mode)

    plain = "archive.tar.zst"
    _, start, end, _ = read_header(path)
    try:
        identity = x25519.Identity.from_str(kit.recovery_identity)
        with open(path, "rb") as f, work_file(plain, "xb") as out:
            pyrage.decrypt_io(_Range(f, start, end), out, [identity])
    except (pyrage.DecryptError, pyrage.IdentityError):
        raise UpmsError("recovery_key_mismatch") from None
    root = os.path.join(workdir, "parts")
    os.mkdir(root if selection is None else "parts", 0o700, dir_fd=selection)
    files: list[str] = []
    dump_bytes = 0
    keep_residue = False
    try:
        with work_file(plain, "rb") as raw, zstandard.ZstdDecompressor().stream_reader(raw) as decoded:
            stream = (_ExpansionLimit(decoded, maximum_decompressed_bytes)
                      if maximum_decompressed_bytes is not None else decoded)
            with tarfile.open(fileobj=stream, mode="r|") as tar:
                for count, m in enumerate(tar, 1):
                    if maximum_members is not None and count > maximum_members:
                        raise UpmsError("archive_failed", reason="verification_failed", part="member_count")
                    if not _safe_member(m.name) or not (m.isfile() or m.isdir()):
                        raise UpmsError("archive_failed", reason="verification_failed", part="layout")
                    if m.isdir():
                        if selection is None:
                            os.makedirs(os.path.join(root, m.name), mode=0o700, exist_ok=True)
                        continue
                    if launcher is not None and m.name in _DB_DUMP_PARTS:
                        dump_bytes += m.size
                        if m.size < 0 or dump_bytes > ORDINARY_DUMP_CEILING:
                            raise UpmsError("archive_failed", reason="verification_failed",
                                            part="ordinary_dump_ceiling")
                    name = "parts/" + m.name
                    if selection is None:
                        os.makedirs(os.path.dirname(os.path.join(workdir, name)), mode=0o700, exist_ok=True)
                    src = tar.extractfile(m)
                    with work_file(name, "xb") as dst:
                        shutil.copyfileobj(src, dst, 1 << 20)
                    files.append(m.name)
            if maximum_decompressed_bytes is not None:
                while stream.read(1 << 20):
                    pass
    except (tarfile.TarError, zstandard.ZstdError, FileExistsError):
        raise UpmsError("archive_failed", reason="verification_failed", part="layout") from None
    except OSError as error:
        # A failed direct write must be measured before cleanup frees space.
        keep_residue = selection is not None and error.errno in {errno.EDQUOT, errno.ENOSPC}
        raise
    finally:
        if not keep_residue:
            os.unlink(os.path.join(workdir, plain) if selection is None else plain, dir_fd=selection)
    try:
        with work_file("parts/manifest.json", "rb") as f:
            manifest = json.loads(f.read())
    except (OSError, ValueError):
        raise UpmsError("archive_failed", reason="verification_failed", part="manifest") from None
    if not isinstance(manifest, dict) or manifest.get("archive_id") != archive_id \
            or manifest.get("instance") != kit.instance:
        raise UpmsError("archive_identity_mismatch")
    check_manifest(manifest)
    listed = manifest.get("parts")
    if not isinstance(listed, dict):
        raise UpmsError("archive_failed", reason="verification_failed", part="manifest")
    present = sorted(f for f in files if f != "manifest.json")
    if sorted(listed) != present:
        raise UpmsError("archive_failed", reason="verification_failed", part="listing")
    for name in REQUIRED_PARTS:
        if name not in listed:
            raise UpmsError("archive_failed", reason="verification_failed", part=name)
    for name, digest in listed.items():
        if not (name in REQUIRED_PARTS or _PAYLOAD.fullmatch(name)):
            raise UpmsError("archive_failed", reason="verification_failed", part="listing")
        with work_file("parts/" + name, "rb") as part:
            if hashlib.file_digest(part, "sha256").hexdigest() != digest:
                raise UpmsError("archive_failed", reason="verification_failed", part=name)
    # The payload set is bound by the signed manifest, which lists every payload object the
    # snapshot references; a missing member is refused, not discovered at load (F-I5B-11).
    units = manifest.get("payload_units")
    if not isinstance(units, list) or len(units) != manifest.get("payloads") \
            or sorted(f"payloads/{u}" for u in units) != sorted(n for n in listed if n.startswith("payloads/")):
        raise UpmsError("archive_failed", reason="verification_failed", part="payloads")
    canonical = "parts/db/canonical.dump"
    if snapshot_payload_units(pg_bin, canonical if selection is not None else os.path.join(workdir, canonical),
                              launcher=launcher, selection_fd=selection,
                              digest=listed["db/canonical.dump"]) != sorted(units):
        raise UpmsError("archive_failed", reason="verification_failed", part="payloads")
    v = Validated(archive_id, manifest, root, present, kit.signing_public_key, kit.recovery_identity,
                  _selection_fd=selection)
    if launcher is not None:
        v._selection_launcher = launcher
    v.keys()                        # the key part opens with this kit
    if bind_file:
        binding.require_current(os.path.basename(path))
        v.file_binding = binding
    return v


# ==================================================================== test restore (§14.5)

def test_restore(v: Validated, *, scratch_conninfo: str, pg_bin: str, launcher=None) -> dict:
    """Load a validated archive into an empty scratch database and check it against its manifest.

    ``scratch_conninfo`` is a superuser connection to an **empty** database that nothing
    serves. The scratch database is migrated to the manifest's schema version (whose
    migration digests must equal this code's), the data parts are loaded, and the
    report compares row counts, payload digests, the log's authenticated chain and the
    key part with the manifest. It writes nothing to the live instance and no
    unresolved-copy entry. Replaying the log (§14.4 step 3) comes with restore.
    """
    if launcher is not None:
        if getattr(v, "_selection_launcher", None) is not launcher:
            raise UpmsError("archive_failed", reason="verification_failed", part="selection")
        _require_selection(launcher, getattr(v, "_selection_fd", None))
        return _test_restore(v, scratch_conninfo, pg_bin, launcher)
    from .upgrade import require_legacy_programs

    require_legacy_programs()
    return _test_restore(v, scratch_conninfo, pg_bin, None)


def _test_restore(v, scratch_conninfo, pg_bin, launcher):
    if launcher is not None:
        return _restore_anchor(v, scratch_conninfo, launcher)
    migrate.migrate(scratch_conninfo, _restore_migrations(v))
    for part in ("db/tenant.dump", "db/canonical.dump"):
        from .upgrade import require_legacy_programs

        require_legacy_programs()
        child = subprocess.run([os.path.join(pg_bin, "pg_restore"), "-d", scratch_conninfo, "--data-only",
                                "--disable-triggers", "--single-transaction", v.part(part)],
                               capture_output=True, text=True)
        if child.returncode != 0:
            raise UpmsError("archive_failed", reason="verification_failed", part=part, detail="pg_dump")
    return check_test_restore(v, scratch_conninfo, launcher=None)


def _restore_migrations(v):
    known = {mig.version: mig.digest() for mig in migrate.MIGRATIONS}
    for version, digest in v.manifest["schema"]:
        if known.get(version) != digest:
            raise UpmsError("schema_unsupported", schema_version=version)
    target = max(version for version, _ in v.manifest["schema"])
    return tuple(x for x in migrate.MIGRATIONS if x.version <= target)


def _restore_anchor(v, scratch_conninfo, launcher):
    from .gateb_b3_capacity import AnchorPace
    from .gateb_b3_helper import child_output
    from .gateb_b3_workload import ANCHOR_SCOPE

    pace = child = None
    with ExitStack() as phase, ExitStack() as stream:
        try:
            phase.enter_context(launcher.write_phase(ANCHOR_SCOPE))
            if scratch_conninfo != launcher.anchor.conninfo():
                raise UpmsError("archive_failed", reason="verification_failed", part="selection")
            migrations = _restore_migrations(v)
            with launcher.connect(launcher.anchor) as anchor:
                migrate.migrate_connection(anchor, migrations)
            for slot in ("tenant", "canonical"):
                part = f"db/{slot}.dump"
                checkpoint = stream.enter_context(launcher.connect(launcher.anchor))
                pace = AnchorPace(checkpoint, launcher.anchor,
                                  postmaster_pid=launcher.postmaster_pid(launcher.anchor))
                stream.enter_context(pace)
                source = stream.enter_context(v.open_part(part))
                child = stream.enter_context(launcher.start_anchor_restore(slot))
                checked = _PartStream(source, v.manifest["parts"][part], part)
                for _ in child_output(child, checked, pace=pace):
                    pass
                status = child.wait(timeout=10)
                if child.input_closed_early:
                    raise UpmsError("archive_failed", reason="verification_failed", part=part)
                checked.require_digest()
                if status != 0:
                    raise UpmsError("archive_failed", reason="verification_failed", part=part, detail="pg_dump")
                pace.boundary()
                stream.close()
                child = None
            report = check_test_restore(v, scratch_conninfo, launcher=launcher)
            if not report["ok"]:
                raise UpmsError("archive_failed", reason="verification_failed", part="loaded_cut")
            return report
        except BaseException as error:
            stop_faults = []
            try:
                if pace is None:
                    pace = AnchorPace(None, launcher.anchor,
                                      postmaster_pid=launcher.postmaster_pid(launcher.anchor))
                pace.begin_stop()
            except Exception as stop_error:
                stop_faults.append(stop_error)
            if child is not None:
                try:
                    if child.poll() is None:
                        child.kill()
                    for _ in child_output(child, timeout=10):
                        pass
                    child.wait(timeout=10)
                except Exception:
                    error.add_note("b3_anchor_restore_drain_unproved")
            try:
                if pace is not None:
                    pace.stop_boundary()
            except Exception as stop_error:
                stop_faults.append(stop_error)
            try:
                stream.close()
            except Exception:
                error.add_note("b3_anchor_restore_drain_unproved")
            stopped, stop_fault = launcher.stop_cluster(launcher.anchor, error)
            if stop_fault is not None:
                stop_faults.append(stop_fault)
            if stopped and pace is not None:
                try:
                    pace.stopped_boundary()
                except Exception as stop_error:
                    stop_faults.append(stop_error)
            try:
                launcher.record_cluster_fault(launcher.anchor, error,
                                              restore_space=getattr(child, "restore_space", None),
                                              stop_faults=stop_faults)
            except Exception:
                error.add_note("b3_scratch_fault_record_unproved")
            raise


def check_test_restore(v: Validated, scratch_conninfo: str, *, launcher=None) -> dict:
    """Check the loaded cut before recovery replay changes any canonical rows."""
    m = v.manifest
    report: dict = {"archive_id": v.archive_id, "cut": m["cut"], "signature": "valid",
                    "digests": "valid"}
    keys = v.keys()
    with (psycopg.connect(scratch_conninfo, autocommit=True) if launcher is None
          else launcher.connect(launcher.anchor)) as c:
        counts = {t: c.execute(f'SELECT count(*) FROM canonical."{t}"').fetchone()[0]
                  for t in m["row_counts"]}
        report["row_counts_match"] = counts == m["row_counts"]
        refs = [r[0] for r in c.execute(
            "SELECT e.payload_ref FROM canonical.event e WHERE NOT EXISTS"
            " (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
            "  AND t.logical_or_revision_id = e.revision_id)")]
        bad = 0
        for ref in refs:
            unit, digest, _ = parse_payload_ref(ref)
            try:
                with v.open_part(f"payloads/{unit}") as f:
                    matches = hashlib.file_digest(f, "sha256").hexdigest() == digest
            except FileNotFoundError:
                matches = False
            if not matches:
                bad += 1
        # Every payload opens with the archived keys: the archived scope key unwraps the unit's
        # data key from the restored key inventory, which decrypts the payload (F-I5B-12).
        undecryptable = 0
        for ref in refs:
            unit, _, _ = parse_payload_ref(ref)
            row = c.execute("SELECT key_id, key_version, wrapped_key, scope_key_ref, tenant_id"
                            " FROM canonical.key_inventory WHERE subject_ref = %s AND key_kind = 'unit_data'"
                            " ORDER BY key_version DESC LIMIT 1", (unit,)).fetchone()
            try:
                if row is None:
                    raise ValueError("no key")
                key_id, version, wrapped, scope_ref, tenant = row
                scope_key = bytes.fromhex(keys["scope_keys"][scope_ref])
                wrapped = bytes(wrapped)
                data_key = AESGCM(scope_key).decrypt(
                    wrapped[1:1 + crypto.NONCE_BYTES], wrapped[1 + crypto.NONCE_BYTES:],
                    crypto.wrap_context(tenant, key_id, version, unit))
                crypto.open_sealed(data_key, tenant, unit, "payload", v.read_part(f"payloads/{unit}"))
            except Exception:
                undecryptable += 1
        report["payloads"] = {"referenced": len(refs), "in_archive": m["payloads"], "mismatched": bad,
                              "undecryptable": undecryptable}

        def unit_key(unit: str) -> bytes:
            row = c.execute("SELECT key_id, key_version, wrapped_key, scope_key_ref, tenant_id"
                            " FROM canonical.key_inventory WHERE subject_ref = %s AND key_kind = 'unit_data'"
                            " ORDER BY key_version DESC LIMIT 1", (unit,)).fetchone()
            key_id, version, wrapped, scope_ref, tenant = row
            wrapped = bytes(wrapped)
            return AESGCM(bytes.fromhex(keys["scope_keys"][scope_ref])).decrypt(
                wrapped[1:1 + crypto.NONCE_BYTES], wrapped[1 + crypto.NONCE_BYTES:],
                crypto.wrap_context(tenant, key_id, version, unit))
        # Protected database fields open too: every sealed result record (F-I5R-10).
        sealed_bad = sealed_n = 0
        for rid, tenant, sealed in c.execute("SELECT result_id, tenant_id, sealed FROM canonical.result_record"
                                             " WHERE sealed IS NOT NULL").fetchall():
            sealed_n += 1
            try:
                crypto.open_sealed(unit_key(rid), tenant, rid, "result", bytes(sealed))
            except Exception:
                sealed_bad += 1
        report["sealed_records"] = {"checked": sealed_n, "undecryptable": sealed_bad}
        scope_refs = {r[0] for r in c.execute(
            "SELECT scope_key_ref FROM canonical.scope UNION"
            " SELECT scope_key_ref FROM canonical.key_inventory WHERE state <> 'destroyed'")}
        report["scope_keys_missing"] = sorted(scope_refs - set(keys["scope_keys"]))
        last = c.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                         (m["tenant_id"],)).fetchone()
        report["cut_matches"] = last is not None and last[0] == m["cut"]
    log = v.read_part("log/log.bin")
    frames, end = rl.read_frames(log)
    trailing = len(log) - end
    chain = rl.authenticated_prefix(bytes.fromhex(keys["log_key"]), frames)
    report["log"] = {"entries": len(frames), "authenticated": len(chain),
                     "expected": m["log"]["last"], "trailing_bytes": trailing}
    # A restored instance signs later archives with this key, so the owner's kit must verify it.
    report["signing_key_matches_kit"] = (
        signing_public_hex(bytes.fromhex(keys["archive_signing_key"])) == v.kit_signing_public_key)
    report["ok"] = (report["row_counts_match"] and bad == 0 and undecryptable == 0 and sealed_bad == 0
                    and len(refs) == m["payloads"]
                    and not report["scope_keys_missing"] and report["cut_matches"]
                    and len(chain) == len(frames) == m["log"]["last"]
                    and report["log"]["trailing_bytes"] == 0 and report["signing_key_matches_kit"])
    return report
