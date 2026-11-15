"""Portable archives: the recovery kit, the build, the format and validation.

D4 0.48 §14.5 ("Archive content and cut", the format of §22), §14.4 step 1 and
§15 (recovery key pair and archive signing key); core 6.29 §12.7.

**Kit.** Enabling archives generates an X25519 recovery key pair (``age``) and
an Ed25519 archive signing key. The kit is the recovery private key, the
signing public key and the instance identity; it is shown to the owner once and
never stored by UPMS (BK-8). Archives are encrypted to the public half, so the
writer runs unattended without the secret that reads them.

**Build** (``build``), in §14.5's five steps:

1. *Database*: a repeatable-read, read-only transaction exports its snapshot;
   the tenant's ``last_position`` visible to it is the **cut** ``c``. ``pg_dump``
   writes the data of every canonical table and of ``upms_meta.tenant`` at that
   snapshot (data only; the schema is recreated by the migrations of the
   manifest's schema version). Serving-plane tables are left out.
2. *Payloads*: every payload object referenced by an event in the snapshot,
   except those of tombstoned units, read through the object store with its
   digest check. An **archive pin** (``upms_meta.archive_pin``) is held from
   before the snapshot until the build ends, at most 2 h; purge and key
   destruction must defer removals while it is held (``pinned``). A referenced
   object that is missing all the same fails the build with
   ``archive_failed{incomplete}``, and nothing is published.
3. *Keys*: the scope keys every scope and live key-inventory row names, the log
   key and the archive signing private key. The key inventory itself (wrapped
   data keys) is in the database part.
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
from dataclasses import dataclass, field
from typing import Callable

import psycopg
import pyrage
import zstandard
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from pyrage import x25519

from . import recovery_log as rl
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
REQUIRED_PARTS = ("db/canonical.dump", "db/tenant.dump", "keys/keys.json", "log/log.bin",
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
    return _dt.datetime.strptime(m["ts"], "%Y%m%dT%H%M%SZ").replace(tzinfo=_dt.timezone.utc)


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

def pinned(conn: psycopg.Connection, tenant_id: str) -> bool:
    """Whether an open build pins the tenant's payloads and key versions now.

    Purge and key destruction call this before removing a payload object or a key
    version, and defer while it holds; a pin left by a crashed build lapses at its
    expiry."""
    return conn.execute("SELECT EXISTS (SELECT 1 FROM upms_meta.archive_pin WHERE tenant_id = %s"
                        " AND expires_at > clock_timestamp())", (tenant_id,)).fetchone()[0]


# ==================================================================== build

@dataclass
class Built:
    path: str                       # the signed archive file in the staging directory
    archive_id: str
    name: str
    cut: int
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


def _pg_dump(pg_bin: str, conninfo: str, snapshot: str, out: str, selector: list[str]) -> None:
    p = subprocess.run([os.path.join(pg_bin, "pg_dump"), "-d", conninfo, f"--snapshot={snapshot}",
                        "--data-only", "-Fc", "--no-owner", "--no-privileges", *selector, "-f", out],
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise UpmsError("archive_failed", reason="incomplete", part="db",
                        detail=p.stderr.strip()[-200:])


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


def build(*, conninfo: str, tenant_id: str, instance: str, store: ObjectStore, kms,
          log: rl.RecoveryLog, log_key: bytes, recovery_public_key: str, staging_root: str,
          pg_bin: str, reserve_bytes: int = 0, prefix_deadline_s: float = PREFIX_DEADLINE_SECONDS,
          poll_s: float = 0.2, effective_mode: str = "archive",
          hook: Callable[[str], None] = lambda point: None,
          clock: Callable[[], float] = time.monotonic,
          archive_id: str | None = None, created: _dt.datetime | None = None) -> Built:
    """Build one signed archive in ``staging_root``; see the module docstring for the steps."""
    signing_private = kms.get_secret(SIGNING_SECRET)
    if signing_private is None:
        raise UpmsError("archive_failed", reason="incomplete", part="signing_key")
    archive_id = archive_id or new_archive_id()
    if _ARCHIVE_ID.fullmatch(archive_id) is None:
        raise ValueError("an archive identity is 32 hex digits")
    created = created or _dt.datetime.now(_dt.timezone.utc)
    name = archive_name(instance, created, archive_id)
    with psycopg.connect(conninfo, autocommit=True) as meta:
        # Admission (§14.5 "Staging"): staging must not breach the disk reserve; nothing changes.
        need = meta.execute(
            "SELECT pg_database_size(current_database())"
            " + coalesce((SELECT sum(payload_bytes) + 64 * count(*) FROM canonical.event"
            "             WHERE tenant_id = %s), 0)", (tenant_id,)).fetchone()[0]
        st = os.statvfs(staging_root)
        if st.f_bavail * st.f_frsize - 3 * int(need) < reserve_bytes:
            raise UpmsError("archive_failed", reason="disk_reserve")
        workdir = os.path.join(staging_root, archive_id)
        os.mkdir(workdir, 0o700)
        meta.execute("INSERT INTO upms_meta.archive_pin (archive_id, tenant_id, cut, expires_at)"
                     " SELECT %s, tenant_id, last_position, clock_timestamp() + make_interval(secs => %s)"
                     " FROM upms_meta.tenant WHERE tenant_id = %s",
                     (archive_id, PIN_SECONDS, tenant_id))
        try:
            built = _build(conninfo=conninfo, tenant_id=tenant_id, instance=instance, store=store,
                           kms=kms, log=log, log_key=log_key, signing_private=signing_private,
                           recovery_public_key=recovery_public_key, workdir=workdir, pg_bin=pg_bin,
                           prefix_deadline_s=prefix_deadline_s, poll_s=poll_s,
                           effective_mode=effective_mode, hook=hook, clock=clock,
                           archive_id=archive_id, created=created, name=name)
        except BaseException:
            shutil.rmtree(workdir, ignore_errors=True)
            raise
        finally:
            meta.execute("DELETE FROM upms_meta.archive_pin WHERE archive_id = %s", (archive_id,))
    return built


def _build(*, conninfo, tenant_id, instance, store, kms, log, log_key, signing_private,
           recovery_public_key, workdir, pg_bin, prefix_deadline_s, poll_s, effective_mode, hook,
           clock, archive_id, created, name) -> Built:
    parts = os.path.join(workdir, "parts")
    for d in ("", "db", "payloads", "keys", "log", "config"):
        os.makedirs(os.path.join(parts, d), mode=0o700, exist_ok=True)
    # Step 1: the snapshot and its cut.
    with psycopg.connect(conninfo, autocommit=True) as snap:
        snap.execute("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
        snapshot = snap.execute("SELECT pg_export_snapshot()").fetchone()[0]
        cut = snap.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                           (tenant_id,)).fetchone()[0]
        schema = [list(r) for r in snap.execute(
            "SELECT version, digest FROM upms_migration.record WHERE state = 'applied' ORDER BY version")]
        tables = [r[0] for r in snap.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'canonical'"
            " AND table_type = 'BASE TABLE' ORDER BY table_name")]
        counts = {t: snap.execute(f'SELECT count(*) FROM canonical."{t}"').fetchone()[0] for t in tables}
        hook("archive.after_snapshot")
        _pg_dump(pg_bin, conninfo, snapshot, os.path.join(parts, "db", "canonical.dump"),
                 ["-n", "canonical"])
        _pg_dump(pg_bin, conninfo, snapshot, os.path.join(parts, "db", "tenant.dump"),
                 ["-t", "upms_meta.tenant"])
        # Step 2: payloads referenced at the cut, except tombstoned units.
        refs = [r[0] for r in snap.execute(
            "SELECT e.payload_ref FROM canonical.event e WHERE e.tenant_id = %s AND NOT EXISTS"
            " (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
            "  AND t.logical_or_revision_id = e.revision_id) ORDER BY e.revision_id", (tenant_id,))]
        hook("archive.before_payloads")
        payload_bytes = 0
        for ref in refs:
            unit, digest, _run = parse_payload_ref(ref)
            try:
                data = store.get(unit, digest)
            except ObjectUnavailable:
                raise UpmsError("archive_failed", reason="incomplete", part="payloads") from None
            _write_file(os.path.join(parts, "payloads", unit), data)
            payload_bytes += len(data)
        # Step 3: keys. Every scope key a scope or a live key version names.
        scope_refs = sorted({r[0] for r in snap.execute(
            "SELECT scope_key_ref FROM canonical.scope WHERE tenant_id = %s UNION"
            " SELECT scope_key_ref FROM canonical.key_inventory WHERE tenant_id = %s"
            " AND state <> 'destroyed'", (tenant_id, tenant_id))})
        try:
            scope_keys = kms.export_scope_keys(scope_refs)
        except KeyError:
            raise UpmsError("archive_failed", reason="incomplete", part="keys") from None
        # Step 5's configuration is read at the same snapshot.
        config = [{"revision_no": r[0], "replica_enabled": r[1], "targets": r[2],
                   "recovery_public_key": r[3], "signing_public_key": r[4]}
                  for r in snap.execute(
                      "SELECT revision_no, replica_enabled, targets, recovery_public_key,"
                      " signing_public_key FROM canonical.backup_config WHERE tenant_id = %s"
                      " ORDER BY revision_no", (tenant_id,))]
        snap.execute("COMMIT")
    _write_file(os.path.join(parts, "keys", "keys.json"), json.dumps({
        "scope_keys": scope_keys, "log_key": log_key.hex(),
        "archive_signing_key": signing_private.hex()}, sort_keys=True).encode())
    # Step 4: the decision-closed log prefix.
    p, undecided = decision_closed_prefix(log, deadline_s=prefix_deadline_s, poll_s=poll_s, clock=clock)
    entries = log.entries()[:p]
    _write_file(os.path.join(parts, "log", "log.bin"), b"".join(e.framed for e in entries))
    closure = {"closure": "undecided", "positions": undecided} if undecided else {"closure": "closed"}
    # Step 5: configuration and instance identity.
    _write_file(os.path.join(parts, "config", "backup_config.json"),
                json.dumps(config, sort_keys=True).encode())
    _write_file(os.path.join(parts, "config", "instance.json"),
                json.dumps({"instance": instance, "tenant_id": tenant_id}, sort_keys=True).encode())
    files = sorted(os.path.relpath(os.path.join(d, f), parts)
                   for d, _, fs in os.walk(parts) for f in fs)
    digests = {f: _sha256_file(os.path.join(parts, f)) for f in files}
    targets = config[-1]["targets"] if config else []
    manifest = {
        "format": FORMAT, "instance": instance, "tenant_id": tenant_id, "archive_id": archive_id,
        "cut": cut, "created_at": created.isoformat(), "effective_mode": effective_mode,
        "log": {"first": 1 if p else 0, "last": p, "undecided": undecided},
        "closure": closure, "schema": schema, "row_counts": counts,
        "payloads": len(refs), "payload_bytes": payload_bytes, "parts": digests,
        "targets": [t["target_id"] for t in targets],
    }
    _write_file(os.path.join(parts, "manifest.json"), json.dumps(manifest, sort_keys=True).encode())
    hook("archive.before_encrypt")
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
    cipher = os.path.join(workdir, "archive.age")
    with open(plain, "rb") as src, open(cipher, "wb") as dst:
        pyrage.encrypt_io(src, dst, [x25519.Recipient.from_str(recipient_or_raise(recovery_public_key))])
    os.unlink(plain)
    digest = bytes.fromhex(_sha256_file(cipher))
    signature = Ed25519PrivateKey.from_private_bytes(signing_private).sign(_sign_message(archive_id, digest))
    out = os.path.join(workdir, name)
    header = json.dumps({"format": FORMAT, "archive_id": archive_id}, sort_keys=True).encode()
    with open(out, "wb") as dst, open(cipher, "rb") as src:
        dst.write(MAGIC + header + b"\n")
        shutil.copyfileobj(src, dst, 1 << 20)
        dst.write(signature + TRAILER)
        dst.flush()
        os.fsync(dst.fileno())
    os.unlink(cipher)
    return Built(path=out, archive_id=archive_id, name=name, cut=cut, created_at=created,
                 closure=closure, size=os.path.getsize(out), sha256=_sha256_file(out),
                 manifest=manifest)


def recipient_or_raise(recipient: str) -> str:
    x25519.Recipient.from_str(recipient)
    return recipient


# ==================================================================== validation (§14.4 step 1)

@dataclass
class Validated:
    archive_id: str
    manifest: dict
    root: str                       # the decrypted parts, under the caller's work directory
    files: list[str] = field(default_factory=list)
    kit_signing_public_key: str = ""

    def part(self, name: str) -> str:
        return os.path.join(self.root, name)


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
    archive_id, start, end, sig = read_header(path)
    h = hashlib.sha256()
    with open(path, "rb") as f:
        r = _Range(f, start, end)
        for b in iter(lambda: r.read(1 << 20), b""):
            h.update(b)
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(kit.signing_public_key)).verify(
            sig, _sign_message(archive_id, h.digest()))
    except (InvalidSignature, ValueError):
        raise UpmsError("archive_signature_invalid") from None
    return archive_id


def _safe_member(name: str) -> bool:
    parts = name.split("/")
    return (bool(name) and not name.startswith("/") and ".." not in parts and "." not in parts
            and "" not in parts and len(name) < 512)


def validate(path: str, kit: Kit, workdir: str) -> Validated:
    """The complete validation of §14.4 step 1, decrypting into ``workdir`` (a new directory)."""
    archive_id = verify_signature(path, kit)
    os.makedirs(workdir, mode=0o700, exist_ok=False)
    plain = os.path.join(workdir, "archive.tar.zst")
    _, start, end, _ = read_header(path)
    try:
        identity = x25519.Identity.from_str(kit.recovery_identity)
        with open(path, "rb") as f, open(plain, "wb") as out:
            pyrage.decrypt_io(_Range(f, start, end), out, [identity])
    except (pyrage.DecryptError, pyrage.IdentityError):
        raise UpmsError("recovery_key_mismatch") from None
    root = os.path.join(workdir, "parts")
    os.mkdir(root, 0o700)
    files: list[str] = []
    try:
        with open(plain, "rb") as raw, zstandard.ZstdDecompressor().stream_reader(raw) as z, \
                tarfile.open(fileobj=z, mode="r|") as tar:
            for m in tar:
                if not _safe_member(m.name) or not (m.isfile() or m.isdir()):
                    raise UpmsError("archive_failed", reason="verification_failed", part="layout")
                dest = os.path.join(root, m.name)
                if m.isdir():
                    os.makedirs(dest, mode=0o700, exist_ok=True)
                    continue
                os.makedirs(os.path.dirname(dest), mode=0o700, exist_ok=True)
                src = tar.extractfile(m)
                fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with os.fdopen(fd, "wb") as dst:
                    shutil.copyfileobj(src, dst, 1 << 20)
                files.append(m.name)
    except (tarfile.TarError, zstandard.ZstdError, FileExistsError):
        raise UpmsError("archive_failed", reason="verification_failed", part="layout") from None
    finally:
        os.unlink(plain)
    try:
        with open(os.path.join(root, "manifest.json"), "rb") as f:
            manifest = json.loads(f.read())
    except (OSError, ValueError):
        raise UpmsError("archive_failed", reason="verification_failed", part="manifest") from None
    if not isinstance(manifest, dict) or manifest.get("archive_id") != archive_id \
            or manifest.get("instance") != kit.instance:
        raise UpmsError("archive_identity_mismatch")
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
        if _sha256_file(os.path.join(root, name)) != digest:
            raise UpmsError("archive_failed", reason="verification_failed", part=name)
    return Validated(archive_id, manifest, root, present, kit.signing_public_key)


# ==================================================================== test restore (§14.5)

def test_restore(v: Validated, *, scratch_conninfo: str, pg_bin: str) -> dict:
    """Load a validated archive into an empty scratch database and check it against its manifest.

    ``scratch_conninfo`` is a superuser connection to an **empty** database that nothing
    serves. The scratch database is migrated to the manifest's schema version (whose
    migration digests must equal this code's), the data parts are loaded, and the
    report compares row counts, payload digests, the log's authenticated chain and the
    key part with the manifest. It writes nothing to the live instance and no
    unresolved-copy entry. Replaying the log (§14.4 step 3) comes with restore.
    """
    m = v.manifest
    known = {mig.version: mig.digest() for mig in migrate.MIGRATIONS}
    for version, digest in m["schema"]:
        if known.get(version) != digest:
            raise UpmsError("schema_unsupported", schema_version=version)
    target = max(version for version, _ in m["schema"])
    migrate.migrate(scratch_conninfo, tuple(x for x in migrate.MIGRATIONS if x.version <= target))
    for part in ("db/tenant.dump", "db/canonical.dump"):
        p = subprocess.run([os.path.join(pg_bin, "pg_restore"), "-d", scratch_conninfo, "--data-only",
                            "--disable-triggers", "--single-transaction", v.part(part)],
                           capture_output=True, text=True)
        if p.returncode != 0:
            raise UpmsError("archive_failed", reason="verification_failed", part=part,
                            detail=p.stderr.strip()[-200:])
    report: dict = {"archive_id": v.archive_id, "cut": m["cut"], "signature": "valid",
                    "digests": "valid"}
    keys = json.loads(open(v.part("keys/keys.json"), "rb").read())
    with psycopg.connect(scratch_conninfo, autocommit=True) as c:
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
            f = v.part(f"payloads/{unit}")
            if not os.path.exists(f) or _sha256_file(f) != digest:
                bad += 1
        report["payloads"] = {"referenced": len(refs), "in_archive": m["payloads"], "mismatched": bad}
        scope_refs = {r[0] for r in c.execute(
            "SELECT scope_key_ref FROM canonical.scope UNION"
            " SELECT scope_key_ref FROM canonical.key_inventory WHERE state <> 'destroyed'")}
        report["scope_keys_missing"] = sorted(scope_refs - set(keys["scope_keys"]))
        last = c.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                         (m["tenant_id"],)).fetchone()
        report["cut_matches"] = last is not None and last[0] == m["cut"]
    with open(v.part("log/log.bin"), "rb") as f:
        frames, end = rl.read_frames(f.read())
    chain = rl.authenticated_prefix(bytes.fromhex(keys["log_key"]), frames)
    report["log"] = {"entries": len(frames), "authenticated": len(chain),
                     "expected": m["log"]["last"], "trailing_bytes": os.path.getsize(v.part("log/log.bin")) - end}
    # A restored instance signs later archives with this key, so the owner's kit must verify it.
    report["signing_key_matches_kit"] = (
        signing_public_hex(bytes.fromhex(keys["archive_signing_key"])) == v.kit_signing_public_key)
    report["ok"] = (report["row_counts_match"] and bad == 0 and len(refs) == m["payloads"]
                    and not report["scope_keys_missing"] and report["cut_matches"]
                    and len(chain) == len(frames) == m["log"]["last"]
                    and report["log"]["trailing_bytes"] == 0 and report["signing_key_matches_kit"])
    return report
