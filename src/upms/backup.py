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
The canonical commit lock is never held across a transfer. A run is a preflight
that changes nothing, then the build, then per target recovery and publication;
a build refused at the reserve has therefore changed no record (SC-I5S-01).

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
4. record it ``current`` durably; only then apply the copy policy.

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

**Protection statement** (``protection``): the effective mode; per target its
class, whether it is effective, its last verified success and last attempt; the
newest verified off-machine archive among the **surviving** current copies, with
its cut, cut time and closure; core §12.7's row for what would be lost; and the
three warnings with the one-line L0 form (F-I5B-06).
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
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Callable, Protocol

import psycopg
from psycopg.types.json import Jsonb

from . import archive, crypto, disable_marker, gateb_entry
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
                and os.path.isabs(loc["path"])):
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
    mounts, symbolic links and aliases compare equal; a directory that does not exist now is its
    real path. Any other remote is its backend type, the resolved remote name and path. A remote
    whose chain cannot be read (``_resolve``) is ``unresolved``."""
    loc = t["locator"]
    if t["class"] == "remote":
        r = _resolve(loc["remote"], loc["path"], rclone_dump)
        if r is None:
            return ("unresolved", loc["remote"])
        kind = r[0]
        if kind != "local":
            return ("remote", kind, r[1], r[2].strip("/"))
    path = storage_dir(t, rclone_dump)
    try:
        st = os.stat(path)
    except OSError:
        return ("dir", path)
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
    (``succeeded`` or ``failed``, set once when the publication attempt concludes). Only the
    ``recovery`` service principal writes it. A transition must repeat the copy's immutable
    fields exactly; its precondition is the copy's prior state.
    """

    kind = "archive_copy"

    def __init__(self, tenant_id: str) -> None:
        self.tenant_id = tenant_id

    def validate(self, args: dict) -> dict:
        need = {"archive_id", "target_id", "name", "cut", "cut_at", "closure", "state", "prior_state",
                "may_exist", "claimed", "off_machine"}
        if not need <= set(args) <= need | {"backup_id", "failure", "exit_basis", "attempt", "rotation_due"}:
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
        out = dict(args)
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
        s["time"] = _now().isoformat()
        return Prepared(replayable_state=s, allocated_ids=[backup_id] if new else [],
                        needed_refs=[], preconditions={"prior_state": state["prior_state"]},
                        result_scope=_personal_scope(conn, self.tenant_id))

    def preconditions_hold(self, conn: psycopg.Connection, entry: dict) -> bool:
        try:
            self._check(conn, entry["replayable_state"], entry["preconditions"]["prior_state"])
            return True
        except UpmsError:
            return False

    def _write(self, txn: Txn, s: dict, new: bool) -> None:
        at = _dt.datetime.fromisoformat(s["time"])
        current_at = at if s["state"] == "current" else None
        if new:
            txn.conn.execute(
                "INSERT INTO canonical.backup_inventory (backup_id, tenant_id, commit_position, committed_at,"
                " kind, covered_positions, location, rotation_due, archive_id, target, name, state, closure,"
                " exit_basis, state_at, current_at, cut_at, may_exist, claimed_names, attempt, attempt_at,"
                " failure, off_machine)"
                " VALUES (%s, %s, %s, %s, 'archive', int8range(%s, %s, '[]'), %s, NULL, %s, %s, %s, %s, %s,"
                " %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (s["backup_id"], txn.tenant_id, txn.position, txn.committed_at, s["cut"], s["cut"],
                 s["target_id"], s["archive_id"], s["target_id"], s["name"], s["state"], Jsonb(s["closure"]),
                 s.get("exit_basis"), at, current_at, s["cut_at"], s["may_exist"], Jsonb(s["claimed"]),
                 s.get("attempt"), at if s.get("attempt") else None, s.get("failure"), s["off_machine"]))
        else:
            # An attempt's outcome, once set, is kept through the copy's later lifecycle (F-I5R-04).
            txn.conn.execute(
                "UPDATE canonical.backup_inventory SET state = %s, state_at = %s, commit_position = %s,"
                " committed_at = %s, exit_basis = coalesce(%s, exit_basis), failure = coalesce(%s, failure),"
                " rotation_due = coalesce(%s, rotation_due),"
                " current_at = coalesce(%s, current_at), may_exist = %s, claimed_names = %s,"
                " attempt = coalesce(attempt, %s), attempt_at = coalesce(attempt_at, %s)"
                " WHERE backup_id = %s AND tenant_id = %s",
                (s["state"], at, txn.position, txn.committed_at, s.get("exit_basis"), s.get("failure"), s.get("rotation_due"),
                 current_at, s["may_exist"], Jsonb(s["claimed"]), s.get("attempt"),
                 at if s.get("attempt") else None, s["backup_id"], txn.tenant_id))

    def apply_live(self, txn: Txn, entry: dict) -> dict:
        s, prior = entry["replayable_state"], entry["preconditions"]["prior_state"]
        self._check(txn.conn, s, prior)
        self._write(txn, s, new=prior is None)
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
    def put(self, src: str, name: str) -> None: ...
    def verify(self, name: str, size: int, sha256: str) -> bool: ...
    def move(self, src_name: str, dst_name: str) -> None: ...
    def delete(self, name: str) -> None: ...
    def fetch(self, name: str, dest: str) -> None: ...
    def head(self, name: str, n: int) -> bytes: ...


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


