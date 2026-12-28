"""Optional backup: configuration, targets, publication, inventory and the protection statement.

D4 0.48 §14.5 (core 6.29 §12.7; D-163 to D-167). The archive itself is built and
validated by ``archive``.

**Configuration** is a ``backup_config`` revision, committed log-first
(``BackupConfig``): the replica switch, the archive targets and the two public
keys. Only the tenant's human owner may change it. Two targets may not name one
physical place (F-I5B-01), and a target identity keeps its class and locator for
good: moving a target is a new target (F-I5S-02).

**Kit activation is two-phase** (F-I5B-04). ``offer_kit`` generates a recovery
key pair (the signing key is created once and kept in the key store) and returns
a ``KitOffer`` holding the kit in memory, with a confirmation code printed on the
kit. Nothing is committed until ``KitOffer.activate`` receives that code from the
owner, which shows the owner has the kit in hand; only then does the new public
key become the configured one. A crash before activation leaves the earlier
configuration in force; activation is retryable by an identity derived from the
recovery public key. The recovery private key is never written anywhere by UPMS.

**Inventory.** Every write, verification, replacement, removal and failure of a
copy is an ``archive_copy`` operation entry of the recovery log and a
``backup_inventory`` row, committed log-first (``ArchiveCopy``) by the
``recovery`` service principal. A copy's identity, target, name, cut, cut time
and closure are fixed when it is first recorded; a later transition must repeat
them exactly and names the prior state as its precondition (F-I5B-09). Each row
also says whether bytes of the copy **may still exist** on the target, whatever
its state, until a deletion has been verified (F-I5B-05).

**One writer per tenant** (F-I5B-02, F-I5U-02). ``Writer.run`` holds the
tenant's archive lock across the build, recovery and publication, so no two runs,
recoveries or policy deletions overlap: an exclusive ``flock`` on a file in the
data directory, which lasts until the run returns or its process dies, and a
PostgreSQL advisory lock, which alone would end with a lost session.
The canonical commit lock is never held across a transfer. Abandoned build files
are removed before disk admission. After admission,
a private staging receipt preserves the attempt identity through preflight and
build. Target cleanup and publication follow a successful build. A build refused
at the reserve leaves no copy or inventory entry (SC-I5S-01).

**Publication** (``publish``), per target, never writing over or renaming onto
an existing name (F-D442-04):

1. record the copy ``staged`` (may exist); write ``⟨name⟩.partial`` with
   exclusive creation;
2. verify it (local: ``fsync``, read back, size and SHA-256; remote: the
   provider's SHA-256 when offered, else download and hash);
3. move it to ``⟨name⟩`` (local: a hard link, which fails if the name exists,
   then unlink the partial and ``fsync`` the directory; remote: a server-side
   move with ``--ignore-existing`` after checking the name is free). A target
   that cannot move receives the upload straight under ``⟨name⟩``;
4. verify the final name and digest and commit ``current`` with a sealed result
   and a durable decision. Keep the byte witness in the transition. Retention
   and protection recheck it at the target.

On any failure, and in recovery after a crash, the writer deletes only names the
copy has claimed **and** whose first bytes are this archive's header
(``archive.ownership``); a claimed name holding anything else is kept, *may
exist* and reported, never counted as gone (F-I5S-01, F-I5T-02). It verifies each deletion by listing and
records what may remain: a remote copy whose deletion was verified becomes
``provider_held``; one whose deletion could not be verified stays ``failed`` with
*may exist*, and is retried at every run.

**Target namespace.** rclone has no conditional create, and cleanup deletes a
name by path after reading its header. Every target folder, local or remote, is
therefore required to be **exclusive to this instance** (profile 0.55 §3.5,
proposed, for remote folders; the writer applies it to local ones too, F-I5T-01),
and the tenant's archive lock makes this writer its only writer, so the check of
the listing before a put or move cannot race another UPMS writer;
``--ignore-existing`` also refuses to replace an existing name. A foreign writer
in a target folder is outside the guarantee (reading I-21).

**Protection statement** (``protection``): the dated observation, past publications,
latest attempts, loss boundary and the one-line L0 warning.
"""
from __future__ import annotations

import datetime as _dt
import fcntl
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
import threading
import zlib
from contextlib import contextmanager, nullcontext, suppress
from dataclasses import dataclass, field
from typing import Callable, Protocol

import psycopg
from cryptography.exceptions import InvalidTag
from psycopg.types.json import Jsonb

from .db.serving import connect
from . import archive_looks
from . import archive, backup_work, crypto, disable_marker, gateb_entry
from .committer import Txn
from .errors import UpmsError
from .ids import is_id, new_id
from .logged import LoggedOperations, Prepared

CLASSES = ("local", "declared_off_machine", "remote")
POLICIES = ("single", "dated")
DEFAULT_KEEP_LATEST = 3                     # §22
DEFAULT_SCHEDULE = {"daily_at": "03:00"}    # §22
STAGING_STATES = ("staged", "verified")
# Recovery-service transitions (§14.5 inventory). ``failed`` → ``failed`` clears *may exist*
# once removal is verified on a local target. The owner's ``failed`` → ``attested_destroyed``
# transition is applied by the attestation operation.
TRANSITIONS = {
    None: {"staged"},
    "staged": {"verified", "failed", "provider_held"},
    "verified": {"verified", "current", "failed", "provider_held"},
    "current": {"replaced", "removed", "provider_held", "unreachable"},
    "unreachable": {"current", "replaced", "removed", "provider_held"},
    "failed": {"failed", "provider_held"},
    "provider_held": {"expired_by_provider_policy", "attested_destroyed"},
}
HARD_DELETE = {"drive": ["--drive-use-trash=false"], "onedrive": ["--onedrive-hard-delete"],
               "mega": ["--mega-hard-delete"], "local": []}
_TIME = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
_REASON = re.compile(r"^[a-z_]{1,40}$")


def _staging_state(path: str) -> os.stat_result | None:
    """A managed staging path's state: its ``lstat`` while it remains, ``None`` only once the file
    system confirms it absent. Any other failure to inspect it (a permission or I/O error) is not
    absence, so it refuses (F-I7S-01): the staging record that holds the path is then kept."""
    try:
        return os.lstat(path)
    except FileNotFoundError:
        return None
    except OSError:
        raise UpmsError("archive_failed", reason="incomplete", detail="staging_not_cleared") from None


def _now() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


# ==================================================================== configuration (§5.2, §14.5)

def _expiry(retention):
    from .reconcile import expiry

    return expiry(retention, _now())