class LocalTarget:
    """A directory (classes ``local`` and ``declared_off_machine``). Every OS error is
    ``archive_failed{target_unavailable}``, except a name that already exists, which is
    ``FileExistsError`` and never deletes anything."""

    remote = False
    can_move = True

    def __init__(self, target_id: str, path: str) -> None:
        self.target_id, self.path = target_id, path
        self.upload_hook = None
        self.storage_dir = os.path.realpath(path)       # where publication consumes local space
        if not os.path.isdir(path):
            raise UpmsError("archive_failed", reason="target_unavailable")

    def head(self, name: str, n: int) -> bytes:
        try:
            with open(os.path.join(self.path, name), "rb") as f:
                return f.read(n)
        except OSError as e:
            raise _unavailable(e) from None

    def names(self) -> list[str]:
        try:
            return sorted(os.listdir(self.path))
        except OSError as e:
            raise _unavailable(e) from None

    def put(self, src: str, name: str) -> None:
        dst = os.path.join(self.path, name)
        require_off_scratch(gateb_entry.scratch_refusal(dst))
        fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)  # never over a name
        try:
            with os.fdopen(fd, "wb") as out, open(src, "rb") as inp:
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
        p = os.path.join(self.path, name)
        try:
            return os.path.getsize(p) == size and _sha256(p) == sha256
        except OSError:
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
        self.locator = locator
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
                               pass_fds=pass_fds)
        except (subprocess.TimeoutExpired, OSError) as e:
            raise _unavailable(e) from None
        if check and p.returncode != 0:
            raise UpmsError("archive_failed", reason="target_unavailable")
        return p

    def _listing(self) -> list[dict]:
        p = self._rc("lsjson", "--files-only", "--hash", "--hash-type", "sha256", self.base, check=False)
        if p.returncode != 0:
            if "directory not found" in p.stderr:
                return []
            raise UpmsError("archive_failed", reason="target_unavailable")
        try:
            return json.loads(p.stdout or "[]")
        except ValueError:
            raise UpmsError("archive_failed", reason="target_unavailable") from None

    def names(self) -> list[str]:
        return sorted(e["Name"] for e in self._listing())

    def put(self, src: str, name: str) -> None:
        if name in self.names():                    # never over a name (F-D442-04)
            raise FileExistsError(name)
        self._rc("copyto", "--ignore-existing", src, f"{self.base}/{name}")

    def verify(self, name: str, size: int, sha256: str) -> bool:
        entries = [e for e in self._listing() if e["Name"] == name]
        if len(entries) != 1 or entries[0].get("Size") != size:
            return False
        offered = entries[0].get("Hashes", {}).get("sha256")
        if offered:
            return offered == sha256
        # No provider hash: hash the copy as it streams back. Nothing is written locally, so the
        # check needs no space on this machine (F-I5U-04).
        return self._stream_sha256(name, size) == sha256

    def _stream_sha256(self, name: str, size: int) -> str | None:
        try:
            p = subprocess.Popen([self.rclone, "--config", self.config, "cat", f"{self.base}/{name}"],
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 env={"PATH": os.environ.get("PATH", ""), "ORT_DISABLE_TELEMETRY": "1"})
        except OSError as e:
            raise _unavailable(e) from None
        # A stalled stream is killed at the transfer timeout and leaves the copy unverified.
        timer = threading.Timer(self.timeout, p.kill)
        timer.start()
        h, n = hashlib.sha256(), 0
        try:
            for chunk in iter(lambda: p.stdout.read(1 << 20), b""):
                h.update(chunk)
                n += len(chunk)
            rc = p.wait()
        finally:
            timer.cancel()
            p.stdout.close()
        return h.hexdigest() if rc == 0 and n == size else None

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


# ==================================================================== the writer

@dataclass
class Outcome:
    target_id: str
    state: str                       # "current" or "failed"
    name: str
    backup_id: str | None = None
    failure: str | None = None
    removed: list[str] = field(default_factory=list)


def _lock_key(tenant_id: str) -> int:
    return (0x5542 << 32) | zlib.crc32(tenant_id.encode("utf-8"))    # "UB": the archive writer