def _check_target(t: object) -> dict:
    if not isinstance(t, dict):
        raise UpmsError("plan_invalid", reason="backup_target")
    allowed = {"target_id", "class", "policy", "keep_latest", "schedule", "retention", "locator"}
    if not set(t) <= allowed or not {"target_id", "class", "policy", "locator"} <= set(t):
        raise UpmsError("plan_invalid", reason="backup_target")
    if not is_id(t["target_id"]) or t["class"] not in CLASSES or t["policy"] not in POLICIES:
        raise UpmsError("plan_invalid", reason="backup_target")
    keep = t.get("keep_latest", DEFAULT_KEEP_LATEST if t["policy"] == "dated" else None)
    if t["policy"] == "dated" and (not isinstance(keep, int) or isinstance(keep, bool) or keep < 1):
        raise UpmsError("plan_invalid", reason="keep_latest")
    if t["policy"] == "single":
        keep = None
    schedule = t.get("schedule", DEFAULT_SCHEDULE)
    if not isinstance(schedule, dict) or set(schedule) != {"daily_at"} \
            or not isinstance(schedule["daily_at"], str) or not _TIME.fullmatch(schedule["daily_at"]):
        raise UpmsError("plan_invalid", reason="schedule")
    retention = t.get("retention", "unknown")
    if retention != "unknown" and not (isinstance(retention, dict) and set(retention) == {"seconds"}
                                       and isinstance(retention["seconds"], int)
                                       and not isinstance(retention["seconds"], bool)
                                       and retention["seconds"] >= 0):
        raise UpmsError("plan_invalid", reason="retention")
    _expiry(retention)
    loc = t["locator"]
    if t["class"] in ("local", "declared_off_machine"):
        if not (isinstance(loc, dict) and set(loc) == {"path"} and isinstance(loc["path"], str)
                and os.path.isabs(loc["path"]) and ".." not in loc["path"].split("/")):
            raise UpmsError("plan_invalid", reason="locator")
        loc = {"path": os.path.normpath(loc["path"])}
    else:
        # A remote is named, never credentialed: the rclone remote, a path, its backend type,
        # and whether it can move server-side. The token stays in upms-backup's file (§3.2).
        if not (isinstance(loc, dict) and {"remote", "path", "backend"} <= set(loc) <= {"remote", "path", "backend", "can_move"}
                and isinstance(loc["remote"], str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", loc["remote"])
                and isinstance(loc["path"], str) and ".." not in loc["path"].split("/")
                and loc["backend"] in HARD_DELETE and isinstance(loc.get("can_move", True), bool)):
            raise UpmsError("plan_invalid", reason="locator")
        loc = {"remote": loc["remote"], "path": loc["path"].rstrip("/"), "backend": loc["backend"],
               "can_move": loc.get("can_move", True)}
    return {"target_id": t["target_id"], "class": t["class"], "policy": t["policy"],
            "keep_latest": keep, "schedule": schedule, "retention": retention, "locator": loc}


def place_of(t: dict) -> tuple:
    """The place a target names as configured, for the configuration's own alias check
    (F-I5B-01): a local path is its real path, a remote its remote name and path. The writer's
    preflight compares physical places (``physical_place``) before every run."""
    loc = t["locator"]
    if t["class"] == "remote":
        return ("remote", loc["remote"], loc["path"].strip("/"))
    return ("dir", os.path.realpath(loc["path"]))


# rclone backends that wrap other remotes. Their own type says nothing about where the bytes
# live, so a target through one is unresolved and refused (F-I5T-03). ``alias`` is followed.
WRAPPER_BACKENDS = frozenset({"union", "combine", "crypt", "chunker", "hasher", "compress", "cache"})


def _join(a: str, b: str) -> str:
    """rclone's root join: an empty root keeps the suffix as it is, relative or not (F-I5U-01)."""
    if not b.strip("/"):
        return a
    if not a:
        return b
    return a.rstrip("/") + "/" + b.lstrip("/")


def _local(path: str) -> tuple | None:
    """A local directory as rclone reaches it. A relative path depends on the working directory
    of whichever rclone process runs, so it is unresolved, never guessed (F-I5U-01)."""
    return ("local", None, path) if os.path.isabs(path) else None


def _dotted(path: str) -> bool:
    """Whether a path has a ``.`` or ``..`` part. rclone cleans such a path lexically before the
    file system sees it, while the real path follows symbolic links first, so the two can name
    different directories; such a path is not resolved at all (F-I5V-01)."""
    return any(p in (".", "..") for p in path.split("/"))


def _resolve(remote: str, path: str, dump: dict | None, depth: int = 0) -> tuple | None:
    """``(backend type, remote, path)`` after following ``alias`` remotes; type ``local`` names a
    local directory, always by an absolute path. ``None`` when it cannot be read: no
    configuration, an unknown remote, a wrapper backend, an on-the-fly or connection-string
    remote, too deep a chain, a path with a ``.`` or ``..`` part anywhere in the chain, or a
    local directory reached by a relative path."""
    if dump is None or depth > 8 or remote not in dump or _dotted(path):
        return None
    kind, inner = dump[remote].get("type"), dump[remote].get("remote")
    if kind == "alias":
        if not inner:
            return None
        if ":" in inner and not inner.startswith("/"):
            r, _, sub = inner.partition(":")
            return _resolve(r, _join(sub, path), dump, depth + 1) if r else None
        joined = _join(inner, path)
        return None if _dotted(joined) else _local(joined)
    if kind is None or kind in WRAPPER_BACKENDS:
        return None
    if kind == "local":
        return _local(path)
    return (kind, remote, path)


def _local_path(t: dict, rclone_dump: dict | None) -> str | None:
    """The local path a target names, its symbolic links kept, or ``None`` for remote storage."""
    loc = t["locator"]
    if t["class"] != "remote":
        return loc["path"]
    r = _resolve(loc["remote"], loc["path"], rclone_dump)
    return r[2] if r is not None and r[0] == "local" else None


def storage_dir(t: dict, rclone_dump: dict | None) -> str | None:
    """The local directory a target's bytes are written to, or ``None`` for remote storage."""
    path = _local_path(t, rclone_dump)
    return None if path is None else os.path.realpath(path)


def physical_place(t: dict, rclone_dump: dict | None) -> tuple:
    """The place a target's bytes live, as the preflight compares them (F-I5S-03, F-I5T-03).

    Anything on a local file system (a local target, or an rclone remote that resolves through
    ``alias`` remotes to type ``local``) is the device and inode of its directory, so bind
    mounts, symbolic links and aliases compare equal; a directory that its name does not reach now
    is its real path as text. Any other remote is its backend type, the resolved remote name and path. A remote
    whose chain cannot be read (``_resolve``) is ``unresolved``."""
    loc = t["locator"]
    if t["class"] == "remote":
        r = _resolve(loc["remote"], loc["path"], rclone_dump)
        if r is None:
            return ("unresolved", loc["remote"])
        kind = r[0]
        if kind != "local":
            return ("remote", kind, r[1], r[2].strip("/"))
    path = _local_path(t, rclone_dump)
    try:
        st = os.stat(path)          # by its name: realpath would pass over a missing part of it
    except OSError:
        return ("dir", os.path.realpath(path))
    return ("inode", st.st_dev, st.st_ino)


def off_machine(t: dict, rclone_dump: dict | None) -> bool:
    """Whether a target's copies count as off this machine (core 6.29 §12.7; F-I5U-03): a remote
    target whose bytes resolve to a provider backend. A remote that resolves to a local directory
    (an rclone ``local`` remote, or an alias to one) is on this machine, and a remote whose chain
    cannot be read is not verified; neither counts. The transport label alone never does."""
    return t["class"] == "remote" and physical_place(t, rclone_dump)[0] == "remote"


def _binding(t: dict) -> tuple:
    """What a target identity is bound to for good: its class and locator (``can_move`` aside)."""
    return (t["class"], json.dumps({k: v for k, v in t["locator"].items() if k != "can_move"}, sort_keys=True))


def rclone_config_dump(config: str | None, rclone: str = "rclone") -> dict | None:
    """Each configured rclone remote's backend type and, for an ``alias``, the remote it names;
    nothing else of the configuration (no credential) is kept."""
    if config is None or not os.path.exists(config):
        return None
    try:
        p = subprocess.run([rclone, "--config", config, "config", "dump"], capture_output=True, text=True,
                           timeout=60, env={"PATH": os.environ.get("PATH", ""), "ORT_DISABLE_TELEMETRY": "1"})
        data = json.loads(p.stdout) if p.returncode == 0 else {}
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None
    return {name: {"type": v.get("type"), "remote": v.get("remote") if v.get("type") == "alias" else None}
            for name, v in data.items() if isinstance(v, dict)}


_SNAPSHOT_PREFIX = ".upms-run-"


def _snapshot_config(config: str | None, tenant_id: str) -> tuple[str | None, str | None]:
    """One run's copy of the rclone configuration: ``(path, directory to remove)``, or
    ``(None, None)`` when no complete, checked copy could be made.

    Every target operation of a run, from the preflight's resolution to the last verification,
    reads this copy, so a change to the owner's configuration during the run cannot move the
    destination away from the place the preflight resolved and recorded (F-I5W-01).

    * The original is opened without following a final symbolic link and without waiting
      (``O_NONBLOCK``: a FIFO cannot hold the run, F-I5X-04); the descriptor must then be a
      regular file of this user with no group or other permission, and its bytes are read from
      that descriptor, to the size it reported.
    * The copy is written mode 0600 into a new mode-0700 directory beside the configuration
      (``upms-backup``'s private directory, never the data directory, an archive or a log),
      every byte of it, partial writes resumed (F-I5X-02), and synchronized.
    * Any failure, the close of the original's descriptor included (F-I5Y-01), gives
      ``(None, None)``: there is then **no** configuration for the run, so
      every remote is unresolved and refused, and the original path is never used in its place,
      whatever it becomes later in the run (F-I5X-01).
    * From the moment its directory exists until it is handed over, this function attempts to
      remove the copy on every failure (F-I5X-03); after handover the run attempts it when it
      ends. A failed removal is not reported. What a failed removal or a killed run left is
      attempted again by the tenant's next run before it makes its own copy
      (``_sweep_snapshots``), but only beside the configuration's present path and only for
      directories named for this tenant; a persistent failure leaves a private copy behind
      (F-I5Y-02).

    Credentials an rclone process refreshes during the run are written to the copy and dropped
    with it, so the owner's file keeps the refresh token it had. That assumes the provider does
    not replace the refresh token when it is used; this is not probed, and a provider that did
    would need the refreshed token written back (a claim limit of reading I-38)."""
    if config is None:
        return None, None
    try:
        fd = os.open(config, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_NOCTTY)
    except OSError:
        return None, None                       # missing or unreadable: no configuration
    chunks = None
    try:
        st = os.fstat(fd)
        if stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid() and not st.st_mode & 0o077:
            chunks = []                         # this user's private regular file
            while chunk := os.read(fd, 1 << 16):
                chunks.append(chunk)
    except OSError:
        chunks = None
    finally:
        try:
            os.close(fd)                        # not retried (close(2)); a failed close rejects
        except OSError:
            chunks = None
    if chunks is None:
        return None, None
    data = b"".join(chunks)
    if len(data) != st.st_size:
        return None, None                       # changed while it was read
    try:
        d = tempfile.mkdtemp(prefix=f"{_SNAPSHOT_PREFIX}{tenant_id}-",
                             dir=os.path.dirname(os.path.abspath(config)))
    except OSError:
        return None, None
    handed_over = False
    try:
        path = os.path.join(d, "rclone.conf")
        out = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        try:
            rest = memoryview(data)
            while rest:
                n = os.write(out, rest)
                if n <= 0:
                    raise OSError("short write")
                rest = rest[n:]
            os.fsync(out)
        finally:
            os.close(out)
        if os.path.getsize(path) != len(data):
            return None, None
        handed_over = True
        return path, d
    except OSError:
        return None, None
    finally:
        if not handed_over:
            shutil.rmtree(d, ignore_errors=True)


def _sweep_snapshots(config: str | None, tenant_id: str) -> None:
    """Remove the copies earlier runs of this tenant left beside the configuration (a removal
    that failed, or a killed run). Runs under the tenant's archive lock, so no live run of the
    tenant on this host owns one (reading I-36)."""
    if config is None:
        return
    parent = os.path.dirname(os.path.abspath(config))
    mine = re.compile(rf"^{re.escape(_SNAPSHOT_PREFIX + tenant_id)}-[A-Za-z0-9_]{{8}}$")
    try:
        names = os.listdir(parent)
    except OSError:
        return
    for n in names:
        if not mine.fullmatch(n):
            continue
        p = os.path.join(parent, n)
        try:
            if not stat.S_ISDIR(os.lstat(p).st_mode):
                continue
        except OSError:
            continue
        shutil.rmtree(p, ignore_errors=True)


def _owner(conn: psycopg.Connection, tenant_id: str) -> str | None:
    row = conn.execute("SELECT s.owner FROM canonical.scope s JOIN canonical.principal p"
                       " ON p.principal_id = s.owner WHERE s.tenant_id = %s AND s.scope_type = 'personal'"
                       " AND p.principal_kind = 'human' ORDER BY s.scope_id LIMIT 1", (tenant_id,)).fetchone()
    return row[0] if row else None


def _personal_scope(conn: psycopg.Connection, tenant_id: str) -> str:
    row = conn.execute("SELECT s.scope_id FROM canonical.scope s JOIN canonical.principal p"
                       " ON p.principal_id = s.owner WHERE s.tenant_id = %s AND s.scope_type = 'personal'"
                       " AND p.principal_kind = 'human' ORDER BY s.scope_id LIMIT 1", (tenant_id,)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    return row[0]


def current_config(conn: psycopg.Connection, tenant_id: str) -> dict | None:
    row = conn.execute("SELECT revision_no, replica_enabled, targets, recovery_public_key,"
                       " signing_public_key FROM canonical.backup_config WHERE tenant_id = %s"
                       " ORDER BY revision_no DESC LIMIT 1", (tenant_id,)).fetchone()
    if row is None:
        return None
    return {"revision_no": row[0], "replica_enabled": row[1], "targets": row[2],
            "recovery_public_key": row[3], "signing_public_key": row[4]}


class BackupConfig:
    """A ``backup_config`` revision (§5.2, §14.1) as a log-first operation.

    Arguments: ``expected_revision`` (0 before the first), ``replica_enabled``,
    ``targets`` and the two public keys. The replayable state is the complete
    configuration with its revision number and no credential. Only the tenant's
    human owner may commit it. The daemon checks re-authenticated direct entry
    and a stated reason before submitting a command (R-25, I-27).
    """

    kind = "backup_config"

    def __init__(self, tenant_id: str) -> None:
        self.tenant_id = tenant_id

    def validate(self, args: dict) -> dict:
        if set(args) != {"expected_revision", "replica_enabled", "targets", "recovery_public_key",
                         "signing_public_key"}:
            raise UpmsError("plan_invalid", reason="backup_config_arguments")
        exp = args["expected_revision"]
        if not isinstance(exp, int) or isinstance(exp, bool) or exp < 0 \
                or not isinstance(args["replica_enabled"], bool) or not isinstance(args["targets"], list):
            raise UpmsError("plan_invalid", reason="backup_config_arguments")
        targets = [_check_target(t) for t in args["targets"]]
        if len({t["target_id"] for t in targets}) != len(targets):
            raise UpmsError("plan_invalid", reason="backup_target")
        if len({place_of(t) for t in targets}) != len(targets):    # rclone types are checked at run time
            raise UpmsError("plan_invalid", reason="target_alias")
        rk, sk = args["recovery_public_key"], args["signing_public_key"]
        if targets and (rk is None or sk is None):
            raise UpmsError("plan_invalid", reason="backup_keys")
        try:
            if rk is not None:
                archive.recipient_or_raise(rk)
            if sk is not None and len(bytes.fromhex(sk)) != 32:
                raise ValueError
        except Exception:
            raise UpmsError("plan_invalid", reason="backup_keys") from None
        return {"expected_revision": exp, "replica_enabled": args["replica_enabled"],
                "targets": targets, "recovery_public_key": rk, "signing_public_key": sk}

    def authorize(self, conn: psycopg.Connection, principal: str, state: dict) -> None:
        if principal != _owner(conn, self.tenant_id):
            raise UpmsError("forbidden")

    def _current(self, conn: psycopg.Connection) -> int:
        return conn.execute("SELECT coalesce(max(revision_no), 0) FROM canonical.backup_config"
                            " WHERE tenant_id = %s", (self.tenant_id,)).fetchone()[0]

    def prepare(self, conn: psycopg.Connection, principal: str, state: dict) -> Prepared:
        current = self._current(conn)
        if current != state["expected_revision"]:
            raise UpmsError("revision_conflict", current_revision=str(current))
        # A target identity is bound to its class and locator for good: copies are found by
        # target identity, so rebinding one would move its copies' records without their bytes
        # (F-I5S-02). Moving a target is a new target.
        bound = {}
        for (old,) in conn.execute("SELECT targets FROM canonical.backup_config WHERE tenant_id = %s",
                                   (self.tenant_id,)).fetchall():
            for o in old:
                bound[o["target_id"]] = _binding(o)
        if any(t["target_id"] in bound and bound[t["target_id"]] != _binding(t) for t in state["targets"]):
            raise UpmsError("plan_invalid", reason="target_rebound")
        s = {k: state[k] for k in ("replica_enabled", "targets", "recovery_public_key", "signing_public_key")}
        s["revision_no"] = current + 1
        return Prepared(replayable_state=s, allocated_ids=[new_id()], needed_refs=[],
                        preconditions={"current_revision": current},
                        result_scope=_personal_scope(conn, self.tenant_id))

    def preconditions_hold(self, conn: psycopg.Connection, entry: dict) -> bool:
        return self._current(conn) == entry["preconditions"]["current_revision"]

    def _write(self, txn: Txn, entry: dict) -> None:
        s = entry["replayable_state"]
        txn.conn.execute(
            "INSERT INTO canonical.backup_config (tenant_id, revision_no, commit_position, committed_at,"
            " replica_enabled, targets, recovery_public_key, signing_public_key)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (txn.tenant_id, s["revision_no"], txn.position, txn.committed_at, s["replica_enabled"],
             Jsonb(s["targets"]), s["recovery_public_key"], s["signing_public_key"]))
        cid = entry["allocated_ids"][0]
        scope = _personal_scope(txn.conn, txn.tenant_id)
        txn.insert("record", {"revision_id": cid, "logical_id": cid, "kind": "control",
                              "home_scope": scope, "owner": entry["request_binding"]["principal"],
                              "schema_version": 1, "source_classes": ["A"]})
        txn.insert("control", {"revision_id": cid, "control_kind": "backup_config",
                               "target_refs": [str(s["revision_no"])], "state": "applied"})

    def apply_live(self, txn: Txn, entry: dict) -> dict:
        current = self._current(txn.conn)
        if current != entry["preconditions"]["current_revision"]:
            raise UpmsError("revision_conflict", current_revision=str(current))
        self._write(txn, entry)
        return {"revision_no": entry["replayable_state"]["revision_no"],
                "control_id": entry["allocated_ids"][0]}

    def apply_decided(self, txn: Txn, entry: dict) -> None:
        s = entry["replayable_state"]
        row = txn.conn.execute("SELECT 1 FROM canonical.backup_config WHERE tenant_id = %s AND"
                               " revision_no = %s", (txn.tenant_id, s["revision_no"])).fetchone()
        if row is None and self._current(txn.conn) < s["revision_no"]:
            self._write(txn, entry)


# ==================================================================== inventory (§5.2, §14.1)

def check_closure(c: object) -> dict:
    """A closure is exactly one of three shapes (F-I5B-09)."""
    if c == {"closure": "closed"} or c == {"closure": "unknown"}:
        return dict(c)
    if isinstance(c, dict) and set(c) == {"closure", "positions"} and c["closure"] == "undecided":
        pos = c["positions"]
        if isinstance(pos, list) and pos and all(isinstance(p, int) and not isinstance(p, bool) and p >= 1
                                                 for p in pos) and pos == sorted(set(pos)):
            return {"closure": "undecided", "positions": list(pos)}
    raise UpmsError("plan_invalid", reason="closure")


IMMUTABLE = ("archive_id", "target_id", "name", "cut", "cut_at", "closure", "off_machine")


class ArchiveCopy:
    """One transition of one archive copy (§14.1 ``archive_copy``) as a log-first operation.

    Arguments: ``archive_id``, ``target_id``, ``name``, ``cut``, ``cut_at``, ``closure``,
    ``state``, ``prior_state``, ``may_exist``, ``claimed`` (the names on the target this copy
    has claimed: each is ``name`` or ``name.partial``), ``off_machine`` (whether the bytes are
    written to a provider backend, resolved when the copy is staged: immutable, F-I5V-02),
    ``backup_id`` (absent for a new copy)
    and optionally ``failure``, ``exit_basis`` (reason classes) and ``attempt``
    (``succeeded`` or ``failed``, set once when the publication attempt concludes).
    The first ``current`` transition can carry the final file's size and digest
    in its logged state. Only the
    ``recovery`` service principal writes it. A transition must repeat the copy's immutable
    fields exactly; its precondition is the copy's prior state.
    """

    kind = "archive_copy"

    def __init__(self, tenant_id: str) -> None:
        self.tenant_id = tenant_id
        self.ops = None

    def validate(self, args: dict) -> dict:
        need = {"archive_id", "target_id", "name", "cut", "cut_at", "closure", "state", "prior_state",
                "may_exist", "claimed", "off_machine"}
        if not need <= set(args) <= need | {"backup_id", "failure", "exit_basis", "attempt", "rotation_due",
                                           "publication", "cut_history", "never_sent"}:
            raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        if args["state"] not in TRANSITIONS.get(args["prior_state"], set()) \
                or (args["prior_state"] is None) != ("backup_id" not in args) \
                or not archive._ARCHIVE_ID.fullmatch(str(args["archive_id"])) \
                or not is_id(args["target_id"]) or not isinstance(args["cut"], int) \
                or isinstance(args["cut"], bool) or args["cut"] < 0 \
                or not isinstance(args["name"], str) or not archive.NAME.fullmatch(args["name"]) \
                or not isinstance(args["may_exist"], bool) or not isinstance(args["off_machine"], bool):
            raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        try:
            _dt.datetime.fromisoformat(args["cut_at"])
        except (TypeError, ValueError):
            raise UpmsError("plan_invalid", reason="archive_copy_arguments") from None
        for f in ("failure", "exit_basis"):
            if args.get(f) is not None and not (isinstance(args[f], str) and _REASON.fullmatch(args[f])):
                raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        if "backup_id" in args and not is_id(args["backup_id"]):
            raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        claimed = args["claimed"]
        if not isinstance(claimed, list) or len(set(claimed)) != len(claimed) \
                or not set(claimed) <= {args["name"], args["name"] + ".partial"}:
            raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        if args.get("attempt") not in (None, "succeeded", "failed"):
            raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        if ("cut_history" in args and (args["prior_state"] is not None or not is_id(args["cut_history"]))
                or "never_sent" in args and (args["never_sent"] is not True or args["prior_state"] != "staged"
                    or args["state"] != "failed" or args["may_exist"] or args.get("failure") != "name_exists")):
            raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        out = dict(args)
        if "publication" in args:
            p = args["publication"]
            if (args["state"] != "current" or args.get("attempt") != "succeeded"
                    or not isinstance(p, dict) or p.keys() != {"size", "sha256"}
                    or type(p["size"]) is not int or p["size"] <= 0
                    or not re.fullmatch(r"[0-9a-f]{64}", str(p["sha256"]))):
                raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        if "rotation_due" in args:
            try:
                due = _dt.datetime.fromisoformat(args["rotation_due"])
                if due.utcoffset() is None or args["state"] != "provider_held":
                    raise ValueError
            except (TypeError, ValueError):
                raise UpmsError("plan_invalid", reason="retention") from None
            out["rotation_due"] = due.astimezone(_dt.timezone.utc).isoformat()
        out["claimed"] = sorted(claimed)
        out["closure"] = check_closure(args["closure"])
        return out

    def authorize(self, conn: psycopg.Connection, principal: str, state: dict) -> None:
        row = conn.execute("SELECT 1 FROM canonical.principal WHERE principal_id = %s AND tenant_id = %s"
                           " AND principal_kind = 'service' AND service_name = 'recovery'",
                           (principal, self.tenant_id)).fetchone()
        if row is None:
            raise UpmsError("forbidden")

    def _row(self, conn, backup_id: str | None) -> dict | None:
        if backup_id is None:
            return None
        r = conn.execute("SELECT state, archive_id, target, name, lower(covered_positions), cut_at, closure,"
                         " off_machine FROM canonical.backup_inventory WHERE backup_id = %s AND tenant_id = %s",
                         (backup_id, self.tenant_id)).fetchone()
        if r is None:
            return {"state": "absent"}
        return {"state": r[0], "archive_id": r[1], "target_id": r[2], "name": r[3], "cut": r[4],
                "cut_at": r[5].isoformat(), "closure": r[6], "off_machine": r[7]}

    def _check(self, conn, s: dict, prior: str | None) -> None:
        row = self._row(conn, s["backup_id"] if prior is not None else None)
        if (row["state"] if row else None) != prior:
            raise UpmsError("revision_conflict")
        if s["state"] == "expired_by_provider_policy":
            due = conn.execute("SELECT rotation_due FROM canonical.backup_inventory WHERE backup_id = %s"
                               " AND tenant_id = %s", (s["backup_id"], self.tenant_id)).fetchone()[0]
            if due is None or due > _now() or s["may_exist"] or s.get("exit_basis") != s["state"]:
                raise UpmsError("revision_conflict", reason="retention_pending")
        if row is not None:
            same = all(row[k] == s[k] if k != "cut_at"
                       else _dt.datetime.fromisoformat(row[k]) == _dt.datetime.fromisoformat(s[k])
                       for k in IMMUTABLE)
            if not same:
                raise UpmsError("plan_invalid", reason="archive_copy_identity")

    def prepare(self, conn: psycopg.Connection, principal: str, state: dict) -> Prepared:
        new = state["prior_state"] is None
        backup_id = new_id() if new else state["backup_id"]
        s = {k: v for k, v in state.items() if k != "prior_state"}
        s["backup_id"] = backup_id
        self._check(conn, s, state["prior_state"])
        scope = _personal_scope(conn, self.tenant_id)
        if self.ops is not None and self._checks_result_key(s):
            self.ops.committer._check_archive_result_key(conn, scope)
        s["time"] = _now().isoformat()
        return Prepared(replayable_state=s, allocated_ids=[backup_id] if new else [],
                        needed_refs=[], preconditions={"prior_state": state["prior_state"]},
                        result_scope=scope)

    @staticmethod
    def _checks_result_key(state):
        return (state["state"] == "failed" or state.get("attempt") == "failed"
                or state["state"] == "staged" and not state["may_exist"] and not state["claimed"])

    def preconditions_hold(self, conn: psycopg.Connection, entry: dict) -> bool:
        try:
            self._check(conn, entry["replayable_state"], entry["preconditions"]["prior_state"])
            self._check_publication(conn, entry)
            return True
        except UpmsError:
            return False

    def _check_publication(self, conn, entry):
        state = entry["replayable_state"]
        if state["state"] != "current" or state.get("attempt") != "succeeded":
            return
        at_cut = conn.execute(
            "SELECT revision_no, targets FROM canonical.backup_config WHERE tenant_id = %s AND commit_position <= %s"
            " ORDER BY revision_no DESC LIMIT 1", (self.tenant_id, state["cut"])).fetchone()
        if at_cut is None or not any(t["target_id"] == state["target_id"] for t in at_cut[1]):
            # Unconfigured legacy inventory rows carry no publication witness.
            return
        config = current_config(conn, self.tenant_id)
        if config is None or config["revision_no"] != at_cut[0]:
            raise UpmsError("revision_conflict")

    def _write(self, txn: Txn, s: dict, new: bool) -> None:
        at = _dt.datetime.fromisoformat(s["time"])
        current_at = at if s["state"] == "current" else None
        # Private source replay also runs on pre-custody schemas.
        custody, = txn.conn.execute("SELECT to_regproc('upms_meta.archive_history') IS NOT NULL").fetchone()
        if new:
            txn.conn.execute(
                "INSERT INTO canonical.backup_inventory (backup_id, tenant_id, commit_position, committed_at,"
                " kind, covered_positions, location, rotation_due, archive_id, target, name, state, closure,"
                " exit_basis, state_at, current_at, cut_at, may_exist, claimed_names, attempt, attempt_at,"
                " failure, off_machine" + (", cut_history, may_have_written" if custody else "") + ")"
                " VALUES (%s, %s, %s, %s, 'archive', int8range(%s, %s, '[]'), %s, NULL, %s, %s, %s, %s, %s,"
                " %s, %s, %s, %s, %s, %s, %s, %s, %s, %s" + (", %s, %s" if custody else "") + ")",
                (s["backup_id"], txn.tenant_id, txn.position, txn.committed_at, s["cut"], s["cut"],
                 s["target_id"], s["archive_id"], s["target_id"], s["name"], s["state"], Jsonb(s["closure"]),
                 s.get("exit_basis"), at, current_at, s["cut_at"], s["may_exist"], Jsonb(s["claimed"]),
                 s.get("attempt"), at if s.get("attempt") else None, s.get("failure"), s["off_machine"])
                + ((s.get("cut_history"), not s.get("never_sent") and (s["may_exist"] or s["state"] != "staged"))
                   if custody else ()))
        else:
            # An attempt's outcome, once set, is kept through the copy's later lifecycle (F-I5R-04).
            txn.conn.execute(
                "UPDATE canonical.backup_inventory SET state = %s, state_at = %s, commit_position = %s,"
                " committed_at = %s, exit_basis = coalesce(%s, exit_basis), failure = coalesce(%s, failure),"
                " rotation_due = coalesce(%s, rotation_due),"
                " current_at = coalesce(current_at, %s), may_exist = %s, claimed_names = %s,"
                " attempt = coalesce(attempt, %s), attempt_at = coalesce(attempt_at, %s)"
                + (", may_have_written = (may_have_written OR %s) AND NOT %s" if custody else "")
                + " WHERE backup_id = %s AND tenant_id = %s",
                (s["state"], at, txn.position, txn.committed_at, s.get("exit_basis"), s.get("failure"), s.get("rotation_due"),
                 current_at, s["may_exist"], Jsonb(s["claimed"]), s.get("attempt"),
                 at if s.get("attempt") else None) + ((s["may_exist"], bool(s.get("never_sent"))) if custody else ())
                + (s["backup_id"], txn.tenant_id))

    def apply_live(self, txn: Txn, entry: dict) -> dict:
        s, prior = entry["replayable_state"], entry["preconditions"]["prior_state"]
        self._check(txn.conn, s, prior)
        self._check_publication(txn.conn, entry)
        self._write(txn, s, new=prior is None)
        txn.check_archive_result_key = self._checks_result_key(s)
        return {"backup_id": s["backup_id"], "state": s["state"]}

    def apply_decided(self, txn: Txn, entry: dict) -> None:
        s = entry["replayable_state"]
        if "closure" not in s:
            previous = self._row(txn.conn, s["backup_id"])
            s = {**s, "closure": previous.get("closure") or {"closure": "unknown"}}
        exists = self._row(txn.conn, s["backup_id"])["state"] != "absent"
        self._write(txn, s, new=not exists)


def handlers(tenant_id: str) -> dict:
    return {"backup_config": BackupConfig(tenant_id), "archive_copy": ArchiveCopy(tenant_id)}


# ==================================================================== the kit (§15), two-phase

def set_config(ops: LoggedOperations, *, owner: str, replica_enabled: bool, targets: list[dict],
               recovery_public_key: str | None, signing_public_key: str | None,
               request_id: str | None = None):
    conn = ops.committer._connection()
    cur = current_config(conn, ops.committer.tenant_id)
    return ops.run(principal=owner, request_id=request_id or new_id(), operation="backup_config",
                   args={"expected_revision": cur["revision_no"] if cur else 0,
                         "replica_enabled": replica_enabled, "targets": targets,
                         "recovery_public_key": recovery_public_key,
                         "signing_public_key": signing_public_key})


def confirmation_code(kit: archive.Kit) -> str:
    """The code printed on the kit that the owner types back: it is derived from the recovery
    private key, so it can be read only from the kit itself."""
    h = hashlib.sha256(b"upms/kit-confirmation/v1|" + kit.recovery_identity.encode()).hexdigest()
    return "-".join(h[i:i + 4] for i in range(0, 12, 4))


@dataclass
class KitOffer:
    """A generated kit not yet in force. It lives only in this process's memory."""

    kit: archive.Kit
    code: str

    def text(self) -> str:
        """What is shown to the owner once: the kit and its confirmation code."""
        return self.kit.dumps() + f"confirmation: {self.code}\n"

    def activate(self, ops: LoggedOperations, *, owner: str, typed_code: str, targets: list[dict],
                 replica_enabled: bool = False):
        """Commit the kit's public halves once the owner has typed the code from the kit."""
        if typed_code.strip().lower() != self.code:
            raise UpmsError("plan_invalid", reason="kit_not_confirmed")
        cur = current_config(ops.committer._connection(), ops.committer.tenant_id)
        if cur is not None and cur["recovery_public_key"] == self.kit.recovery_recipient \
                and cur["targets"] == [_check_target(x) for x in targets]:
            return None                     # already in force: a retry after a crash changes nothing
        rid = "kit-activate-" + hashlib.sha256(self.kit.recovery_recipient.encode()).hexdigest()[:24]
        r = set_config(ops, owner=owner, replica_enabled=replica_enabled, targets=targets,
                       recovery_public_key=self.kit.recovery_recipient,
                       signing_public_key=self.kit.signing_public_key, request_id=rid)
        if r.outcome != "committed":
            raise UpmsError(r.result["error"], **{k: v for k, v in r.result.items() if k != "error"})
        return r


def offer_kit(kms, instance: str) -> KitOffer:
    """A new recovery key pair, offered for activation. The archive signing key is created
    once, kept in the key store and reused, so every earlier kit keeps verifying (§15)."""
    kit, signing_private = archive.generate_kit(instance)
    existing = kms.get_secret(archive.SIGNING_SECRET)
    if existing is None:
        kms.put_secret(archive.SIGNING_SECRET, signing_private)
    else:
        kit = archive.Kit(instance, kit.recovery_identity, archive.signing_public_hex(existing))
    return KitOffer(kit, confirmation_code(kit))


# ==================================================================== targets

class Target(Protocol):
    target_id: str
    remote: bool
    can_move: bool

    def names(self) -> list[str]: ...
    def stamps(self, names: list[str]) -> dict: ...
    def put(self, src: str, name: str) -> None: ...
    def verify(self, name: str, size: int, sha256: str) -> bool: ...
    def move(self, src_name: str, dst_name: str) -> None: ...
    def delete(self, name: str) -> None: ...
    def fetch(self, name: str, dest: str) -> None: ...
    def head(self, name: str, n: int) -> bytes: ...
    def signed_identity(self, name: str, signing_public: str) -> str | None: ...


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _fsync_dir(path: str) -> None:
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def scratch_refusal(t: dict, rclone_dump: dict | None, *, read: bool = False) -> str | None:
    """Why a target's local place is refused as scratch, or ``None``. The name of an unresolved
    remote is a relative path, so it is unproved where a scratch allocation is mounted. A remote
    that is only ``read`` is refused only where it resolves to scratch."""
    path, place = _local_path(t, rclone_dump), physical_place(t, rclone_dump)
    if path is None and (read or place[0] == "remote"):
        return None
    reason = gateb_entry.scratch_refusal(path or place[1])
    return None if read and t["class"] == "remote" and reason == "target_allocation_unproved" else reason


def require_off_scratch(reason: str | None) -> None:
    """A target refused as scratch is unavailable, so it fails alone in every loop over targets."""
    if reason is not None:
        raise UpmsError("archive_failed", reason="target_unavailable", detail=reason)


def _unavailable(e: BaseException) -> UpmsError:
    return UpmsError("archive_failed", reason="target_unavailable", detail=type(e).__name__)


def _file_stamp(info):
    return [info.st_size, info.st_dev, info.st_ino, info.st_mtime_ns, info.st_ctime_ns]


class LocalTarget:
    """A directory (classes ``local`` and ``declared_off_machine``). Every OS error is
    ``archive_failed{target_unavailable}``, except a name that already exists, which is
    ``FileExistsError`` and never deletes anything."""

    remote = False
    can_move = True

    def __init__(self, target_id: str, path: str, *, observe=False) -> None:
        try:
            self.target_id, self.path = target_id, path if observe else os.path.realpath(path, strict=True)
        except OSError:
            raise UpmsError("archive_failed", reason="target_unavailable") from None
        self.upload_hook = None
        self.storage_dir = self.path       # where publication consumes local space
        if not observe and not os.path.isdir(self.path):
            raise UpmsError("archive_failed", reason="target_unavailable")

    @contextmanager
    def _open_file(self, name):
        with backup_work.directory(self.path) as parent:
            fd = os.open(name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=parent)
            with os.fdopen(fd, "rb") as file:
                info = os.fstat(file.fileno())
                if not stat.S_ISREG(info.st_mode):
                    raise _unavailable(OSError())
                yield file, info
                present = os.stat(name, dir_fd=parent, follow_symlinks=False)
                if _file_stamp(info) != _file_stamp(present):
                    raise _unavailable(OSError())

    def head(self, name: str, n: int) -> bytes:
        try:
            with backup_work.directory(self.path) as parent:
                fd = os.open(name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=parent)
                with os.fdopen(fd, "rb") as f:
                    return f.read(n) if stat.S_ISREG(os.fstat(fd).st_mode) else b""
        except OSError as e:
            raise _unavailable(e) from None

    def signed_fields(self, name):
        with self._open_file(name) as (file, info):
            return archive.signed_stream_fields(file, info.st_size)

    def signed_identity(self, name, signing_public):
        fields = self.signed_fields(name)
        archive._verify_signature(*fields, signing_public)
        return fields[0]

    def _look_listing(self):
        result = {}
        with os.scandir(self.path) as entries:
            for entry in entries:
                try:
                    info = entry.stat(follow_symlinks=False)
                    result[entry.name] = [info.st_size, None] if stat.S_ISREG(info.st_mode) else None
                except OSError:
                    result[entry.name] = None
        return result

    def look(self, name, witness, expected=None):
        def place():
            info = os.stat(self.path)
            return "inode", info.st_dev, info.st_ino

        try:
            before = place()
        except FileNotFoundError:
            return {"folder_missing": True, "place": None, "status": "missing", "listing": {}}
        if name is not None and before != tuple(expected or ()):
            return {"error": "publication_place_unproved"}
        if name is None:
            result = {"listing": self._look_listing()}
        else:
            try:
                with self._open_file(name) as (file, entry):
                    good = entry.st_size == witness["size"] and hashlib.file_digest(file, "sha256").hexdigest() == witness["sha256"]
                result = {"status": "stream" if good else "mismatch"}
            except FileNotFoundError:
                result = {"status": "missing"}
        return {**result, "place": before} if place() == before else {"error": "publication_place_unproved"}

    def names(self) -> list[str]:
        try:
            return sorted(os.listdir(self.path))
        except OSError as e:
            raise _unavailable(e) from None

    def stamps(self, names):
        with backup_work.directory(self.path) as parent:
            folder = os.fstat(parent)
            result = {}
            for name in names:
                try:
                    info = os.stat(name, dir_fd=parent, follow_symlinks=False)
                except FileNotFoundError:
                    continue
                if not stat.S_ISREG(info.st_mode):
                    raise _unavailable(OSError())
                result[name] = [folder.st_dev, folder.st_ino, *_file_stamp(info)]
            return result

    def put(self, src: str, name: str) -> None:
        dst = os.path.join(self.path, name)
        require_off_scratch(gateb_entry.scratch_refusal(dst))
        fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)  # never over a name
        try:
            with os.fdopen(fd, "wb") as out, open(src, "rb") as inp:
                if name.endswith(".upmsarc.partial"):
                    with suppress(OSError):
                        backup_work.mark(fd, "local_target")
                if self.upload_hook is not None:
                    first = min(1 << 16, os.fstat(inp.fileno()).st_size // 2)
                    if first:
                        out.write(inp.read(first))
                        out.flush()
                        self.upload_hook("archive.mid_upload")
                shutil.copyfileobj(inp, out, 1 << 20)
                out.flush()
                os.fsync(out.fileno())
            _fsync_dir(self.path)
        except OSError as e:
            raise _unavailable(e) from None

    def verify(self, name: str, size: int, sha256: str) -> bool:
        try:
            with self._open_file(name) as (file, info):
                return info.st_size == size \
                    and hashlib.file_digest(file, "sha256").hexdigest() == sha256
        except (OSError, UpmsError):
            return False

    def sync_file(self, name: str) -> None:
        fd = os.open(os.path.join(self.path, name), os.O_RDONLY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
        _fsync_dir(self.path)

    def move(self, src_name: str, dst_name: str) -> None:
        # A hard link fails if the new name exists, so nothing is renamed onto a name (F-D442-04).
        require_off_scratch(gateb_entry.scratch_refusal(os.path.join(self.path, dst_name)))
        os.link(os.path.join(self.path, src_name), os.path.join(self.path, dst_name))
        try:
            os.unlink(os.path.join(self.path, src_name))
            _fsync_dir(self.path)
        except OSError as e:
            raise _unavailable(e) from None

    def delete(self, name: str) -> None:
        require_off_scratch(gateb_entry.scratch_refusal(os.path.join(self.path, name)))
        try:
            os.unlink(os.path.join(self.path, name))
        except FileNotFoundError:
            pass
        except OSError as e:
            raise _unavailable(e) from None
        try:
            _fsync_dir(self.path)
        except OSError as e:
            raise _unavailable(e) from None

    def fetch(self, name: str, dest: str) -> None:
        try:
            shutil.copyfile(os.path.join(self.path, name), dest)
        except OSError as e:
            raise _unavailable(e) from None


class RcloneTarget:
    """A storage remote reached through rclone (class ``remote``).

    ``config`` is the rclone configuration file in ``upms-backup``'s private
    directory: it must be a regular file of this user with no group or other
    permission (mode 0600). A run passes it the run's own copy of that file
    (``_snapshot_config``, reading I-38) with ``--config``.
    """

    remote = True

    def __init__(self, target_id: str, locator: dict, config: str, rclone: str = "rclone",
                 timeout: float = 3600) -> None:
        self.target_id = target_id
        self.base = f"{locator['remote']}:{locator['path'].rstrip('/')}"
        self.backend = locator["backend"]
        self.can_move = locator.get("can_move", True)
        self.config, self.rclone, self.timeout = config, rclone, timeout
        self.storage_dir: str | None = None              # the preflight sets it for a local backend
        try:
            st = os.lstat(config)
        except OSError:
            raise UpmsError("archive_failed", reason="target_unavailable", detail="rclone_config") from None
        if not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077:
            raise UpmsError("archive_failed", reason="target_unavailable", detail="rclone_config_mode")

    def head(self, name: str, n: int) -> bytes:
        try:
            p = subprocess.run([self.rclone, "--config", self.config, "cat", "--count", str(n),
                                f"{self.base}/{name}"], capture_output=True, timeout=self.timeout,
                               env={"PATH": os.environ.get("PATH", ""), "ORT_DISABLE_TELEMETRY": "1"})
        except (subprocess.TimeoutExpired, OSError) as e:
            raise _unavailable(e) from None
        if p.returncode != 0:
            raise UpmsError("archive_failed", reason="target_unavailable")
        return p.stdout

    def _rc(self, *args: str, check: bool = True, pass_fds=()) -> subprocess.CompletedProcess:
        try:
            p = subprocess.run([self.rclone, "--config", self.config, *args], capture_output=True,
                               text=True, timeout=self.timeout, env={"PATH": os.environ.get("PATH", ""), "ORT_DISABLE_TELEMETRY": "1"},
                               pass_fds=(*pass_fds, *backup_work.child_fds()))
        except (subprocess.TimeoutExpired, OSError) as e:
            raise _unavailable(e) from None
        if check and p.returncode != 0:
            raise UpmsError("archive_failed", reason="target_unavailable")
        return p

    def _listing(self) -> list[dict]:
        p = self._rc("lsjson", "--files-only", "--hash", "--hash-type", "sha256", self.base, check=False)
        if p.returncode:
            if p.returncode == 3:
                return []
            raise UpmsError("archive_failed", reason="target_unavailable")
        try:
            entries = json.loads(p.stdout)
        except ValueError:
            raise UpmsError("archive_failed", reason="target_unavailable") from None
        if not isinstance(entries, list) or any(not isinstance(e, dict) or not isinstance(e.get("Name"), str)
                                                for e in entries):
            raise _unavailable(OSError())
        return entries

    def look_listing(self):
        result = {}
        for entry in self._listing():
            name = entry["Name"]
            result[name] = None if name in result else self._listed_bytes(entry)
        return result

    @staticmethod
    def _listed_bytes(entry):
        size, hashes = entry.get("Size"), entry.get("Hashes")
        if hashes is not None and not isinstance(hashes, dict):
            return None
        digest = (hashes or {}).get("sha256")
        if (type(size) is int and size >= 0 and not entry.get("IsDir")
                and (digest in (None, "") or isinstance(digest, str) and re.fullmatch(r"[0-9a-fA-F]{64}", digest))):
            return [size, digest.lower() if digest else None]

    def stamps(self, names):
        wanted, result = set(names), {}
        for entry in self._listing():
            name = entry["Name"]
            if name in wanted:
                facts = self._listed_bytes(entry)
                if name in result or facts is None:
                    raise _unavailable(OSError())
                result[name] = [*facts, *(entry.get(k) for k in ("ID", "VersionID", "ModTime"))]
        return result

    def look_read(self, name, size, sha256):
        status, actual = self._read_digest(name, size)
        return status if status != "stream" or actual == sha256 else "mismatch"

    def names(self) -> list[str]:
        return sorted(e["Name"] for e in self._listing())

    def put(self, src: str, name: str) -> None:
        if name in self.names():                    # never over a name (F-D442-04)
            raise FileExistsError(name)
        self._rc("copyto", "--ignore-existing", src, f"{self.base}/{name}")

    def _entry(self, name):
        entries = [entry for entry in self._listing() if entry["Name"] == name]
        return entries[0] if len(entries) == 1 else {} if entries else None

    def verify(self, name: str, size: int, sha256: str) -> bool:
        return self.verification(name, size, sha256) in ("digest", "stream")

    def verification(self, name, size, sha256, *, allow_stream=True):
        try:
            entry = self._entry(name)
            if entry is None:
                return "missing"
            facts = self._listed_bytes(entry)
            if facts is None:
                return "target_unavailable"
            actual_size, offered = facts
            if actual_size != size:
                return "mismatch"
            if offered:
                return "digest" if offered == sha256 else "mismatch"
            if not allow_stream:
                return "no_digest"
            status = self.look_read(name, size, sha256)
            return status if status not in ("stream", "mismatch") or self._entry(name) == entry else "target_unavailable"
        except (TypeError, KeyError):
            return "target_unavailable"

    @contextmanager
    def _cat(self, name):
        try:
            p = subprocess.Popen([self.rclone, "--config", self.config, "cat", f"{self.base}/{name}"],
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 env={"PATH": os.environ.get("PATH", ""), "ORT_DISABLE_TELEMETRY": "1"},
                                 pass_fds=backup_work.child_fds())
        except OSError as e:
            raise _unavailable(e) from None
        # A stalled stream is killed at the transfer timeout and leaves the copy unverified.
        timer = threading.Timer(self.timeout, p.kill)
        timer.start()
        try:
            yield p
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
            timer.cancel()
            p.stdout.close()

    def _read_digest(self, name, size):
        digest, count = hashlib.sha256(), 0
        with self._cat(name) as p:
            for chunk in iter(lambda: p.stdout.read(1 << 20), b""):
                count += len(chunk)
                if count > size:
                    return "mismatch", None
                digest.update(chunk)
            code = p.wait()
        if code:
            return {4: "missing" if not count else "target_unavailable", -9: "read_time_limit"}.get(
                code, "target_unavailable"), None
        return ("stream", digest.hexdigest()) if count == size else ("mismatch", None)

    def signed_identity(self, name, signing_public):
        fields = self.signed_fields(name)
        if fields is None:
            return None
        archive._verify_signature(*fields, signing_public)
        return fields[0]

    def signed_fields(self, name):
        entry = self._entry(name)
        if entry is None or not isinstance(entry.get("Size"), int):
            return None
        with self._cat(name) as p:
            fields = archive.signed_stream_fields(p.stdout, entry["Size"])
            return fields if p.wait() == 0 and self._entry(name) == entry else None

    def move(self, src_name: str, dst_name: str) -> None:
        if dst_name in self.names():
            raise FileExistsError(dst_name)
        self._rc("moveto", "--ignore-existing", f"{self.base}/{src_name}", f"{self.base}/{dst_name}")

    def delete(self, name: str) -> None:
        p = self._rc("deletefile", *HARD_DELETE[self.backend], f"{self.base}/{name}", check=False)
        if p.returncode != 0 and name in self.names():
            raise UpmsError("archive_failed", reason="target_unavailable")

    def fetch(self, name: str, dest: str) -> None:
        self._rc("copyto", f"{self.base}/{name}", dest)


def open_target(t: dict, *, rclone_config: str | None = None, rclone: str = "rclone") -> Target:
    if t["class"] == "remote":
        if rclone_config is None:
            raise UpmsError("archive_failed", reason="target_unavailable")
        return RcloneTarget(t["target_id"], t["locator"], rclone_config, rclone)
    return LocalTarget(t["target_id"], t["locator"]["path"])


def archive_copies(conn, tenant_id, target_id=None, *, attempts=False, brief=False):
    columns = ("backup_id", "archive_id", "target", "name", "lower(covered_positions)", "cut_at", "closure",
               "state", "current_at", "state_at", "may_exist", "claimed_names", "failure", "attempt",
               "off_machine", "rotation_due", "exit_basis") + (("attempt_at",) if attempts else ())
    q = ("SELECT " + ", ".join(columns) + " FROM canonical.backup_inventory"
         " WHERE tenant_id = %(tenant)s AND kind = 'archive' AND (%(target)s::text IS NULL OR target = %(target)s)")
    if brief:
        q += (" AND ((current_at IS NOT NULL AND exit_basis IS NULL) OR backup_id IN"
              " (SELECT DISTINCT ON (target) backup_id"
              " FROM canonical.backup_inventory WHERE tenant_id = %(tenant)s AND kind = 'archive'"
              " AND attempt_at IS NOT NULL ORDER BY target, attempt_at DESC))")
    rows = conn.execute(q + " ORDER BY name", {"tenant": tenant_id, "target": target_id}).fetchall()
    keys = tuple({"target": "target_id", "lower(covered_positions)": "cut", "claimed_names": "claimed"}.get(c, c)
                 for c in columns)
    copies = [dict(zip(keys, row)) for row in rows]
    for c in copies:
        c["cut_at"] = c["cut_at"].astimezone(_dt.timezone.utc).isoformat()
        c["closure"] = c["closure"] or {"closure": "unknown"}
    return copies


@dataclass(frozen=True)
class Publication:
    copy: dict
    time: _dt.datetime
    witness: dict | None
    receipt: tuple | None = None

    @property
    def eligible(self):
        return self.copy["exit_basis"] is None and self.copy["state"] in ("current", "unreachable")


def _same_archive_cut(state, copy):
    return (all(state.get(k) == copy[k] for k in IMMUTABLE if k != "cut_at")
            and _dt.datetime.fromisoformat(state["cut_at"]) == _dt.datetime.fromisoformat(copy["cut_at"]))


def publications(conn, tenant, copies, entries, reader, *, local_head, replica_head=0):
    """Find proved publications, including past successes with recorded exits (D-230)."""
    copies = {c["backup_id"]: c for c in copies if c["current_at"] is not None}
    if not copies:
        return {}
    from . import recovery_log as rl

    decisions = {}
    for entry in entries[:local_head]:
        if entry.body["kind"] in rl.DECISION_KINDS:
            decided = entry.body["decides"]
            if decided in decisions:
                raise rl.LogError("entry decided twice")
            decisions[decided] = entry
    configs = conn.execute(
        "SELECT commit_position, replica_enabled FROM canonical.backup_config WHERE tenant_id = %s"
        " ORDER BY commit_position DESC", (tenant,)).fetchall()
    # Only an authenticated, committed switch can retire the second log.
    changes = {p: enabled for (p, enabled), (_, prior) in zip(configs, configs[1:] + [(0, False)])
               if enabled != prior}
    switches = {decision.position: changes[decision.body["canonical_position"]]
                for op, decision in decisions.items()
                if 0 < op < decision.position and decision.body["kind"] == "commit"
                and decision.body["canonical_position"] in changes and entries[op - 1].body["kind"] == "backup_config"
                and entries[op - 1].body["replayable_state"]["replica_enabled"] is changes[decision.body["canonical_position"]]}
    disabled_at = max((position for position, enabled in switches.items() if not enabled), default=0)
    bound = {r[0]: r[1:] for r in conn.execute(
        "SELECT i.log_position, i.commit_position, i.result_ref, i.principal, encode(i.request_ref, 'hex'),"
        " encode(i.request_digest, 'hex'), encode(sha256(r.sealed), 'hex') FROM canonical.idempotency i JOIN canonical.result_record r"
        " ON r.tenant_id = i.tenant_id AND r.result_id = i.result_ref AND r.commit_position = i.commit_position"
        " WHERE i.tenant_id = %s AND i.operation = 'archive_copy' AND i.outcome = 'committed'"
        " AND r.operation = i.operation AND r.outcome = i.outcome AND r.sealed IS NOT NULL"
        " AND r.missing_since_restore IS NULL", (tenant,))}
    proved = {}
    for entry in entries[:local_head]:
        body, decision = entry.body, decisions.get(entry.position)
        if (body["kind"] != "archive_copy" or decision is None or decision.body["kind"] != "commit"
                or decision.position <= entry.position):
            continue
        state = body["replayable_state"]
        bid = state["backup_id"]
        copy = copies.get(bid)
        if (copy is None or state["state"] != "current" or state.get("attempt") != "succeeded"
                or body["preconditions"].get("prior_state") != "verified"
                or not _same_archive_cut(state, copy)):
            continue
        canon, result = decision.body["canonical_position"], decision.body.get("result_ref")
        binding = body["request_binding"]
        receipt = bound.get(entry.position)
        if not receipt or (canon, result, binding["principal"], binding["request_ref"], binding["request_digest"]) != receipt[:-1]:
            continue
        replica = next((enabled for position, enabled in configs if position < canon), False)
        if replica and decision.position > max(replica_head, disabled_at):
            latest = max((p for p in switches if p < decision.position), default=0)
            if not latest or switches[latest]:
                continue
        try:
            opened = reader.open_result(conn, result, cache_keys=False)
        except (crypto.KmsUnavailable, crypto.LeaseEnded):      # no answer is no lack of a publication (F-B62-03)
            raise
        except (UpmsError, InvalidTag, ValueError):
            continue
        if opened == {"backup_id": bid, "state": "current"}:
            proved[bid] = Publication(copy, _dt.datetime.fromisoformat(state["time"]), state.get("publication"),
                                      (entry.position, entry.digest, decision.position, decision.digest, result, receipt[-1]))
    return proved


def _kept_publications(cfg_target, proved):
    keep = 1 if cfg_target["policy"] == "single" else cfg_target["keep_latest"]
    distinct = {}
    for pub in sorted(proved.values(), key=lambda p: _rotation_order(p.copy), reverse=True):
        if pub.eligible and pub.copy["target_id"] == cfg_target["target_id"]:
            distinct.setdefault(pub.copy["name"], pub)
    return keep, list(distinct.values())[:keep]


# A removal is withheld for these reasons, which say nothing of the older copy itself.
_WITHHELD = "configuration_changed", "insufficient_newer_publications", "retention_verification_failed"


def _rotation_order(copy):
    return copy["cut"], copy["archive_id"], copy["name"]


def _rotation_candidates(copies, keepers):
    names = {pub.copy["name"] for pub in keepers}
    return sorted((c for c in copies if c["current_at"] is not None and c["exit_basis"] is None
                   and c["state"] in ("current", "unreachable") and c["name"] not in names),
                  key=_rotation_order)


# ==================================================================== the writer

@dataclass
class Outcome:
    target_id: str
    state: str                       # "current" or "failed"
    name: str
    backup_id: str | None = None
    failure: str | None = None
    removed: list[str] = field(default_factory=list)
    retention_failure: str | dict | None = None      # ``dict``: a refusal of its own, with its code
    retention_blocked: list[str] = field(default_factory=list)


def _lock_key(tenant_id: str) -> int:
    return (0x5542 << 32) | zlib.crc32(tenant_id.encode("utf-8"))    # "UB": the archive writer


class InventoryFault(Exception):
    """An inventory write met a fault that is neither its log's nor a target's. It may already be committed, so no
    caller takes it for a target's failure and removes files (F-B48-06)."""


_FAULTS = OSError, psycopg.Error, InventoryFault, UpmsError


class Cancelled(Exception):
    def __init__(self):
        self.fields = {}


class AttemptRefusal(UpmsError):
    """Attempt bookkeeping could not finish after the target's reason was known."""


class Writer:
    """The archive writer of ``upmsd`` (§14.5), for one tenant."""

    def __init__(self, *, ops: LoggedOperations, store, kms, log_key: bytes, instance: str,
                 data_dir: str, staging_root: str, pg_bin: str, recovery_principal: str,
                 allocation_bytes: int | None = None,
                 rclone_config: str | None = None, rclone: str = "rclone",
                 prefix_deadline_s: float = archive.PREFIX_DEADLINE_SECONDS, poll_s: float = 0.2,
                 pin_seconds: float = archive.PIN_SECONDS, build_seconds=None, transfer=None, check=None, kept_results=None,
                 hook: Callable[[str], None] = lambda point: None) -> None:
        self.ops, self.store, self.kms, self.log_key = ops, store, kms, log_key
        self.instance, self.staging_root, self.pg_bin = instance, staging_root, pg_bin
        if os.path.commonpath([os.path.realpath(staging_root), os.path.realpath(data_dir)]) \
                != os.path.realpath(data_dir):
            raise ValueError("archives are staged inside the instance's data directory (§14.5)")
        self.admission = archive.Admission(data_dir, allocation_bytes)
        self.principal = recovery_principal
        self.rclone_config, self.rclone = rclone_config, rclone
        self.prefix_deadline_s, self.poll_s, self.pin_seconds = prefix_deadline_s, poll_s, pin_seconds
        self.hook = hook
        self.build_seconds = build_seconds
        self.transfer = transfer
        self.check = check
        self.tenant_id = ops.committer.tenant_id
        self.record_lock = threading.Lock()
        self.active_run = None
        self.active_cut = None
        self.outcomes, self.first_failure = {}, {}
        self.kept_results = {} if kept_results is None else kept_results

    # ------------------------------------------------------------ inventory transitions

    def _conn(self) -> psycopg.Connection:
        """A caller-owned committed snapshot for archive reads."""
        from .reads import read_snapshot

        return read_snapshot(self.ops.committer.conninfo)

    def record(self, *, archive_id: str, target_id: str, name: str, cut: int, cut_at: str, closure: dict,
               state: str, prior_state: str | None, may_exist: bool, claimed: list[str], off_machine: bool,
               backup_id: str | None = None, failure: str | None = None, exit_basis: str | None = None,
               attempt: str | None = None, rotation_due: str | None = None, publication: dict | None = None,
               cut_history: str | None = None, never_sent: bool | None = None) -> str:
        args = {"archive_id": archive_id, "target_id": target_id, "name": name, "cut": cut,
                "cut_at": cut_at, "closure": closure, "state": state, "prior_state": prior_state,
                "may_exist": may_exist, "claimed": claimed, "off_machine": off_machine}
        for k, v in (("backup_id", backup_id), ("failure", failure), ("exit_basis", exit_basis),
                     ("attempt", attempt), ("rotation_due", rotation_due), ("publication", publication),
                     ("cut_history", cut_history), ("never_sent", never_sent)):
            if v is not None:
                args[k] = v
        with self.record_lock:
            if self.check is not None:
                self.check()
            try:
                r = self.ops.run(principal=self.principal, request_id=new_id(), operation="archive_copy", args=args)
            except OSError as e:
                raise InventoryFault(type(e).__name__) from e
        if r.outcome != "committed":
            raise UpmsError("revision_conflict")
        return r.result["backup_id"]

    def copies(self, target_id: str | None = None) -> list[dict]:
        with self._conn() as conn:
            return archive_copies(conn, self.tenant_id, target_id)

    def _transition(self, c: dict, state: str, *, may_exist: bool, claimed: list[str] | None = None,
                    **kw) -> Outcome | None:
        self.record(archive_id=c["archive_id"], target_id=c["target_id"], name=c["name"], cut=c["cut"],
                    cut_at=c["cut_at"], closure=c["closure"], state=state, prior_state=c["state"],
                    may_exist=may_exist, claimed=c["claimed"] if claimed is None else claimed,
                    off_machine=c["off_machine"], backup_id=c["backup_id"], **kw)
        c["state"] = state
        if claimed is not None:
            c["claimed"] = claimed
        if kw.get("attempt"):
            return self._outcome(c, kw["attempt"], kw.get("failure"))

    def _outcome(self, copy, attempt, failure):
        target = copy["target_id"]
        out = Outcome(target, "current" if attempt == "succeeded" else "failed",
                      copy["name"], copy["backup_id"], failure)
        if self.active_run and copy["archive_id"] == self.active_run[0]:
            if attempt == "failed":
                out.failure = self.first_failure.get(target, failure)
            return self.outcomes.setdefault(target, out)
        return out

    def _fail(self, copy, reason, *, target=None, retention="unknown", never_sent=None, lookup=False, settle=False):
        """Record one failed attempt. A blocked record preserves its first reason."""
        if self.active_run and copy["archive_id"] == self.active_run[0]:
            reason = self.first_failure.setdefault(copy["target_id"], reason)
        try:
            if settle:
                self._settle_attempts(copy["archive_id"])
            if lookup:
                previous = next((c for c in self.copies(copy["target_id"]) if c["archive_id"] == copy["archive_id"]), None)
                if previous is not None:
                    if previous["attempt"]:
                        return self._outcome(previous, previous["attempt"], previous["failure"])
                    if previous["state"] not in STAGING_STATES:
                        return None
                    copy = previous
            attempt = "failed" if copy.get("attempt") is None else None
            if target is not None:
                try:
                    return self._remove_claimed(copy, target, reason=reason, attempt=attempt, retention=retention)
                except (OSError, UpmsError) as error:
                    if isinstance(error, UpmsError) and error.code != "archive_failed":
                        raise
            if "backup_id" not in copy:
                copy = {**copy, "backup_id": self.record(**copy, state="staged", prior_state=None,
                                                        may_exist=False, claimed=[]),
                        "state": "staged", "claimed": [], "may_exist": False}
            return self._transition(copy, "failed", failure=reason, attempt=attempt,
                                    may_exist=copy["may_exist"] if not never_sent else False,
                                    claimed=[] if never_sent else None, never_sent=never_sent)
        except Cancelled as error:
            error.fields.setdefault("reason", reason)
            raise
        except _FAULTS as error:
            if isinstance(error, UpmsError) and error.code == "fenced":
                raise
            raise AttemptRefusal("archive_failed", reason=reason) from None

    # ------------------------------------------------------------ cleanup of abandoned copies

    @gateb_entry.guarded(data_dir=lambda self, *args, **kwargs: self.admission.data_dir,
                         paths=lambda self, c, target, **kwargs: (
                             self.staging_root, getattr(target, "storage_dir", None)))
    def _remove_claimed(self, c: dict, target: Target, *, reason: str, attempt: str | None,
                        retention="unknown") -> Outcome | None:
        """Delete the names this copy has claimed **and owns**, verify the deletion by listing, and
        record what may remain (F-I5R-01, F-I5S-01).

        A claim records an intention: the name was seen absent, but another writer may have
        created it before this copy's bytes reached it, and a crash can leave the claim behind.
        So a claimed name is deleted only if its first bytes are this archive's header, which
        names its random identity (``archive.ownership``). A claimed name that still exists and
        holds anything else is kept: it may be another writer's file, or this copy with a damaged
        header, so failing to recognize it is no evidence that this copy is gone (F-I5T-02). The
        copy is then recorded ``failed`` with *may exist*, failure ``ownership_unproven`` and the
        kept names claimed; it is listed by the protection statement and never deleted
        automatically. Between reading a header and deleting the name, another writer could
        replace it; the exclusive target folder (reading I-21) excludes that writer, and its
        check detects only a visible violation (F-I5T-01). On a remote target, a copy that
        claimed a name may have left bytes with the provider whatever a listing shows now, so it
        becomes ``provider_held`` (F-I5R-03)."""
        claimed = list(c["claimed"])
        listed = set(target.names())
        deleted, unproven = [], []
        for n in claimed:
            if n not in listed:
                continue
            who = archive.ownership(target.head(n, len(archive.MAGIC) + archive.MAX_HEADER), c["archive_id"])
            if who == "ours":
                target.delete(n)
                deleted.append(n)
            else:
                unproven.append(n)
        if set(deleted) & set(target.names()):
            raise UpmsError("archive_failed", reason="target_unavailable", detail="deletion_unverified")
        if unproven:
            return self._transition(c, "failed", may_exist=True, claimed=unproven, failure="ownership_unproven",
                                    attempt=attempt)
        if target.remote and claimed:
            return self._transition(c, "provider_held", may_exist=True, claimed=[], failure=reason,
                                    exit_basis="verified_removal", attempt=attempt, rotation_due=_expiry(retention))
        return self._transition(c, "failed", may_exist=False, claimed=[], failure=reason, attempt=attempt)

    @gateb_entry.guarded(data_dir=lambda self, *args, **kwargs: self.admission.data_dir,
                         paths=lambda self, cfg_target, target, **kwargs: (
                             self.staging_root, getattr(target, "storage_dir", None)))
    def recover(self, cfg_target: dict, target: Target, *, retain=True) -> list[str]:
        """Clean up after interrupted or failed publications, then apply the copy policy.

        Runs under the tenant's archive lock, after every target of the run has passed the
        preflight and ``_settle_attempts`` has closed what was left ``staged`` or ``verified``.
        A copy that is ``failed`` with *may exist* has its claimed names deleted and the deletion
        verified (``_remove_claimed``). A deletion that cannot be verified leaves the copy *may
        exist*, to be retried at the next run."""
        tid = cfg_target["target_id"]
        for c in self.copies(tid):
            if c["failure"] == "ownership_unproven":
                continue                    # never deleted automatically; the status lists it
            if c["state"] == "failed" and c["may_exist"]:
                self._fail(c, c["failure"] or "interrupted", target=target, retention=cfg_target["retention"])
        return self._apply_policy(cfg_target, target) if retain else []

    def mark_unreachable(self, target_id, listed):
        """An unavailable listing or a missing current name cannot prove removal."""
        for c in self.copies(target_id):
            if c["state"] == "current" and c["name"] not in listed:
                self._transition(c, "unreachable", may_exist=True, failure="target_unavailable")

    def proved(self, conn, copies, *, required=False, nonblocking=False):
        """A required proof failure keeps the copy and names the fault of the log or the key service."""
        from . import recovery_log as rl

        if not any(c["current_at"] is not None for c in copies):
            return {}
        log = self.ops.log
        try:
            if nonblocking:
                frontier = log.frontier
                if frontier is None:
                    return {}
                local, _, replica = frontier
            else:
                local, replica = log.durable_heads()
            return publications(conn, self.tenant_id, copies, log.entries(), self.ops.committer,
                                local_head=local, replica_head=replica)
        except (rl.CopyUnavailable, rl.LogError, crypto.KmsUnavailable, crypto.LeaseEnded):
            if required:
                raise
            return {}

    @staticmethod
    def _verify_present(target, copy, proof, signing_public=None):
        try:
            if proof:
                return target.verify(copy["name"], proof["size"], proof["sha256"])
            return bool(signing_public and target.signed_identity(copy["name"], signing_public) == copy["archive_id"])
        except (OSError, UpmsError):
            return False

    def remember_publication(self, bid, target_id):
        with self._conn() as conn:
            pub = self.proved(conn, [c for c in archive_copies(conn, self.tenant_id, target_id)
                                    if c["backup_id"] == bid]).get(bid)
        if pub:
            with archive_looks.transaction(self.ops.committer.conninfo, self.tenant_id) as conn:
                archive_looks.update(conn, self.tenant_id, bid, {"proof": pub.receipt})

    def _verify_publication(self, target, copy, proof):
        if target.remote:
            return target.verification(copy["name"], proof["size"], proof["sha256"])
        return "stream" if self._verify_present(target, copy, proof) else "mismatch"

    def _publication_look(self, target, copy, witness, place, origin):
        self.hook("archive.after_move")
        bid = copy["backup_id"]
        tid = copy["target_id"]
        with archive_looks.transaction(self.ops.committer.conninfo, self.tenant_id) as conn:
            look = archive_looks.enter(conn, self.tenant_id, "read", tid, origin, {bid: True}, _now()) if origin else None
        result = None
        try:
            result = self._verify_publication(target, copy, witness)
            if result == "target_unavailable":
                raise UpmsError("archive_failed", reason=result)
        except (UpmsError, OSError):
            result = "target_unavailable"
            raise
        finally:
            if look is not None and result is not None:
                try:
                    with archive_looks.transaction(self.ops.committer.conninfo, self.tenant_id) as conn:
                        archive_looks.close(conn, self.tenant_id, look, {"status": result, "place": list(place)}, _now())
                except _FAULTS:
                    if result in ("stream", "digest"):
                        raise
        return result in ("stream", "digest")

    def verify_returns(self, target_id, target, listed):
        candidates = [c for c in self.copies(target_id) if c["state"] == "unreachable"
                      and c["current_at"] is not None and c["may_exist"] and c["name"] in listed]
        if not candidates:
            return
        gateb_entry.require_off_scratch(self.staging_root)
        with self._conn() as conn:
            proved = self.proved(conn, candidates)
            cfg = current_config(conn, self.tenant_id)
        for c in candidates:
            pub = proved.get(c["backup_id"])
            if self._verify_present(target, c, pub.witness if pub else None, cfg["signing_public_key"] if cfg else None):
                self._transition(c, "current", may_exist=True)

    def _reads_well(self, cfg_target, target, kept, signing_public):
        """Whether retention finds a kept copy good. What else this one read finds is on record at once: the status must
        not name the copy as verified until its next turn, weeks later (F-RP51W-01). It is a look of its own kind, since
        the one place for an open read may belong to the background (F-B62-08)."""
        c, witness = kept.copy, kept.witness
        if not witness:
            return self._verify_present(target, c, witness, signing_public)
        place = getattr(target, "publication_place", None) or physical_place(cfg_target, None)
        self._close_kept()
        with archive_looks.transaction(self.ops.committer.conninfo, self.tenant_id) as conn:
            bid = c["backup_id"]
            publication_place = place if c.get("off_machine") else ["unresolved", c["target_id"]]
            archive_looks.register(conn, self.tenant_id, bid, c["name"], publication_place, witness, landed=True)
            look = archive_looks.enter(conn, self.tenant_id, "kept", c["target_id"], archive_looks.epoch(
                conn, self.tenant_id, cfg_target), {bid: True}, _now())
        if look is None:
            return False
        outcome = {"status": "given_up"}
        try:
            try:
                outcome = (target.look(c["name"], witness, place) if isinstance(target, LocalTarget) else
                           {"status": target.verification(c["name"], witness["size"], witness["sha256"]), "place": place})
            except (OSError, UpmsError):
                outcome = {"error": "target_unavailable"}
        finally:
            self.kept_results[look[3][0]] = (look, outcome)
            try:
                self._close_kept()
            except _FAULTS:
                # Keep the observed result for the next recording turn. No removal while it is pending.
                if outcome.get("status") != "given_up":
                    raise UpmsError("archive_failed", reason="retention_verification_failed") from None
        return outcome.get("status") in ("stream", "digest")

    def _close_kept(self):
        for order, (look, outcome) in list(self.kept_results.items()):
            with archive_looks.transaction(self.ops.committer.conninfo, self.tenant_id) as conn:
                archive_looks.close(conn, self.tenant_id, look, outcome, _now())
            self.kept_results.pop(order, None)

    def _apply_policy(self, cfg_target: dict, target: Target, *, removed=None) -> list[str]:
        self._reconcile_log()
        tid = cfg_target["target_id"]
        with self._conn() as conn:
            cfg = current_config(conn, self.tenant_id)
            if _check_target(cfg_target) != next((t for t in (cfg or {}).get("targets", []) if t["target_id"] == tid), None):
                raise UpmsError("archive_failed", reason="configuration_changed")
            copies = archive_copies(conn, self.tenant_id, tid)
            proved = self.proved(conn, copies, required=True)
        keep, survivors = _kept_publications(cfg_target, proved)
        removed = [] if removed is None else removed
        candidates = _rotation_candidates(copies, survivors)
        if len({p.copy["name"] for p in survivors} | {c["name"] for c in candidates}) <= keep:
            return removed
        blocked = []
        for c in candidates:
            self.hook("archive.before_old_delete")
            if len(survivors) != keep or any(_rotation_order(p.copy) <= _rotation_order(c) for p in survivors):
                raise UpmsError("archive_failed", reason="insufficient_newer_publications")
            name = c["name"]
            try:
                newer = [p.copy["name"] for p in survivors]
                names = [name, *newer]
                checked = target.stamps(names)
                present = name in checked
                try:
                    own = not present or archive.ownership(
                        target.head(name, len(archive.MAGIC) + archive.MAX_HEADER), c["archive_id"]) == "ours"
                except (OSError, UpmsError):
                    own = False
                if not own:
                    blocked.append(name)
                    if c["state"] == "current":
                        with suppress(*_FAULTS):
                            self._transition(c, "unreachable", may_exist=True, failure="ownership_unproven")
                    continue
                if not all(self._reads_well(cfg_target, target, p, cfg.get("signing_public_key")) for p in survivors):
                    raise UpmsError("archive_failed", reason="retention_verification_failed")
                with self.ops.backup_config_lock:
                    with self.ops._operation_lock(), self._conn() as conn:
                        # A resolver could still commit a previously logged setting during the provider call.
                        if (current_config(conn, self.tenant_id) != cfg
                                or any(self.ops.log.entry(p).body["kind"] == "backup_config"
                                       for p in self.ops.log.unresolved_positions())):
                            raise UpmsError("archive_failed", reason="configuration_changed")
                        proved = self.proved(conn, archive_copies(conn, self.tenant_id, tid), required=True)
                    if _kept_publications(cfg_target, proved)[1] != survivors:
                        raise UpmsError("archive_failed", reason="insufficient_newer_publications")
                    final = target.stamps(names)
                    if (any(n not in final or final[n] != checked.get(n) for n in newer)
                            or name in final and final[name] != checked.get(name)):
                        raise UpmsError("archive_failed", reason="retention_verification_failed")
                    if name in final:
                        target.delete(name)
                if name in final and name in target.names():
                    raise UpmsError("archive_failed", reason="deletion_unverified")
            except (OSError, UpmsError) as error:
                reason = getattr(error, "fields", {}).get("reason", "target_unavailable")
                if isinstance(error, UpmsError) and error.code != "archive_failed":
                    raise
                if reason not in _WITHHELD and c["state"] == "current":
                    with suppress(*_FAULTS):
                        self._transition(c, "unreachable", may_exist=True, failure=reason)
                raise UpmsError("archive_failed", reason=reason, names=blocked + [name]) from None
            single = cfg_target["policy"] == "single"
            state = "provider_held" if target.remote else "replaced" if single else "removed"
            self._transition(c, state, may_exist=target.remote, claimed=[],
                             exit_basis="replaced" if single else "verified_removal",
                             rotation_due=_expiry(cfg_target["retention"]) if target.remote else None)
            removed.append(c["name"])
        if blocked:
            raise UpmsError("archive_failed", reason="ownership_unproven", names=blocked)
        return removed

    # ------------------------------------------------------------ one publication

    def publish(self, built: archive.Built, cfg_target: dict, target: Target) -> Outcome:
        """Publish one built archive to one target under the archive lock; see the module docstring.

        Each name is **claimed** in the inventory only after it was seen absent, and before
        anything is written under it; a name seen taken is ``name_exists`` and is never claimed
        or deleted (F-I5R-01, F-I5R-03)."""
        tid, name = cfg_target["target_id"], built.name
        witness = {"size": built.size, "sha256": built.sha256}
        # Where the bytes go is resolved once, by the preflight, and recorded with the copy.
        common = {"archive_id": built.archive_id, "target_id": tid, "name": name, "cut": built.cut,
                  "cut_at": built.cut_at.isoformat(), "closure": built.closure,
                  "off_machine": bool(getattr(target, "off_machine", False))}
        direct = not target.can_move
        first = name if direct else name + ".partial"
        present = set(target.names())
        refused = "name_exists" if first in present or name in present else None
        store = getattr(target, "storage_dir", None)
        if refused is None and store is not None:
            # A copy written to local storage consumes the allocation when it lies inside it, and
            # the protected host volume when it shares it (F-I5S-04, F-I5T-05). Each copy is
            # checked against what earlier copies of this run left.
            try:
                if self._inside_allocation(store):
                    self.admission.require(built.size)
                elif self._on_host_volume(store):
                    self.admission.require_volume(built.size)
            except UpmsError:
                refused = "disk_reserve"
        if refused is not None:
            return self._fail({**common, "cut_history": built.cut_history}, refused)
        bid = self.record(**common, state="staged", prior_state=None, may_exist=True, claimed=[first],
                          cut_history=built.cut_history)
        c = {**common, "backup_id": bid, "state": "staged", "claimed": [first], "may_exist": True}
        place = getattr(target, "publication_place", None) or physical_place(cfg_target, None)

        def about_to_land():
            with archive_looks.transaction(self.ops.committer.conninfo, self.tenant_id) as conn:
                origin = archive_looks.epoch(conn, self.tenant_id, cfg_target)
                archive_looks.register(conn, self.tenant_id, bid, name, place, witness, origin)
            return origin

        def reached_final_name():
            with archive_looks.transaction(self.ops.committer.conninfo, self.tenant_id) as conn:
                archive_looks.update(conn, self.tenant_id, bid, {"landed": True})

        def abandon(reason):
            return self._fail(c, reason, target=target, retention=cfg_target["retention"])

        try:
            try:
                if direct:
                    origin = about_to_land()
                target.put(built.path, first)
                if direct:
                    reached_final_name()
            except FileExistsError:
                # Taken between the listing and the put (only a writer outside UPMS can do that):
                # the claim is withdrawn and nothing is deleted.
                return self._fail(c, "name_exists", never_sent=True)
            self.hook("archive.after_partial")
            if direct:
                if not self._publication_look(target, c, witness, place, origin):
                    return abandon("verification_failed")
                self._transition(c, "verified", may_exist=True)
                self.hook("archive.after_verify")
            else:
                if not target.verify(first, built.size, built.sha256):
                    return abandon("verification_failed")
                if name in target.names():
                    return abandon("name_exists")
                self._transition(c, "verified", may_exist=True, claimed=[first, name])
                self.hook("archive.after_verify")
                try:
                    origin = about_to_land()
                    target.move(first, name)
                    reached_final_name()
                except FileExistsError:
                    c["claimed"] = [first]   # the final is not ours
                    return abandon("name_exists")
                if not self._publication_look(target, c, witness, place, origin):
                    return abandon("verification_failed")
            try:
                out = self._transition(c, "current", may_exist=True, claimed=[name], attempt="succeeded",
                                       publication=witness)
            except UpmsError as e:
                if e.code != "revision_conflict":
                    raise
                return abandon("configuration_changed")
        except AttemptRefusal:
            raise
        except (OSError, UpmsError) as e:
            if isinstance(e, UpmsError) and e.code != "archive_failed":
                raise
            reason = e.fields.get("reason", "target_unavailable") if isinstance(e, UpmsError) else "target_unavailable"
            return abandon(reason)
        try:
            self.hook("archive.after_record")
            self.remember_publication(bid, tid)
            self._apply_policy(cfg_target, target, removed=out.removed)
        except _FAULTS as error:                # it stands beside the publication, which is recorded (§14.5 step 4)
            if not isinstance(error, UpmsError):
                error = UpmsError("archive_failed", reason="incomplete")
            out.retention_failure = error.fields["reason"] if error.code == "archive_failed" else error.to_dict()
            out.retention_blocked = error.fields.get("names", [])
        return out

    def _inside_allocation(self, path: str) -> bool:
        data = os.path.realpath(self.admission.data_dir)
        return os.path.commonpath([os.path.realpath(path), data]) == data

    def _on_host_volume(self, path: str) -> bool:
        try:
            return os.stat(path).st_dev == os.stat(self.admission.data_dir).st_dev
        except OSError:
            return True                      # cannot tell: checked as if it shared the volume

    # ------------------------------------------------------------ one run

    def _clear_staging(self) -> None:
        """Clear confirmed build material under the writer lease, keeping attempt evidence."""
        self._require_staging_root()
        active = self.active_run[0] if self.active_run else None
        paths = {path for _, path in self._staged_paths()}
        try:
            with backup_work.directory(self.staging_root) as root:
                paths.update(os.path.join(self.staging_root, name) for name in os.listdir(root)
                             if archive._ARCHIVE_ID.fullmatch(name))
            for path in sorted(p for p in paths if os.path.basename(p) != active):
                backup_work.remove_tree(path, "archive", private=True)
        except OSError:
            self._staging_refusal()

    @staticmethod
    def _staging_refusal():
        raise UpmsError("archive_failed", reason="incomplete", detail="staging_not_cleared")

    def _require_staging_root(self):
        os.makedirs(self.staging_root, mode=0o700, exist_ok=True)
        root = os.lstat(self.staging_root)
        if not stat.S_ISDIR(root.st_mode) or root.st_uid != os.getuid() or (root.st_mode & 0o077):
            self._staging_refusal()

    def _staged_paths(self):
        data = os.path.realpath(self.admission.data_dir)
        with self._conn() as conn:
            rows = conn.execute("SELECT archive_id, staging_dir FROM upms_meta.archive_staging"
                                " WHERE tenant_id = %s", (self.tenant_id,)).fetchall()
        for aid, path in rows:
            if (os.path.basename(path) != aid or not archive._ARCHIVE_ID.fullmatch(aid)
                    or os.path.commonpath([os.path.realpath(path), data]) != data):
                self._staging_refusal()
            yield aid, path

    def _start_staging(self, archive_id, staged, created, due):
        """Persist the admitted attempt before transfer setup, beside its staging directory."""
        self._staging("INSERT INTO upms_meta.archive_staging (archive_id, tenant_id, staging_dir)"
                      " VALUES (%s, %s, %s)", (archive_id, self.tenant_id, staged))
        temporary = staged + ".attempt.new"
        archive._write_file(temporary, json.dumps({"created": created.isoformat(),
                                                   "targets": [t["target_id"] for t in due]}).encode())
        os.replace(temporary, staged + ".attempt")
        _fsync_dir(os.path.dirname(staged))

    def _finish_staging(self, archive_id, staged):
        if not self._inside_allocation(staged):
            self._staging_refusal()
        try:
            gone = _staging_state(staged) is None
        except UpmsError:
            gone = False
        if gone:
            for suffix in (".attempt", ".attempt.new"):
                try:
                    os.unlink(staged + suffix)
                except FileNotFoundError:
                    pass
            _fsync_dir(os.path.dirname(staged))
            self._staging("DELETE FROM upms_meta.archive_staging WHERE archive_id = %s", (archive_id,))

    def _staging(self, sql: str, params: tuple) -> None:
        with connect(self.ops.committer.conninfo, autocommit=True) as c:
            c.execute(sql, params)

    def _failed_attempt(self, targets_: list[dict], *, archive_id: str, name: str, reason: str,
                        cut: int = 0, cut_at: str | None = None, closure: dict | None = None, settle=False):
        cut_at = cut_at or _now().isoformat()
        for t in targets_:
            self._fail(dict(archive_id=archive_id, target_id=t["target_id"], name=name, cut=cut, cut_at=cut_at,
                            closure=closure or {"closure": "unknown"}, off_machine=False), reason,
                       lookup=True, settle=settle)
            settle = False

    def _reconcile_log(self):
        """Resolve pending archive transitions before treating the inventory as complete."""
        with self.ops._operation_lock():
            pending = [pos for pos in self.ops.log.unresolved_positions()
                       if self.ops.log.entry(pos).body["kind"] == "archive_copy"]
            self.ops.log.flush_pending()
            if pending:
                self.ops._resolve_before(max(pending) + 1)

    def _reconcile_attempts(self, active_archive):
        for c in self.copies():
            if c["archive_id"] != active_archive and c["state"] in STAGING_STATES:
                self._fail(c, c["failure"] or "interrupted")

        for aid, staged in self._staged_paths():
            if aid == active_archive:
                continue
            path = staged + ".attempt"
            try:
                with open(path, "rb", opener=lambda p, flags: os.open(p, flags | os.O_NOFOLLOW)) as f:
                    attempt = json.load(f)
            except FileNotFoundError:
                self._finish_staging(aid, staged)
                continue
            except (OSError, ValueError):
                self._staging_refusal()
            try:
                at = _dt.datetime.fromisoformat(attempt["created"])
                targets = attempt["targets"]
                if at.utcoffset() is None or not targets or not all(is_id(tid) for tid in targets):
                    self._staging_refusal()
            except (KeyError, TypeError, ValueError):
                self._staging_refusal()
            self._failed_attempt([{"target_id": tid} for tid in targets], archive_id=aid,
                                 name=archive.archive_name(self.instance, at, aid),
                                 cut_at=at.isoformat(), reason="interrupted")
            self._finish_staging(aid, staged)

    def _history(self, rclone_dump: dict | None) -> tuple[dict[str, set[tuple]], dict[str, set[tuple]]]:
        """Every binding (``_binding``) and every physical place each target identity had, over all
        configuration revisions (F-I5R-02, F-I5S-02, F-I5T-04)."""
        places: dict[str, set[tuple]] = {}
        bindings: dict[str, set[tuple]] = {}
        with self._conn() as conn:
            revisions = conn.execute("SELECT targets FROM canonical.backup_config"
                                     " WHERE tenant_id = %s ORDER BY revision_no", (self.tenant_id,)).fetchall()
        for (targets_,) in revisions:
            for t in targets_:
                places.setdefault(t["target_id"], set()).add(physical_place(t, rclone_dump))
                bindings.setdefault(t["target_id"], set()).add(_binding(t))
        return places, bindings

    def _preflight(self, cfg: dict, due: list[dict],
                   config: str | None) -> list[tuple[dict, Target | None, str | None]]:
        """Before the build and any target cleanup: refuse each due target that cannot be cleaned up
        safely. Nothing is deleted or recorded here. One place model covers every target
        (``physical_place``), and every target identity that is configured or has or may have
        copies, in any configuration revision (F-I5S-02, F-I5S-03, F-I5T-03, F-I5T-04):

        * ``target_rebound``: the identity was bound to more than one class or locator, the
          same rule configuration applies (``_binding``); or it now resolves on or off this
          machine where a copy that may still exist was recorded the other way, so the rclone
          name has changed meaning under it (F-I5V-02);
        * ``target_unavailable``: a remote whose chain cannot be resolved, or that cannot be opened;
        * a reason in ``gateb_entry.SCRATCH_REFUSALS``: its local place is on scratch or unproved;
        * ``target_alias``: another such identity shares the place; or another one is unresolved,
          so it could be anywhere; or, for remote storage, another remote identity has the same
          backend type, since two rclone remotes of one provider account cannot be told apart
          (an enforced restriction: one remote target per provider type while the other may
          hold copies);
        * ``target_not_exclusive``: the target folder, local or remote, holds a name that is not
          this instance's archive or disable marker (readings I-21 and I-160)."""
        dump = (config.config_dump() if config is not None else None) if self.transfer is not None else (
            rclone_config_dump(config, self.rclone))
        places, bindings = self._history(dump)
        # The copies that may hold bytes somewhere. An attempt recorded without *may exist* wrote
        # nothing, so its recorded place is no evidence of where the target was (F-I5W-02).
        held = [c for c in self.copies() if c["may_exist"]]
        relevant = {x["target_id"] for x in cfg["targets"]} | {c["target_id"] for c in held}
        own = re.compile(rf"^upms-{re.escape(self.instance)}-\d{{8}}T\d{{6}}Z-[0-9a-f]{{8}}\.upmsarc(\.partial)?$")
        out = []
        for t in due:
            tid = t["target_id"]
            if len(bindings.get(tid, set())) != 1 or len(places.get(tid, set())) != 1:
                out.append((t, None, "target_rebound"))
                continue
            (place,) = places[tid]
            if place[0] == "unresolved":
                out.append((t, None, "target_unavailable"))
                continue
            away = off_machine(t, dump)
            if any(c["target_id"] == tid and c["off_machine"] != away for c in held):
                out.append((t, None, "target_rebound"))
                continue
            alias = False
            for i in relevant - {tid}:
                for p in places.get(i, set()):
                    alias |= p == place
                    alias |= p[0] == "unresolved" or (place[0] == "remote" and p[0] == "remote" and p[1] == place[1])
            if alias:
                out.append((t, None, "target_alias"))
                continue
            refused = scratch_refusal(t, dump)
            if refused is not None:
                out.append((t, None, refused))
                continue
            try:
                if t["class"] == "remote" and self.transfer is not None:
                    if config is None:
                        raise UpmsError("archive_failed", reason="target_unavailable")
                    tgt = config.target(t)
                else:
                    tgt = open_target(t, rclone_config=config, rclone=self.rclone)
                if isinstance(tgt, LocalTarget):
                    tgt.upload_hook = self.hook
                    if physical_place({"class": "local", "locator": {"path": tgt.path}}, None) != place:
                        raise UpmsError("archive_failed", reason="target_unavailable")  # not the one compared above
                tgt.storage_dir = storage_dir(t, dump)
                tgt.local_path = _local_path(t, dump)
                tgt.off_machine = away
                tgt.publication_place = place
                foreign = [n for n in tgt.names()
                           if not (own.fullmatch(backup_work.archive_partial(n)) or disable_marker.name_matches(n, self.instance))]
                if foreign:
                    out.append((t, None, "target_not_exclusive"))
                    continue
                if t["class"] == "remote" and place[0] == "inode" and backup_work.child_fds():
                    committer = self.ops.committer
                    if not hasattr(committer, "local_aliases"):
                        committer.local_aliases = {}
                    bound = (tgt.local_path, place[1:])
                    if committer.local_aliases.setdefault(tid, bound) != bound:
                        committer.local_aliases[tid] = None
                out.append((t, tgt, None))
            except UpmsError as e:
                if e.code != "archive_failed":
                    raise
                out.append((t, None, "target_unavailable"))
            except OSError:
                out.append((t, None, "target_unavailable"))
        return out

    @gateb_entry.guarded(transaction=gateb_entry.Transaction.LAUNCH,
                         data_dir=lambda self, **kwargs: self.admission.data_dir,
                         paths=lambda self, **kwargs: (self.staging_root, self.rclone_config))
    def run(self, *, targets: list[str] | None = None, retention_only=False):
        """``upms backup run [--target ⟨t⟩]``: build one archive and publish it to every due target,
        under the tenant's archive lock.

        The lock that excludes another writer is an exclusive ``flock`` on a file in the data
        directory (F-I5U-02). Dump and transfer children inherit it and the work-area lease.
        The PostgreSQL advisory lock ends with its session, which can be lost mid-run."""
        self.outcomes, self.first_failure = {}, {}
        try:
            with self.locked() as lock_fd:
                return self._run(targets, lock_fd, retention_only)
        except (psycopg.Error, UpmsError, Cancelled) as error:
            if not self.outcomes:
                raise
            # What is recorded stands beside the refusal that ended the run (§14.5 step 4, F-B62-03).
            ended = error if isinstance(error, (UpmsError, Cancelled)) else UpmsError(
                "archive_failed", reason="incomplete", detail=type(error).__name__)
            ended.fields["outcomes"] = [vars(out) for out in self.outcomes.values()]
            raise ended from None

    def retry_retention(self, targets):
        return self.run(targets=targets, retention_only=True)

    @contextmanager
    def locked(self, *, work=True):
        # While an inventory transition is restore-unresolved, no run touches any target or copy:
        # its outcome is unknown, so cleanup could not tell an interrupted publication from a
        # finished one (§14.4 step 3; F-R6S-02). Refused before anything, until the owner
        # dispositions it.
        entries = {e.position: e.body for e in self.ops.log.entries()}
        held_back = sorted(p for p in self.ops.unresolved if entries.get(p, {}).get("kind") == "archive_copy"
                           or entries.get(p, {}).get("replayable_state", {}).get("kind") in
                           {"reconcile", "reconcile_none", "residual", "residual_exit"})
        if held_back:
            raise UpmsError("restore_unresolved", positions=held_back)
        path = os.path.join(self.admission.data_dir, f".upms-backup-{self.tenant_id}.lock")
        with open(path, "a+b") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            custody = backup_work.producer(self.admission.data_dir) if work else nullcontext()
            with custody, connect(self.ops.committer.conninfo, autocommit=True) as lock:
                lock.execute("SELECT pg_advisory_lock(%s)", (_lock_key(self.tenant_id),))
                try:
                    with backup_work.inherit(held.fileno()) if work else nullcontext():
                        yield held.fileno()
                finally:
                    try:
                        lock.execute("SELECT pg_advisory_unlock(%s)", (_lock_key(self.tenant_id),))
                    except psycopg.Error:
                        pass                      # a lost session has released it already

    def _run(self, targets: list[str] | None, lock_fd, retention_only=False):
        """Admit space, preserve the attempt, preflight and build before touching the targets.
        A build refused at the reserve leaves inventory and targets alone (D4 §14.5)."""
        with self._conn() as conn:
            cfg = current_config(conn, self.tenant_id)
        if cfg is None or not cfg["targets"]:
            raise UpmsError("plan_invalid", reason="archives_not_enabled")
        due = [t for t in cfg["targets"] if targets is None or t["target_id"] in targets]
        if not due or (targets is not None and {t["target_id"] for t in due} != set(targets)):
            raise UpmsError("plan_invalid", reason="backup_target")
        if retention_only:
            failed = False
            with self.transfer_session(lock_fd, due) as transfer:
                for settings, target, _ in self._preflight(cfg, due, transfer):
                    try:
                        if target is None:
                            raise UpmsError("archive_failed")
                        self._apply_policy(settings, target)
                    except UpmsError as error:
                        if error.code != "archive_failed":
                            raise
                        failed = True
            return failed
        with self.record_lock:
            if self.check is not None:
                self.check()
            archive_id, created = archive.new_archive_id(), _now()
            self.active_run = (archive_id, created, archive.archive_name(self.instance, created, archive_id), due)
            self.active_cut = None
        name = self.active_run[2]
        staged = None
        default_reason = "incomplete"
        ended, outcomes = False, None
        try:
            self._clear_staging()
            with self._conn() as conn:
                estimate = archive.staging_estimate(conn, self.tenant_id, self.ops.log.size)
            self.admission.require(estimate)
            # A refused result key is not an interrupted publication attempt.
            # Check before creating staging that a later run could reconcile.
            with self._conn() as conn:
                self.ops.committer._check_archive_result_key(conn, _personal_scope(conn, self.tenant_id))
            staged = os.path.join(self.staging_root, archive_id)
            self._start_staging(archive_id, staged, created, due)
            default_reason = "target_unavailable"
            with self.transfer_session(lock_fd, cfg["targets"]) as config:
                default_reason = "incomplete"
                outcomes = self._run_with(cfg, due, config)
            ended = True
            return outcomes
        except (*_FAULTS, Cancelled) as e:
            if isinstance(e, UpmsError):
                if e.code not in ("archive_failed", "recovery_log_unavailable", "revision_conflict"):
                    raise
                reason = e.fields.get("reason", default_reason)
            else:
                reason = e.fields.get("reason", "interrupted") if isinstance(e, Cancelled) else default_reason
            if reason != "disk_reserve" or isinstance(e, AttemptRefusal):
                with suppress(*_FAULTS, Cancelled):        # the next run records what is left
                    # A failed reply can leave a commit durable on one side. Settle it first.
                    self.admission.require(0)
                    self._reconcile_log()
                    try:
                        self._reconcile_attempts(archive_id)
                    finally:
                        # Finish this attempt even if an older staging path could not be inspected.
                        # Recording it last preserves the observable order of attempts.
                        cut = self.active_cut or {"cut_at": created.isoformat()}
                        self._failed_attempt(due, archive_id=archive_id, name=name, reason=reason, **cut)
                        ended = True
            else:
                ended = True
            if isinstance(e, (OSError, InventoryFault)):        # the run's own refusal (D4 §18, F-B48-07)
                raise UpmsError("archive_failed", reason=reason, detail=type(e).__name__) from None
            raise
        finally:
            if ended and staged is not None and os.path.isdir(os.path.dirname(staged)):
                try:
                    self._finish_staging(archive_id, staged)
                except _FAULTS:
                    if outcomes is not None:            # the first failure keeps its name; the next run clears
                        self._staging_refusal()

    @contextmanager
    def transfer_session(self, lock_fd, targets):
        if self.transfer is not None:
            relevant = {target["target_id"] for target in targets}
            relevant.update(copy["target_id"] for copy in self.copies() if copy["may_exist"])
            with self._conn() as conn:
                remote = any(t["target_id"] in relevant and t["class"] == "remote"
                             for (revision,) in conn.execute(
                                 "SELECT targets FROM canonical.backup_config WHERE tenant_id = %s",
                                 (self.tenant_id,)) for t in revision)
            if remote:
                with self.transfer(lock_fd) as session:
                    yield session
            else:
                yield None
            return
        _sweep_snapshots(self.rclone_config, self.tenant_id)
        config, scratch = _snapshot_config(self.rclone_config, self.tenant_id)
        try:
            yield config
        finally:
            if scratch is not None:
                shutil.rmtree(scratch, ignore_errors=True)

    def _run_with(self, cfg: dict, due: list[dict], config: str | None) -> list[Outcome]:
        checked = self._preflight(cfg, due, config)
        self.first_failure.update((t["target_id"], why) for t, target, why in checked if target is None and why)
        if all(why in gateb_entry.SCRATCH_REFUSALS for _, _, why in checked):
            # No target may receive the archive, so none is built.
            archive_id, _, name, _ = self.active_run
            self._failed_attempt(due, archive_id=archive_id, name=name, reason=checked[0][2], settle=True)
            return list(self.outcomes.values())
        archive_id, created, name, _ = self.active_run
        return self._build_and_publish(cfg, checked, archive_id, created, name)

    def _build_and_publish(self, cfg: dict, checked: list, archive_id: str, created, name: str) -> list[Outcome]:
        try:
            built = archive.build(
                conninfo=self.ops.committer.conninfo, tenant_id=self.tenant_id, instance=self.instance,
                store=self.store, kms=self.kms, log=self.ops.log, log_key=self.log_key,
                recovery_public_key=cfg["recovery_public_key"], staging_root=self.staging_root,
                pg_bin=self.pg_bin, admission=self.admission, snapshot_disk=self.ops.committer.disk,
                prefix_deadline_s=self.prefix_deadline_s, poll_s=self.poll_s,
                protection_view=getattr(self.ops.committer, "replica_protection", None),
                hook=self.hook, archive_id=archive_id, created=created,
                pin_seconds=self.pin_seconds, build_seconds=self.build_seconds, expected_config=cfg)
        except (OSError, crypto.KmsUnavailable) as e:
            # A key-store or file-system error is a failed attempt too (I-24).
            raise UpmsError("archive_failed", reason="incomplete", detail=type(e).__name__) from None
        self.active_cut = {"cut": built.cut, "cut_at": built.cut_at.isoformat(), "closure": built.closure}
        try:
            custody = any(version == 47 for version, _ in built.manifest["schema"])
            self._staging("UPDATE upms_meta.archive_staging SET cut = %s"
                          + (", cut_history = %s" if custody else "") + " WHERE archive_id = %s",
                          (built.cut,) + ((built.cut_history,) if custody else ()) + (archive_id,))
            self._settle_attempts(archive_id)
            for t, tgt, why in checked:
                if tgt is not None and tgt.local_path is not None:
                    # A link on its path may have been re-pointed during the build.
                    why = gateb_entry.scratch_refusal(tgt.local_path)
                    tgt = None if why is not None else tgt
                if tgt is not None:
                    try:
                        self.recover(t, tgt, retain=False)
                    except UpmsError as e:
                        if e.code != "archive_failed":
                            raise
                        tgt, why = None, e.fields.get("reason", "target_unavailable")
                if tgt is not None:
                    try:
                        self.publish(built, t, tgt)
                        continue
                    except AttemptRefusal:
                        raise
                    except (OSError, UpmsError) as error:
                        if isinstance(error, UpmsError) and error.code != "archive_failed":
                            raise
                        why = getattr(error, "fields", {}).get("reason", "target_unavailable")
                self._failed_attempt([t], archive_id=archive_id, name=name, reason=why, **self.active_cut)
            return list(self.outcomes.values())
        finally:
            with suppress(OSError):
                backup_work.remove_tree(os.path.dirname(built.path), "archive", private=True)

    def _settle_attempts(self, archive_id):
        self._reconcile_log()
        self._reconcile_attempts(archive_id)


# ==================================================================== discovery (§14.5)

@dataclass
class Discovered:
    name: str
    validated: archive.Validated | None
    rejected: str | None             # the error code, when rejected


def discover(target: Target, kit: archive.Kit, workdir: str, *,
             pg_bin: str) -> tuple[Discovered | None, list[Discovered]]:
    """Apply §14.4 step 1's complete validation to every candidate on a target; returns the
    valid one with the greatest cut (then the latest creation), and every candidate with its
    outcome. A name is only a hint: a candidate whose name or content fails is rejected without
    stopping the scan (F-I5B-10, F-I5R-08). Ordering uses only validated manifest fields."""
    from .upgrade import require_legacy_programs

    require_legacy_programs()
    names = [n for n in target.names() if archive.NAME.fullmatch(n)]
    epoch = _dt.datetime.min.replace(tzinfo=_dt.timezone.utc)
    names.sort(key=lambda n: (archive.name_time(n) or epoch, n), reverse=True)
    seen: list[Discovered] = []
    best, best_key = None, None
    for i, n in enumerate(names):
        opened = os.path.join(workdir, f"candidate-{i}")
        local = opened + ".upmsarc"
        try:
            target.fetch(n, local)
            v = archive.validate(local, kit, opened, pg_bin=pg_bin)
            key = (v.manifest["cut"], _dt.datetime.fromisoformat(v.manifest["created_at"]))
        except (UpmsError, OSError, ValueError) as e:
            seen.append(Discovered(n, None, e.code if isinstance(e, UpmsError) else "archive_failed"))
            shutil.rmtree(opened, ignore_errors=True)
            continue
        finally:
            if os.path.exists(local):
                os.unlink(local)
        d = Discovered(n, v, None)
        seen.append(d)
        beaten = d
        if best is None or key > best_key:
            beaten, best, best_key = best, d, key
        if beaten is not None:          # only the offer keeps its opened files, so many archives need no more room
            shutil.rmtree(os.path.dirname(beaten.validated.root))
    return best, seen


# ==================================================================== protection statement (§14.5)

def effective_mode(cfg: dict | None) -> str:
    if cfg is None:
        return "none"
    if cfg["replica_enabled"]:
        return "replica"
    return "archive" if cfg["targets"] else "none"


def archive_bindings(conn, tenant):
    bindings = {}
    for (old,) in conn.execute("SELECT targets FROM canonical.backup_config WHERE tenant_id = %s", (tenant,)):
        for target in old:
            bindings.setdefault(target["target_id"], set()).add(_binding(target))
    return bindings


def _archive_status(conn, tenant_id, cfg, now, writer, brief):
    targets_out = []
    newest = {}
    warnings = set()
    bindings = archive_bindings(conn, tenant_id) if cfg else {}
    rows = archive_copies(conn, tenant_id, attempts=True, brief=brief) if cfg else []
    facts = archive_looks.files(conn, tenant_id, ["", *(c["backup_id"] for c in rows)]) if writer and rows else {}
    basis = facts.pop("", {}).get("basis")
    log = writer.ops.log if facts else None
    uncertain = log is not None and log.frontier is None
    proved = archive_looks.proved(conn, writer, rows, facts, head=log.head if uncertain else None) if facts else {}
    if writer and not brief:
        proved.update(writer.proved(conn, [c for c in rows if c["exit_basis"] is not None], nonblocking=True))
    remnants = [{"target_id": c["target_id"], "name": name} for c in rows
                if c["state"] == "failed" and c["failure"] == "ownership_unproven" for name in c["claimed"]]

    def arch(c):
        return {k: c[k] for k in ("name", "cut", "cut_at", "closure", "state")}

    for t in (cfg or {}).get("targets", []):
        tid = t["target_id"]
        copies = [c for c in rows if c["target_id"] == tid]
        past = [proved[c["backup_id"]] for c in copies if c["backup_id"] in proved]
        last_success = max(past, key=lambda p: p.time, default=None)
        last_attempt = max((c for c in copies if c["attempt"] is not None),
                           key=lambda c: c["attempt_at"], default=None)
        last_outcome = last_attempt["attempt"] if last_attempt is not None else None
        if last_outcome == "succeeded" and last_attempt["backup_id"] not in proved:
            last_outcome = "unproved"
        if last_outcome == "failed":
            warnings.add("last_attempt_failed")
        rebound = len(bindings.get(tid, set())) > 1
        pending = [Publication(c, c["current_at"], facts[c["backup_id"]].get("witness")) for c in copies
                   if uncertain and c["current_at"] is not None and c["backup_id"] not in proved
                   and facts.get(c["backup_id"], {}).get("proof")]
        epoch = archive_looks.epoch(conn, tenant_id, t) if (past or pending) and not rebound else None
        checks, doubt_dates = {}, {}
        for pub in past + pending if epoch is not None else ():
            if not pub.eligible:
                continue
            c = pub.copy
            bid = c["backup_id"]
            file = facts.get(bid, {})
            witness = pub.witness if file.get("witness") == pub.witness else None
            check = archive_looks.view(archive_looks.state(file, epoch), witness, now, basis)
            if uncertain and check["check_state"] != "found_bad":
                check.update(check_state="could_not_check", check_reason="recovery_log_unavailable")
            if check["doubt"] and check["doubt"][0] is None:
                reason = check["doubt"][1]
                if reason in ("instance_restored", "target_reconfigured"):
                    if reason not in doubt_dates:
                        doubt_dates[reason] = archive_looks.doubt_time(conn, tenant_id, epoch, reason)
                    check["doubt"][0] = doubt_dates[reason]
            checks[bid] = check
            if t["class"] == "remote" and c["off_machine"]:
                key = check["check_state"]
                candidate = {**arch(c), **check, "target_id": tid}
                if key not in newest or (candidate["cut"], candidate["name"]) > (newest[key]["cut"], newest[key]["name"]):
                    newest[key] = candidate
            if t["class"] == "declared_off_machine" and ("declared" not in newest or c["cut"] > newest["declared"]["cut"]):
                newest["declared"] = {**arch(c), "target_id": tid}
        current = [c for c in copies if checks.get(c["backup_id"], {}).get("check_state") == "verified"]
        away = t["class"] == "remote" and any(c["off_machine"] for c in current)
        unverified = [c["name"] for c in copies if c["backup_id"] in checks and c not in current]
        latest = next((checks[c["backup_id"]] for c in sorted(copies, key=_rotation_order, reverse=True)
                       if c["backup_id"] in checks), {})
        keep, keepers = _kept_publications(t, proved)
        blocked = None
        older = _rotation_candidates(copies, keepers)
        if len({p.copy["name"] for p in keepers} | {c["name"] for c in older}) > keep:
            if len(keepers) < keep or any(_rotation_order(p.copy) <= _rotation_order(c)
                                          for c in older for p in keepers):
                blocked = "insufficient_newer_publications"
            elif any(checks.get(p.copy["backup_id"], {}).get("check_state") == "found_bad" for p in keepers):
                blocked = "retention_verification_failed"
            elif older:
                blocked = next((c["failure"] for c in older if c["state"] == "unreachable" and c["failure"]), "pending")
        entry = {
            "target_id": tid, "class": t["class"], "policy": t["policy"],
            "configured": True, "effective": bool(current), "rebound": rebound,
            "verified_off_machine": bool(away),
            "declared": t["class"] == "declared_off_machine",
            "last_verified_success": None if last_success is None else
                {**arch(last_success.copy), "time": last_success.time.isoformat(),
                 "state_now": last_success.copy["state"]},
            "last_attempt": None if last_attempt is None else
                {"time": last_attempt["attempt_at"].isoformat(), "outcome": last_outcome,
                 "failure": last_attempt["failure"] if last_outcome == "failed" else None},
            "current": [{**arch(c), **checks[c["backup_id"]]} for c in current],
            "archive_checks": [{**arch(c), **checks[c["backup_id"]]} for c in copies if c["backup_id"] in checks],
            "check_state": "verified" if current else latest.get("check_state", "absent"),
            "unverified": unverified, "checked_at": latest.get("listed_at"),
            "retention_failure": blocked,
            "retention_blocked": [c["name"] for c in older if c["state"] == "unreachable" and c["failure"]],
            "unproven_remnants": sorted(r["name"] for r in remnants if r["target_id"] == tid),
            "period_hours": 24,
        }
        targets_out.append(entry)
    off = newest.get("verified")
    if off is None:
        warnings.add("could_not_check" if "could_not_check" in newest else "no_verified_off_machine_copy")
    if off is not None and now - _dt.datetime.fromisoformat(off["cut_at"]) > _dt.timedelta(days=2):
        warnings.add("newest_off_machine_copy_too_old")
    return {"targets": targets_out, "warnings": warnings,
            "unconfigured_unproven_remnants": [r for r in remnants
                                               if r["target_id"] not in {t["target_id"] for t in targets_out}],
            "newest_verified_off_machine": off, "newest_declared_off_machine": newest.get("declared"),
            "archive_observation": off or newest.get("could_not_check") or newest.get("found_bad")}


def protection(conn, tenant_id, now=None, *, replica_synchronized=False, replica_core=None,
               replica_observation=None, replica_counted_lately=False, historical=False, brief=False, writer=None):
    """What core §12.7 says of this configuration at ``now``. A replica that is configured and does not count warns
    at once; ``l0_line`` alone waits for one that ``counted_lately`` (Amendment 26)."""
    now = now or _now()
    cfg = current_config(conn, tenant_id) or {}
    configured_replica = cfg.get("replica_enabled", False)
    synchronized = configured_replica and replica_synchronized
    view = _archive_status(conn, tenant_id, cfg, now, writer, brief)
    found = view["archive_observation"] or {}
    attempted = found.get("last_failed_look")
    bad = found.get("last_bad_look")
    dated = [at for at in (found.get("listed_at"), found.get("read_at")) if at]
    checked_at = max(dated + ([attempted[0]] if attempted else []) + ([bad[0]] if bad else []), default=None)
    lines = {"no_verified_off_machine_copy": "no verified off-machine archive",
             "newest_off_machine_copy_too_old": "newest off-machine copy is old",
             "last_attempt_failed": "last archive attempt failed",
             "could_not_check": "protection could not be checked"}
    missing = {"no_verified_off_machine_copy", "could_not_check"}
    warnings = [] if historical and synchronized else [
        w for w in lines if w in view["warnings"] and not (w in missing and synchronized)
    ]
    shown = [w for w in warnings if not (w in missing and replica_counted_lately)]
    label = "tried" if attempted and attempted[0] == checked_at else "checked"
    checked = f" (last {label} {checked_at})" if checked_at and missing.intersection(shown) else ""
    loss = _would_lose(synchronized, view["newest_verified_off_machine"], view["newest_declared_off_machine"])
    if loss["row"] in ("none", "declared_only") and found.get("check_state") == "could_not_check" and not historical:
        loss = {"row": "unknown", "text": "Not known; its last looks are shown"}
    if loss["row"] == "verified_off_machine":
        loss["text"] += f" (read {found['read_at']}, {found['read_kind']}; listed {found['listed_at']})"
    elif synchronized and replica_observation:
        loss["text"] += f" (last checked {replica_observation['checked_at']})"
    return {**view, "mode": effective_mode(cfg or None), "configured_replica": configured_replica,
            "archive_checked_at": checked_at,
            "replica_synchronized": synchronized, "warnings": warnings,
            **({"replica_observation": replica_observation} if configured_replica and replica_observation else {}),
            **({"replica_core": replica_core} if replica_core is not None else {}),
            "l0_line": None if not shown else
                f"Backup: {'; '.join(lines[w] for w in shown)}{checked}; see upms backup status",
            "would_lose": loss}


def _would_lose(replica_synchronized: bool, off: dict | None, declared: dict | None) -> dict:
    """Core 6.35 §12.7's row for this configuration."""
    if replica_synchronized:
        return {"row": "replica", "text": "Nothing acknowledged"}
    if off is not None:
        q = "" if off["closure"]["closure"] == "closed" else \
            f" (archive closure {off['closure']['closure']}: some operations' outcomes are not established)"
        return {"row": "verified_off_machine",
                "text": f"Saved point {off['cut_at']} (cut {off['cut']}){q}. "
                        "A basis for an estimate, not a promise that a restore will work. "
                        "Changes after the saved point may be lost, including deletions, restrictive controls "
                        "and objections. More may be lost if the backup cannot be used",
                "closure": off["closure"]}
    if declared is not None:
        return {"row": "declared_only", "text": "Unknown to UPMS; shown as declared",
                "closure": declared["closure"]}
    return {"row": "none", "text": "No off-machine recovery established"}