class Writer:
    """The archive writer of ``upmsd`` (§14.5), for one tenant."""

    def __init__(self, *, ops: LoggedOperations, store, kms, log_key: bytes, instance: str,
                 data_dir: str, staging_root: str, pg_bin: str, recovery_principal: str,
                 allocation_bytes: int | None = None,
                 rclone_config: str | None = None, rclone: str = "rclone",
                 prefix_deadline_s: float = archive.PREFIX_DEADLINE_SECONDS, poll_s: float = 0.2,
                 pin_seconds: float = archive.PIN_SECONDS, build_seconds=None, transfer=None, check=None,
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

    # ------------------------------------------------------------ inventory transitions

    def _conn(self) -> psycopg.Connection:
        """A caller-owned committed snapshot for archive reads."""
        from .reads import read_snapshot

        return read_snapshot(self.ops.committer.conninfo)

    def record(self, *, archive_id: str, target_id: str, name: str, cut: int, cut_at: str, closure: dict,
               state: str, prior_state: str | None, may_exist: bool, claimed: list[str], off_machine: bool,
               backup_id: str | None = None, failure: str | None = None, exit_basis: str | None = None,
               attempt: str | None = None, rotation_due: str | None = None) -> str:
        args = {"archive_id": archive_id, "target_id": target_id, "name": name, "cut": cut,
                "cut_at": cut_at, "closure": closure, "state": state, "prior_state": prior_state,
                "may_exist": may_exist, "claimed": claimed, "off_machine": off_machine}
        for k, v in (("backup_id", backup_id), ("failure", failure), ("exit_basis", exit_basis),
                     ("attempt", attempt), ("rotation_due", rotation_due)):
            if v is not None:
                args[k] = v
        with self.record_lock:
            if self.check is not None:
                self.check()
            r = self.ops.run(principal=self.principal, request_id=new_id(), operation="archive_copy", args=args)
        if r.outcome != "committed":
            raise UpmsError("revision_conflict")
        return r.result["backup_id"]

    def copies(self, target_id: str | None = None) -> list[dict]:
        q = ("SELECT backup_id, archive_id, target, name, lower(covered_positions), cut_at, closure, state,"
             " current_at, state_at, may_exist, claimed_names, failure, attempt, off_machine, rotation_due, exit_basis"
             " FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'archive'")
        params: list = [self.tenant_id]
        if target_id is not None:
            q += " AND target = %s"
            params.append(target_id)
        with self._conn() as conn:
            rows = conn.execute(q + " ORDER BY name", params).fetchall()
        return [{"backup_id": r[0], "archive_id": r[1], "target_id": r[2], "name": r[3], "cut": r[4],
                 "cut_at": r[5].astimezone(_dt.timezone.utc).isoformat(), "closure": r[6] or {"closure": "unknown"}, "state": r[7], "current_at": r[8],
                 "state_at": r[9], "may_exist": r[10], "claimed": list(r[11]), "failure": r[12],
                 "attempt": r[13], "off_machine": r[14], "rotation_due": r[15], "exit_basis": r[16]} for r in rows]

    def _transition(self, c: dict, state: str, *, may_exist: bool, claimed: list[str] | None = None,
                    **kw) -> None:
        self.record(archive_id=c["archive_id"], target_id=c["target_id"], name=c["name"], cut=c["cut"],
                    cut_at=c["cut_at"], closure=c["closure"], state=state, prior_state=c["state"],
                    may_exist=may_exist, claimed=c["claimed"] if claimed is None else claimed,
                    off_machine=c["off_machine"], backup_id=c["backup_id"], **kw)
        c["state"] = state
        if claimed is not None:
            c["claimed"] = claimed

    # ------------------------------------------------------------ cleanup of abandoned copies

    @gateb_entry.guarded(data_dir=lambda self, *args, **kwargs: self.admission.data_dir,
                         paths=lambda self, c, target, **kwargs: (
                             self.staging_root, getattr(target, "storage_dir", None)))
    def _remove_claimed(self, c: dict, target: Target, *, reason: str, attempt: str | None,
                        retention="unknown") -> None:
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
            self._transition(c, "failed", may_exist=True, claimed=unproven, failure="ownership_unproven",
                             attempt=attempt)
            return
        if target.remote and claimed:
            self._transition(c, "provider_held", may_exist=True, claimed=[], failure=reason,
                             exit_basis="verified_removal", attempt=attempt, rotation_due=_expiry(retention))
        else:
            self._transition(c, "failed", may_exist=False, claimed=[], failure=reason, attempt=attempt)

    @gateb_entry.guarded(data_dir=lambda self, *args, **kwargs: self.admission.data_dir,
                         paths=lambda self, cfg_target, target: (
                             self.staging_root, getattr(target, "storage_dir", None)))
    def recover(self, cfg_target: dict, target: Target) -> list[str]:
        """Clean up after interrupted or failed publications, then apply the copy policy.

        Runs under the tenant's archive lock, after every target of the run has passed the
        preflight. A copy left ``staged`` or ``verified``, or ``failed`` with *may exist*, has
        its claimed names deleted and the deletion verified (``_remove_claimed``). A deletion
        that cannot be verified leaves the copy *may exist*, to be retried at the next run."""
        tid = cfg_target["target_id"]
        for c in self.copies(tid):
            if c["failure"] == "ownership_unproven":
                continue                    # never deleted automatically; the status lists it
            if c["state"] in STAGING_STATES and not c["may_exist"] and not c["claimed"]:
                # An attempt interrupted between its two records wrote nothing (F-I5W-02).
                self._transition(c, "failed", may_exist=False, failure=c["failure"] or "interrupted",
                                 attempt="failed" if c["attempt"] is None else None)
                continue
            if c["state"] in STAGING_STATES or (c["state"] == "failed" and c["may_exist"]):
                reason = c["failure"] or "interrupted"
                try:
                    self._remove_claimed(c, target, reason=reason,
                                         attempt="failed" if c["attempt"] is None else None,
                                         retention=cfg_target["retention"])
                except UpmsError as e:
                    if e.code != "archive_failed":
                        raise
                    if c["state"] in STAGING_STATES:
                        self._transition(c, "failed", may_exist=True, failure="interrupted",
                                         attempt="failed")
        return self._apply_policy(cfg_target, target)

    def mark_unreachable(self, target_id, listed):
        """An unavailable listing or a missing current name cannot prove removal."""
        for c in self.copies(target_id):
            if c["state"] == "current" and c["name"] not in listed:
                self._transition(c, "unreachable", may_exist=True, failure="target_unavailable")

    def verify_returns(self, target_id, target, listed):
        """Re-admit only previously current copies whose returning bytes authenticate."""
        import tempfile

        candidates = [c for c in self.copies(target_id) if c["state"] == "unreachable"
                      and c["current_at"] is not None and c["may_exist"] and c["name"] in listed]
        if not candidates:
            return
        signing = self.kms.get_secret(archive.SIGNING_SECRET)
        if signing is None:
            return
        gateb_entry.require_off_scratch(self.staging_root)
        os.makedirs(self.staging_root, mode=0o700, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="return-", dir=self.staging_root) as work:
            for c in candidates:
                path = os.path.join(work, c["name"])
                try:
                    target.fetch(c["name"], path)
                    verified = archive.verify_signed_copy(path, archive.signing_public_hex(signing))
                except (OSError, UpmsError):
                    continue
                finally:
                    if os.path.lexists(path):
                        os.unlink(path)
                if verified == c["archive_id"]:
                    self._transition(c, "current", may_exist=True)

    def _apply_policy(self, cfg_target: dict, target: Target) -> list[str]:
        tid = cfg_target["target_id"]
        current = [c for c in self.copies(tid) if c["state"] in ("current", "unreachable")
                   and c["current_at"] is not None]
        current.sort(key=lambda c: (c["current_at"], c["name"]))
        keep = 1 if cfg_target["policy"] == "single" else cfg_target["keep_latest"]
        removed = []
        # A verified current replacement must survive before any earlier copy is removed.
        if len(current) <= keep or any(c["state"] != "current" for c in current[-keep:]):
            return removed
        for c in current[:-keep]:
            self.hook("archive.before_old_delete")
            try:
                target.delete(c["name"])
                if c["name"] in target.names():     # each deletion is verified by listing
                    raise UpmsError("archive_failed", reason="target_unavailable", detail="deletion_unverified")
            except (OSError, UpmsError):
                if c["state"] == "current":
                    self._transition(c, "unreachable", may_exist=True, failure="target_unavailable")
                raise
            basis = "replaced" if cfg_target["policy"] == "single" else "verified_removal"
            if target.remote:
                self._transition(c, "provider_held", may_exist=True, claimed=[], exit_basis=basis,
                                 rotation_due=_expiry(cfg_target["retention"]))
            elif cfg_target["policy"] == "single":
                self._transition(c, "replaced", may_exist=False, claimed=[], exit_basis=basis)
            else:
                self._transition(c, "removed", may_exist=False, claimed=[], exit_basis=basis)
            removed.append(c["name"])
        return removed

    # ------------------------------------------------------------ one publication

    def publish(self, built: archive.Built, cfg_target: dict, target: Target) -> Outcome:
        """Publish one built archive to one target under the archive lock; see the module docstring.

        Each name is **claimed** in the inventory only after it was seen absent, and before
        anything is written under it; a name seen taken is ``name_exists`` and is never claimed
        or deleted (F-I5R-01, F-I5R-03)."""
        tid, name = cfg_target["target_id"], built.name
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
            bid = self.record(**common, state="staged", prior_state=None, may_exist=False, claimed=[])
            self.record(**common, state="failed", prior_state="staged", backup_id=bid, may_exist=False,
                        claimed=[], failure=refused, attempt="failed")
            return Outcome(tid, "failed", name, bid, refused)
        bid = self.record(**common, state="staged", prior_state=None, may_exist=True, claimed=[first])
        c = {**common, "backup_id": bid, "state": "staged", "claimed": [first]}
        try:
            try:
                target.put(built.path, first)
            except FileExistsError:
                # Taken between the listing and the put (only a writer outside UPMS can do that):
                # the claim is withdrawn and nothing is deleted.
                self._transition(c, "failed", may_exist=False, claimed=[], failure="name_exists",
                                 attempt="failed")
                return Outcome(tid, "failed", name, bid, "name_exists")
            self.hook("archive.after_partial")
            if not target.verify(first, built.size, built.sha256):
                return self._abandon(c, target, "verification_failed", cfg_target["retention"])
            if not direct:
                if name in target.names():
                    return self._abandon(c, target, "name_exists", cfg_target["retention"])
                self._transition(c, "verified", may_exist=True, claimed=[first, name])
            else:
                self._transition(c, "verified", may_exist=True)
            self.hook("archive.after_verify")
            if not direct:
                try:
                    target.move(first, name)
                except FileExistsError:
                    self._transition(c, "verified", may_exist=True, claimed=[first])  # the final is not ours
                    return self._abandon(c, target, "name_exists", cfg_target["retention"])
            self.hook("archive.after_move")
            self._transition(c, "current", may_exist=True, claimed=[name], attempt="succeeded")
            self.hook("archive.after_record")
        except UpmsError as e:
            if e.code != "archive_failed":
                raise
            reason = e.fields.get("reason", "target_unavailable")
            if c["state"] in STAGING_STATES:
                return self._abandon(c, target, reason, cfg_target["retention"])
            return Outcome(tid, "failed", name, bid, reason)
        removed = self._apply_policy(cfg_target, target)
        return Outcome(tid, "current", name, bid, removed=removed)

    def _inside_allocation(self, path: str) -> bool:
        data = os.path.realpath(self.admission.data_dir)
        return os.path.commonpath([os.path.realpath(path), data]) == data

    def _on_host_volume(self, path: str) -> bool:
        try:
            return os.stat(path).st_dev == os.stat(self.admission.data_dir).st_dev
        except OSError:
            return True                      # cannot tell: checked as if it shared the volume

    def _abandon(self, c: dict, target: Target, reason: str, retention) -> Outcome:
        try:
            self._remove_claimed(c, target, reason=reason, attempt="failed", retention=retention)
        except UpmsError as e:
            if e.code != "archive_failed":
                raise
            self._transition(c, "failed", may_exist=True, failure=reason, attempt="failed")  # retried later
        return Outcome(c["target_id"], "failed", c["name"], c["backup_id"], reason)

    # ------------------------------------------------------------ one run

    def _clear_staging(self) -> None:
        """Remove what a crashed build left in staging (encrypted keys, dumps, ciphertext payloads),
        then the staging records of the tenant's earlier runs (reading I-68). Only one writer runs
        per tenant (the run lock), so every such record is a crashed run's. A directory counts as
        gone only when the file system confirms it absent; a failure to inspect it refuses.

        Each record names its own directory, and is deleted only once that directory is gone, so a
        run under another staging root still removes, or keeps holding, an earlier run's staging
        (F-I7R-01). A record whose directory lies outside this instance's data directory, or is not
        named by its archive, is never removed from here: it is kept, still holding its versions,
        and the run refuses."""
        def refuse():
            raise UpmsError("archive_failed", reason="incomplete", detail="staging_not_cleared")

        os.makedirs(self.staging_root, mode=0o700, exist_ok=True)
        root = os.lstat(self.staging_root)
        if not stat.S_ISDIR(root.st_mode) or root.st_uid != os.getuid() or (root.st_mode & 0o077):
            refuse()
        for n in os.listdir(self.staging_root):
            p = os.path.join(self.staging_root, n)
            if os.path.isdir(p) and archive._ARCHIVE_ID.fullmatch(n):
                shutil.rmtree(p, ignore_errors=True)
                if _staging_state(p) is not None:
                    refuse()
        data = os.path.realpath(self.admission.data_dir)
        with psycopg.connect(self.ops.committer.conninfo, autocommit=True) as c:
            rows = c.execute("SELECT archive_id, staging_dir FROM upms_meta.archive_staging"
                             " WHERE tenant_id = %s", (self.tenant_id,)).fetchall()
        for aid, path in rows:
            st = _staging_state(path)              # refuses unless present or confirmed absent
            if st is not None:
                if (os.path.basename(path) != aid or stat.S_ISLNK(st.st_mode)
                        or os.path.commonpath([os.path.realpath(path), data]) != data):
                    refuse()
                shutil.rmtree(path, ignore_errors=True)
                if _staging_state(path) is not None:
                    refuse()
            self._staging("DELETE FROM upms_meta.archive_staging WHERE archive_id = %s", (aid,))

    def _staging(self, sql: str, params: tuple) -> None:
        with psycopg.connect(self.ops.committer.conninfo, autocommit=True) as c:
            c.execute(sql, params)

    def _failed_attempt(self, targets_: list[dict], *, archive_id: str, name: str, reason: str,
                        cut: int = 0, cut_at: str | None = None, closure: dict | None = None) -> None:
        cut_at = cut_at or _now().isoformat()
        for t in targets_:
            common = dict(archive_id=archive_id, target_id=t["target_id"], name=name, cut=cut, cut_at=cut_at,
                          closure=closure or {"closure": "unknown"}, off_machine=False)
            bid = self.record(**common, state="staged", prior_state=None, may_exist=False, claimed=[])
            self.record(**common, state="failed", prior_state="staged", backup_id=bid, may_exist=False,
                        claimed=[], failure=reason, attempt="failed")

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
        """Before the build and any cleanup: refuse each due target that cannot be cleaned up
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
                tgt.storage_dir = storage_dir(t, dump)
                tgt.local_path = _local_path(t, dump)
                tgt.off_machine = away
                foreign = [n for n in tgt.names()
                           if not (own.fullmatch(n) or disable_marker.name_matches(n, self.instance))]
                if foreign:
                    out.append((t, None, "target_not_exclusive"))
                    continue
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
    def run(self, *, targets: list[str] | None = None) -> list[Outcome]:
        """``upms backup run [--target ⟨t⟩]``: build one archive and publish it to every due target,
        under the tenant's archive lock.

        The lock that excludes another writer is an exclusive ``flock`` on a file in the data
        directory, held by this process for the whole run: it ends only when the run returns or
        the process dies, so while this process lives a successor cannot start cleanup
        (F-I5U-02). It does not outlive the process: an rclone child of a killed writer can still
        complete a transfer after a successor has recovered the copy (F-I5V-03; process kills
        are not claimed). The PostgreSQL advisory lock is also taken; on its own it would end
        with its session, which can be lost while the run goes on."""
        with self.locked() as lock_fd:
            return self._run(targets, lock_fd)

    @contextmanager
    def locked(self):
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
            with psycopg.connect(self.ops.committer.conninfo, autocommit=True) as lock:
                lock.execute("SELECT pg_advisory_lock(%s)", (_lock_key(self.tenant_id),))
                try:
                    yield held.fileno()
                finally:
                    try:
                        lock.execute("SELECT pg_advisory_unlock(%s)", (_lock_key(self.tenant_id),))
                    except psycopg.Error:
                        pass                      # a lost session has released it already

    def _run(self, targets: list[str] | None, lock_fd) -> list[Outcome]:
        """In order: the **preflight** (nothing changes); the **build**, admitted against the
        reserve before it starts and checked before each write; then, per usable target,
        **cleanup** (recovery of interrupted copies and the copy policy) and **publication**. A
        build refused at the reserve, before or during staging, has changed no record and no
        target (SC-I5S-01, D4 §14.5 "Staging"). Cleanup waits for a build that succeeds."""
        with self._conn() as conn:
            cfg = current_config(conn, self.tenant_id)
        if cfg is None or not cfg["targets"]:
            raise UpmsError("plan_invalid", reason="archives_not_enabled")
        due = [t for t in cfg["targets"] if targets is None or t["target_id"] in targets]
        if not due or (targets is not None and {t["target_id"] for t in due} != set(targets)):
            raise UpmsError("plan_invalid", reason="backup_target")
        with self.record_lock:
            if self.check is not None:
                self.check()
            archive_id, created = archive.new_archive_id(), _now()
            self.active_run = (archive_id, created, archive.archive_name(self.instance, created, archive_id), due)
        with self.transfer_session(lock_fd, cfg["targets"]) as config:
            return self._run_with(cfg, due, config)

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
        self._clear_staging()
        if all(why in gateb_entry.SCRATCH_REFUSALS for _, _, why in checked):
            # No target may receive the archive, so none is built.
            archive_id, _, name, _ = self.active_run
            for t, _, why in checked:
                self._failed_attempt([t], archive_id=archive_id, name=name, reason=why)
            return [Outcome(t["target_id"], "failed", name, None, why) for t, _, why in checked]
        with self._conn() as conn:
            estimate = archive.staging_estimate(conn, self.tenant_id, os.path.getsize(self.ops.log.local.path))
        self.admission.require(estimate)
        archive_id, created, name, _ = self.active_run
        # Recorded before anything is staged and removed only once staging is gone: a staged or
        # publishing archive holds the scope-key versions it may contain (reading I-68).
        staged = os.path.join(os.path.realpath(self.staging_root), archive_id)
        self._staging("INSERT INTO upms_meta.archive_staging (archive_id, tenant_id, staging_dir)"
                      " VALUES (%s, %s, %s)", (archive_id, self.tenant_id, staged))
        try:
            return self._build_and_publish(cfg, checked, archive_id, created, name)
        finally:
            # Deleted only once the staging is confirmed gone; a failure to inspect it keeps the
            # record, for the next run to clear (F-I7S-01).
            try:
                gone = _staging_state(staged) is None
            except UpmsError:
                gone = False
            if gone:
                self._staging("DELETE FROM upms_meta.archive_staging WHERE archive_id = %s", (archive_id,))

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
                pin_seconds=self.pin_seconds, build_seconds=self.build_seconds)
        except UpmsError as e:
            if e.code != "archive_failed" or e.fields.get("reason") == "disk_reserve":
                raise                      # at the reserve the attempt records nothing (§14.5)
            self._failed_attempt([t for t, _, _ in checked], archive_id=archive_id, name=name,
                                 reason=e.fields.get("reason", "incomplete"))
            raise
        except (OSError, crypto.KmsUnavailable) as e:
            # A key-store or file-system error is a failed attempt too (I-24).
            self._failed_attempt([t for t, _, _ in checked], archive_id=archive_id, name=name,
                                 reason="incomplete")
            raise UpmsError("archive_failed", reason="incomplete", detail=type(e).__name__) from None
        self._staging("UPDATE upms_meta.archive_staging SET cut = %s WHERE archive_id = %s",
                      (built.cut, archive_id))
        try:
            out = []
            for t, tgt, why in checked:
                if tgt is not None and tgt.local_path is not None:
                    # A link on its path may have been re-pointed during the build.
                    why = gateb_entry.scratch_refusal(tgt.local_path)
                    tgt = None if why is not None else tgt
                if tgt is not None:
                    try:
                        self.recover(t, tgt)
                    except UpmsError as e:
                        if e.code != "archive_failed":
                            raise
                        tgt, why = None, "target_unavailable"
                if tgt is None:
                    self._failed_attempt([t], archive_id=archive_id, name=name, reason=why,
                                         cut=built.cut, cut_at=built.cut_at.isoformat(), closure=built.closure)
                    out.append(Outcome(t["target_id"], "failed", name, None, why))
                    continue
                out.append(self.publish(built, t, tgt))
            return out
        finally:
            shutil.rmtree(os.path.dirname(built.path), ignore_errors=True)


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
        local = os.path.join(workdir, f"candidate-{i}.upmsarc")
        try:
            target.fetch(n, local)
            v = archive.validate(local, kit, os.path.join(workdir, f"candidate-{i}"), pg_bin=pg_bin)
            key = (v.manifest["cut"], _dt.datetime.fromisoformat(v.manifest["created_at"]))
        except UpmsError as e:
            seen.append(Discovered(n, None, e.code))
            continue
        except (OSError, ValueError):
            seen.append(Discovered(n, None, "archive_failed"))
            continue
        finally:
            if os.path.exists(local):
                os.unlink(local)
        d = Discovered(n, v, None)
        seen.append(d)
        if best is None or key > best_key:
            best, best_key = d, key
    return best, seen


# ==================================================================== protection statement (§14.5)

def effective_mode(cfg: dict | None) -> str:
    if cfg is None:
        return "none"
    if cfg["replica_enabled"]:
        return "replica"
    return "archive" if cfg["targets"] else "none"


def _period(schedule: dict) -> _dt.timedelta:
    return _dt.timedelta(days=1)            # every schedule in this slice is daily


def protection(conn: psycopg.Connection, tenant_id: str, now: _dt.datetime | None = None,
               *, replica_synchronized: bool = False, replica_core: str | None = None) -> dict:
    """What ``upms status`` and ``upms backup status`` show (core 6.29 §12.7; D4 §14.5).

    Present protection comes only from **surviving** copies, those now ``current``; history
    (``last_verified_success``) is shown but never counted. An archive's loss boundary and age
    are its cut time, not its publication time. Every archive projection carries its closure.
    A copy counts as verified off-machine only if it was recorded so when it was staged: its
    target then resolved to a provider backend (``off_machine``, F-I5U-03). What a remote name
    means now never moves an existing copy (F-I5V-02)."""
    now = now or _now()
    cfg = current_config(conn, tenant_id)
    configured_replica = bool(cfg and cfg["replica_enabled"])
    synchronized = configured_replica and replica_synchronized
    mode = effective_mode(cfg)
    targets_out = []
    newest: dict[str, dict | None] = {"remote": None, "declared_off_machine": None}
    any_failed_last = False
    # A target identity bound to more than one class or locator in any revision cannot vouch for
    # its copies' records: none of its copies counts (F-I5S-02).
    bindings: dict[str, set] = {}
    for (old,) in conn.execute("SELECT targets FROM canonical.backup_config WHERE tenant_id = %s",
                               (tenant_id,)).fetchall():
        for o in old:
            bindings.setdefault(o["target_id"], set()).add(_binding(o))
    for t in (cfg or {}).get("targets", []):
        rows = conn.execute(
            "SELECT name, lower(covered_positions), state, current_at, state_at, closure, failure, cut_at,"
            " attempt, attempt_at, claimed_names, off_machine"
            " FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'archive' AND target = %s",
            (tenant_id, t["target_id"])).fetchall()

        def arch(r) -> dict:
            return {"name": r[0], "cut": r[1], "cut_at": r[7].astimezone(_dt.timezone.utc).isoformat(),
                    "closure": r[5] or {"closure": "unknown"}, "state": r[2]}
        successes = [r for r in rows if r[3] is not None]
        last_success = max(successes, key=lambda r: r[3], default=None)
        # An attempt's outcome is recorded when it concludes and kept whatever happens to the copy
        # later, so a failed attempt whose bytes became provider-held still counts (F-I5R-04).
        attempts = [r for r in rows if r[8] is not None]
        last_attempt = max(attempts, key=lambda r: r[9], default=None)
        last_outcome = last_attempt[8] if last_attempt is not None else None
        any_failed_last |= last_outcome == "failed"
        rebound = len(bindings.get(t["target_id"], set())) > 1
        current = [] if rebound else sorted((r for r in rows if r[2] == "current"), key=lambda r: r[7])
        away = [r for r in current if t["class"] == "remote" and r[11]]
        entry = {
            "target_id": t["target_id"], "class": t["class"], "policy": t["policy"],
            "configured": True, "effective": bool(current),     # a surviving copy, now
            "rebound": rebound,
            "verified_off_machine": bool(away),     # a surviving copy recorded off-machine
            "declared": t["class"] == "declared_off_machine",
            "last_verified_success": None if last_success is None else
                {**arch(last_success), "time": last_success[3].astimezone(_dt.timezone.utc).isoformat(), "state_now": last_success[2]},
            "last_attempt": None if last_attempt is None else
                {"time": last_attempt[9].astimezone(_dt.timezone.utc).isoformat(), "outcome": last_outcome,
                 "failure": last_attempt[6] if last_outcome == "failed" else None},
            "current": [arch(r) for r in current],
            # Names cleanup kept because their bytes could not be shown to be this archive's (F-I5S-01).
            "unproven_remnants": sorted(n for r in rows if r[6] == "ownership_unproven" and r[2] == "failed"
                                        for n in r[10]),
            "period_hours": int(_period(t.get("schedule", DEFAULT_SCHEDULE)).total_seconds() // 3600),
        }
        targets_out.append(entry)
        # A copy on this machine counts in neither bucket: it dies with the machine.
        bucket, held = (("remote", away) if away else
                        ("declared_off_machine", current) if t["class"] == "declared_off_machine" else (None, []))
        if bucket is not None and held:
            cand = {**arch(held[-1]), "target_id": t["target_id"], "_at": held[-1][7],
                    "_period": _period(t.get("schedule", DEFAULT_SCHEDULE))}
            if newest[bucket] is None or cand["_at"] > newest[bucket]["_at"]:
                newest[bucket] = cand
    off = newest["remote"]
    warnings = []
    if not synchronized:
        if off is None:
            warnings.append("no_verified_off_machine_copy")
        elif now - off["_at"] > 2 * off["_period"]:
            warnings.append("newest_off_machine_copy_too_old")
        if any_failed_last:
            warnings.append("last_attempt_failed")
    public = lambda d: None if d is None else {k: v for k, v in d.items() if not k.startswith("_")}
    lines = {"no_verified_off_machine_copy": "no verified off-machine copy",
             "newest_off_machine_copy_too_old": "newest off-machine copy is old",
             "last_attempt_failed": "last archive attempt failed"}
    return {"mode": mode, "configured_replica": configured_replica,
            "replica_synchronized": synchronized, "targets": targets_out,
            **({"replica_core": replica_core} if replica_core is not None else {}),
            # Kept remnants of targets no longer configured stay in the inventory and are listed
            # here, so leaving the configuration does not hide them (F-I5T-07).
            "unconfigured_unproven_remnants": [
                {"target_id": r[0], "name": n} for r in conn.execute(
                    "SELECT target, claimed_names FROM canonical.backup_inventory WHERE tenant_id = %s"
                    " AND kind = 'archive' AND state = 'failed' AND failure = 'ownership_unproven'"
                    " AND NOT (target = ANY(%s)) ORDER BY target, name",
                    (tenant_id, [t["target_id"] for t in (cfg or {}).get("targets", [])])).fetchall()
                for n in r[1]],
            "newest_verified_off_machine": public(off),
            "newest_declared_off_machine": public(newest["declared_off_machine"]),
            "warnings": warnings,
            "l0_line": None if not warnings else
                f"Backup: {'; '.join(lines[w] for w in warnings)}; see upms backup status",
            "would_lose": _would_lose(synchronized, public(off), public(newest["declared_off_machine"]))}


def _would_lose(replica_synchronized: bool, off: dict | None, declared: dict | None) -> dict:
    """Core 6.29 §12.7's row for this configuration."""
    if replica_synchronized:
        return {"row": "replica", "text": "nothing acknowledged"}
    if off is not None:
        q = "" if off["closure"]["closure"] == "closed" else \
            f" (archive closure {off['closure']['closure']}: some operations' outcomes are not established)"
        return {"row": "verified_off_machine",
                "text": f"everything committed after {off['cut_at']} (cut {off['cut']}), including deletions,"
                        f" restrictive controls and objections{q}",
                "closure": off["closure"]}
    if declared is not None:
        return {"row": "declared_only", "text": "unknown to UPMS; shown as declared",
                "closure": declared["closure"]}
    return {"row": "none", "text": "everything"}
