"""Optional backup: configuration, targets, publication, inventory and the protection statement.

D4 0.48 §14.5 (core 6.29 §12.7; D-163, D-164). The archive itself is built and
validated by ``archive``.

**Configuration** is a ``backup_config`` revision, committed log-first
(``BackupConfig``): the replica switch, the archive targets and the two public
keys. Only the tenant's human owner may change it. ``enable_archives`` generates
the recovery kit, keeps the signing private key in the key store, commits the
public halves and returns the kit for the owner to keep; the recovery private
key is never written anywhere by UPMS.

**Inventory.** Every write, verification, replacement, removal and failure of a
copy is an ``archive_copy`` operation entry of the recovery log and a
``backup_inventory`` row, committed log-first (``ArchiveCopy``) by the
``recovery`` service principal. A transition states the copy's prior state as
its precondition, so a stale transition is voided, never applied twice.

**Publication** (``publish``), per target, never writing over or renaming onto
an existing name (F-D442-04):

1. record the copy ``staged``; write ``⟨name⟩.partial``;
2. verify it (local: ``fsync``, read back, size and SHA-256; remote: the
   provider's SHA-256 when offered, else download and hash); a copy that fails
   is removed and recorded ``failed``, never ``current``;
3. move it to ``⟨name⟩`` (local: a hard link, which fails if the name exists,
   then unlink the partial and ``fsync`` the directory; remote: a server-side
   move after checking the name is free). A target that cannot move receives
   the upload straight under ``⟨name⟩``;
4. record it ``current`` (and ``verified``) durably; only then apply the copy
   policy: ``single`` deletes every earlier current copy, ``dated`` the oldest
   beyond ``keep_latest``. Each deletion is verified by listing, and only then
   recorded: ``replaced`` or ``removed`` on a local target, ``provider_held`` on a
   remote one (retention is the provider's, §12.6).

``recover`` runs before every publication on a target: a copy left ``staged`` or
``verified`` by an interrupted run is removed (its partial and any unrecorded
final name) and recorded ``failed{interrupted}``, and copies the policy still
owes a deletion are deleted. So after a crash at any point, the newest
recorded ``current`` copy is still there.

**Protection statement** (``protection``): the effective mode, per target its
class, last verified success and last attempt, the newest verified off-machine
archive, and core §12.7's three warnings, with the one-line L0 form.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from typing import Callable, Protocol

import psycopg
from psycopg.types.json import Jsonb

from . import archive
from .committer import Txn
from .errors import UpmsError
from .ids import is_id, new_id
from .logged import LoggedOperations, Prepared

CLASSES = ("local", "declared_off_machine", "remote")
POLICIES = ("single", "dated")
DEFAULT_KEEP_LATEST = 3                     # §22
DEFAULT_SCHEDULE = {"daily_at": "03:00"}    # §22
LIVE_STATES = ("current",)
STAGING_STATES = ("staged", "verified")
# Allowed transitions of a copy's state (§14.5 inventory).
TRANSITIONS = {
    None: {"staged"},
    "staged": {"verified", "failed", "current"},
    "verified": {"current", "failed"},
    "current": {"replaced", "removed", "provider_held", "unreachable"},
    "unreachable": {"current", "replaced", "removed", "provider_held"},
    "provider_held": {"expired_by_provider_policy", "attested_destroyed"},
}
HARD_DELETE = {"drive": ["--drive-use-trash=false"], "onedrive": ["--onedrive-hard-delete"],
               "mega": ["--mega-hard-delete"], "local": []}
_TIME = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _now() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


# ==================================================================== configuration (§5.2, §14.5)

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
                                       and isinstance(retention["seconds"], int) and retention["seconds"] >= 0):
        raise UpmsError("plan_invalid", reason="retention")
    loc = t["locator"]
    if t["class"] in ("local", "declared_off_machine"):
        if not (isinstance(loc, dict) and set(loc) == {"path"} and isinstance(loc["path"], str)
                and os.path.isabs(loc["path"])):
            raise UpmsError("plan_invalid", reason="locator")
    else:
        # A remote is named, never credentialed: the rclone remote, a path, its backend type,
        # and whether it can move server-side. The token stays in upms-backup's file (§3.2).
        if not (isinstance(loc, dict) and {"remote", "path", "backend"} <= set(loc) <= {"remote", "path", "backend", "can_move"}
                and isinstance(loc["remote"], str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", loc["remote"])
                and isinstance(loc["path"], str) and ".." not in loc["path"].split("/")
                and loc["backend"] in HARD_DELETE and isinstance(loc.get("can_move", True), bool)):
            raise UpmsError("plan_invalid", reason="locator")
    return {"target_id": t["target_id"], "class": t["class"], "policy": t["policy"],
            "keep_latest": keep, "schedule": schedule, "retention": retention, "locator": loc}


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
    human owner may commit it; re-authenticated direct entry (reading R-25) is
    checked by the command line, which is not built yet.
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
        if args["replica_enabled"]:
            # The online replica (data replica, off-site log copy, KMS member) is not built in
            # this increment; accepting the switch would state a protection nothing provides.
            raise UpmsError("plan_invalid", reason="replica_not_built")
        targets = [_check_target(t) for t in args["targets"]]
        if len({t["target_id"] for t in targets}) != len(targets):
            raise UpmsError("plan_invalid", reason="backup_target")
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

class ArchiveCopy:
    """One transition of one archive copy (§14.1 ``archive_copy``) as a log-first operation.

    Arguments: ``backup_id`` (absent for a new copy), ``archive_id``, ``target_id``,
    ``name``, ``cut``, ``closure``, ``state``, ``prior_state``, and optionally
    ``failure`` (a reason class) and ``exit_basis``. Only the ``recovery`` service
    principal writes it. The precondition is the copy's prior state.
    """

    kind = "archive_copy"

    def __init__(self, tenant_id: str) -> None:
        self.tenant_id = tenant_id

    def validate(self, args: dict) -> dict:
        need = {"archive_id", "target_id", "name", "cut", "closure", "state", "prior_state"}
        if not need <= set(args) <= need | {"backup_id", "failure", "exit_basis"}:
            raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        if args["state"] not in TRANSITIONS.get(args["prior_state"], set()) \
                or (args["prior_state"] is None) != ("backup_id" not in args) \
                or not archive._ARCHIVE_ID.fullmatch(str(args["archive_id"])) \
                or not is_id(args["target_id"]) or not isinstance(args["cut"], int) \
                or not (archive.NAME.fullmatch(args["name"])) \
                or not isinstance(args["closure"], dict) \
                or args["closure"].get("closure") not in ("closed", "undecided", "unknown"):
            raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        if args.get("failure") is not None and not re.fullmatch(r"[a-z_]{1,40}", args["failure"]):
            raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        if "backup_id" in args and not is_id(args["backup_id"]):
            raise UpmsError("plan_invalid", reason="archive_copy_arguments")
        return dict(args)

    def authorize(self, conn: psycopg.Connection, principal: str, state: dict) -> None:
        row = conn.execute("SELECT 1 FROM canonical.principal WHERE principal_id = %s AND tenant_id = %s"
                           " AND principal_kind = 'service' AND service_name = 'recovery'",
                           (principal, self.tenant_id)).fetchone()
        if row is None:
            raise UpmsError("forbidden")

    def _state(self, conn, backup_id: str | None) -> str | None:
        if backup_id is None:
            return None
        row = conn.execute("SELECT state FROM canonical.backup_inventory WHERE backup_id = %s"
                           " AND tenant_id = %s", (backup_id, self.tenant_id)).fetchone()
        return row[0] if row else "absent"

    def prepare(self, conn: psycopg.Connection, principal: str, state: dict) -> Prepared:
        if self._state(conn, state.get("backup_id")) != state["prior_state"]:
            raise UpmsError("revision_conflict")
        backup_id = state.get("backup_id") or new_id()
        s = {k: v for k, v in state.items() if k != "prior_state"}
        s["backup_id"] = backup_id
        s["time"] = _now().isoformat()
        return Prepared(replayable_state=s, allocated_ids=[backup_id] if "backup_id" not in state else [],
                        needed_refs=[], preconditions={"prior_state": state["prior_state"]},
                        result_scope=_personal_scope(conn, self.tenant_id))

    def preconditions_hold(self, conn: psycopg.Connection, entry: dict) -> bool:
        return self._state(conn, entry["replayable_state"]["backup_id"] if entry["preconditions"]["prior_state"]
                           else None) == entry["preconditions"]["prior_state"]

    def _write(self, txn: Txn, s: dict, new: bool) -> None:
        at = _dt.datetime.fromisoformat(s["time"])
        current_at = at if s["state"] == "current" else None
        if new:
            txn.conn.execute(
                "INSERT INTO canonical.backup_inventory (backup_id, tenant_id, commit_position, committed_at,"
                " kind, covered_positions, location, rotation_due, archive_id, target, name, state, closure,"
                " exit_basis, state_at, current_at, failure)"
                " VALUES (%s, %s, %s, %s, 'archive', int8range(%s, %s, '[]'), %s, NULL, %s, %s, %s, %s, %s,"
                " %s, %s, %s, %s)",
                (s["backup_id"], txn.tenant_id, txn.position, txn.committed_at, s["cut"], s["cut"],
                 s["target_id"], s["archive_id"], s["target_id"], s["name"], s["state"], Jsonb(s["closure"]),
                 s.get("exit_basis"), at, current_at, s.get("failure")))
        else:
            # Closure is kept until evidence establishes a stronger value (F-D445-01).
            txn.conn.execute(
                "UPDATE canonical.backup_inventory SET state = %s, state_at = %s, commit_position = %s,"
                " committed_at = %s, exit_basis = coalesce(%s, exit_basis), failure = %s,"
                " current_at = coalesce(%s, current_at) WHERE backup_id = %s AND tenant_id = %s",
                (s["state"], at, txn.position, txn.committed_at, s.get("exit_basis"), s.get("failure"),
                 current_at, s["backup_id"], txn.tenant_id))

    def apply_live(self, txn: Txn, entry: dict) -> dict:
        s, prior = entry["replayable_state"], entry["preconditions"]["prior_state"]
        if self._state(txn.conn, s["backup_id"] if prior else None) != prior:
            raise UpmsError("revision_conflict")
        self._write(txn, s, new=prior is None)
        return {"backup_id": s["backup_id"], "state": s["state"]}

    def apply_decided(self, txn: Txn, entry: dict) -> None:
        s = entry["replayable_state"]
        exists = self._state(txn.conn, s["backup_id"]) != "absent"
        self._write(txn, s, new=not exists)


def handlers(tenant_id: str) -> dict:
    return {"backup_config": BackupConfig(tenant_id), "archive_copy": ArchiveCopy(tenant_id)}


# ==================================================================== enabling archives (§15)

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


def enable_archives(ops: LoggedOperations, kms, *, owner: str, instance: str, targets: list[dict],
                    replica_enabled: bool = False) -> archive.Kit:
    """Generate the kit, keep the signing key in the key store, commit the configuration, and
    return the kit to be shown to the owner once. The recovery private key is not stored."""
    existing = kms.get_secret(archive.SIGNING_SECRET)
    kit, signing_private = archive.generate_kit(instance)
    if existing is not None:
        # The signing key outlives recovery-key changes, so earlier kits keep verifying (§15).
        signing_private = existing
        kit = archive.Kit(instance, kit.recovery_identity, archive.signing_public_hex(existing))
    else:
        kms.put_secret(archive.SIGNING_SECRET, signing_private)
    r = set_config(ops, owner=owner, replica_enabled=replica_enabled, targets=targets,
                   recovery_public_key=kit.recovery_recipient, signing_public_key=kit.signing_public_key)
    if r.outcome != "committed":
        raise UpmsError(r.result["error"], **{k: v for k, v in r.result.items() if k != "error"})
    return kit


def new_recovery_key(ops: LoggedOperations, kms, *, owner: str, instance: str) -> archive.Kit:
    """A new recovery key pair for later archives; earlier archives keep their key (§15)."""
    cfg = current_config(ops.committer._connection(), ops.committer.tenant_id)
    if cfg is None or not cfg["targets"]:
        raise UpmsError("plan_invalid", reason="archives_not_enabled")
    return enable_archives(ops, kms, owner=owner, instance=instance, targets=cfg["targets"],
                           replica_enabled=cfg["replica_enabled"])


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


class LocalTarget:
    """A directory (classes ``local`` and ``declared_off_machine``)."""

    remote = False
    can_move = True

    def __init__(self, target_id: str, path: str) -> None:
        self.target_id, self.path = target_id, path
        if not os.path.isdir(path):
            raise UpmsError("archive_failed", reason="target_unavailable")

    def names(self) -> list[str]:
        try:
            return sorted(os.listdir(self.path))
        except OSError:
            raise UpmsError("archive_failed", reason="target_unavailable") from None

    def put(self, src: str, name: str) -> None:
        dst = os.path.join(self.path, name)
        fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)  # never over a name
        with os.fdopen(fd, "wb") as out, open(src, "rb") as inp:
            shutil.copyfileobj(inp, out, 1 << 20)
            out.flush()
            os.fsync(out.fileno())
        _fsync_dir(self.path)

    def verify(self, name: str, size: int, sha256: str) -> bool:
        p = os.path.join(self.path, name)
        try:
            return os.path.getsize(p) == size and _sha256(p) == sha256
        except OSError:
            return False

    def move(self, src_name: str, dst_name: str) -> None:
        # A hard link fails if the new name exists, so nothing is renamed onto a name (F-D442-04).
        os.link(os.path.join(self.path, src_name), os.path.join(self.path, dst_name))
        os.unlink(os.path.join(self.path, src_name))
        _fsync_dir(self.path)

    def delete(self, name: str) -> None:
        try:
            os.unlink(os.path.join(self.path, name))
        except FileNotFoundError:
            pass
        _fsync_dir(self.path)

    def fetch(self, name: str, dest: str) -> None:
        shutil.copyfile(os.path.join(self.path, name), dest)


class RcloneTarget:
    """A storage remote reached through rclone (class ``remote``).

    ``config`` is the rclone configuration file in ``upms-backup``'s private
    directory (mode 0600); it is passed with ``--config`` and never copied.
    """

    remote = True

    def __init__(self, target_id: str, locator: dict, config: str, rclone: str = "rclone",
                 timeout: float = 3600) -> None:
        self.target_id = target_id
        self.base = f"{locator['remote']}:{locator['path'].rstrip('/')}"
        self.backend = locator["backend"]
        self.can_move = locator.get("can_move", True)
        self.config, self.rclone, self.timeout = config, rclone, timeout

    def _rc(self, *args: str, check: bool = True) -> subprocess.CompletedProcess:
        try:
            p = subprocess.run([self.rclone, "--config", self.config, *args], capture_output=True,
                               text=True, timeout=self.timeout, env={"PATH": os.environ.get("PATH", "")})
        except (subprocess.TimeoutExpired, OSError):
            raise UpmsError("archive_failed", reason="target_unavailable") from None
        if check and p.returncode != 0:
            raise UpmsError("archive_failed", reason="target_unavailable")
        return p

    def _listing(self) -> list[dict]:
        p = self._rc("lsjson", "--files-only", "--hash", "--hash-type", "sha256", self.base, check=False)
        if p.returncode != 0:
            if "directory not found" in p.stderr:
                return []
            raise UpmsError("archive_failed", reason="target_unavailable")
        return json.loads(p.stdout or "[]")

    def names(self) -> list[str]:
        return sorted(e["Name"] for e in self._listing())

    def put(self, src: str, name: str) -> None:
        if name in self.names():                    # never over a name (F-D442-04)
            raise UpmsError("archive_failed", reason="target_unavailable", detail="name_exists")
        self._rc("copyto", src, f"{self.base}/{name}")

    def verify(self, name: str, size: int, sha256: str) -> bool:
        entry = next((e for e in self._listing() if e["Name"] == name), None)
        if entry is None or entry.get("Size") != size:
            return False
        offered = entry.get("Hashes", {}).get("sha256")
        if offered:
            return offered == sha256
        with tempfile.TemporaryDirectory() as d:     # no matching provider hash: download and hash
            dest = os.path.join(d, "copy")
            self.fetch(name, dest)
            return _sha256(dest) == sha256

    def move(self, src_name: str, dst_name: str) -> None:
        if dst_name in self.names():
            raise UpmsError("archive_failed", reason="target_unavailable", detail="name_exists")
        self._rc("moveto", f"{self.base}/{src_name}", f"{self.base}/{dst_name}")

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


class Writer:
    """The archive writer of ``upmsd`` (§14.5), for one tenant."""

    def __init__(self, *, ops: LoggedOperations, store, kms, log_key: bytes, instance: str,
                 staging_root: str, pg_bin: str, recovery_principal: str,
                 rclone_config: str | None = None, rclone: str = "rclone", reserve_bytes: int = 0,
                 prefix_deadline_s: float = archive.PREFIX_DEADLINE_SECONDS, poll_s: float = 0.2,
                 hook: Callable[[str], None] = lambda point: None) -> None:
        self.ops, self.store, self.kms, self.log_key = ops, store, kms, log_key
        self.instance, self.staging_root, self.pg_bin = instance, staging_root, pg_bin
        self.principal = recovery_principal
        self.rclone_config, self.rclone = rclone_config, rclone
        self.reserve_bytes, self.prefix_deadline_s, self.poll_s = reserve_bytes, prefix_deadline_s, poll_s
        self.hook = hook
        self.tenant_id = ops.committer.tenant_id

    # ------------------------------------------------------------ inventory transitions

    def _conn(self) -> psycopg.Connection:
        return self.ops.committer._connection()

    def record(self, *, archive_id: str, target_id: str, name: str, cut: int, closure: dict,
               state: str, prior_state: str | None, backup_id: str | None = None,
               failure: str | None = None, exit_basis: str | None = None) -> str:
        args = {"archive_id": archive_id, "target_id": target_id, "name": name, "cut": cut,
                "closure": closure, "state": state, "prior_state": prior_state}
        if backup_id is not None:
            args["backup_id"] = backup_id
        if failure is not None:
            args["failure"] = failure
        if exit_basis is not None:
            args["exit_basis"] = exit_basis
        r = self.ops.run(principal=self.principal, request_id=new_id(), operation="archive_copy", args=args)
        if r.outcome != "committed":
            raise UpmsError("revision_conflict")
        return r.result["backup_id"]

    def copies(self, target_id: str) -> list[dict]:
        rows = self._conn().execute(
            "SELECT backup_id, archive_id, name, lower(covered_positions), closure, state, current_at, state_at"
            " FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'archive' AND target = %s"
            " ORDER BY name", (self.tenant_id, target_id)).fetchall()
        return [{"backup_id": r[0], "archive_id": r[1], "name": r[2], "cut": r[3], "closure": r[4],
                 "state": r[5], "current_at": r[6], "state_at": r[7]} for r in rows]

    def _transition(self, c: dict, state: str, **kw) -> None:
        self.record(archive_id=c["archive_id"], target_id=c["_target"], name=c["name"], cut=c["cut"],
                    closure=c["closure"], state=state, prior_state=c["state"], backup_id=c["backup_id"], **kw)

    # ------------------------------------------------------------ recovery and policy

    def recover(self, cfg_target: dict, target: Target) -> list[str]:
        """Clean up after an interrupted publication and apply the copy policy; returns removed names."""
        tid = cfg_target["target_id"]
        for c in self.copies(tid):
            c["_target"] = tid
            if c["state"] in STAGING_STATES:
                names = target.names()
                for n in (c["name"] + ".partial", c["name"]):
                    if n in names:
                        target.delete(n)
                self._transition(c, "failed", failure="interrupted")
        # Partials no recorded copy owns (a crash before the staged record cannot leave one,
        # since the record comes first; this removes stray ones all the same).
        for n in target.names():
            if n.endswith(".partial") and archive.NAME.fullmatch(n[:-len(".partial")]):
                target.delete(n)
        return self._apply_policy(cfg_target, target)

    def _apply_policy(self, cfg_target: dict, target: Target) -> list[str]:
        tid = cfg_target["target_id"]
        current = [c for c in self.copies(tid) if c["state"] == "current"]
        current.sort(key=lambda c: (c["current_at"], c["name"]))
        keep = 1 if cfg_target["policy"] == "single" else cfg_target["keep_latest"]
        removed = []
        for c in current[:-keep] if len(current) > keep else []:
            c["_target"] = tid
            self.hook("archive.before_old_delete")
            target.delete(c["name"])
            if c["name"] in target.names():         # each deletion is verified by listing
                raise UpmsError("archive_failed", reason="target_unavailable")
            if target.remote:
                self._transition(c, "provider_held",
                                 exit_basis="replaced" if cfg_target["policy"] == "single" else "verified_removal")
            elif cfg_target["policy"] == "single":
                self._transition(c, "replaced", exit_basis="replaced")
            else:
                self._transition(c, "removed", exit_basis="verified_removal")
            removed.append(c["name"])
        return removed

    # ------------------------------------------------------------ one run

    def publish(self, built: archive.Built, cfg_target: dict, target: Target) -> Outcome:
        tid, name = cfg_target["target_id"], built.name
        common = {"archive_id": built.archive_id, "target_id": tid, "name": name, "cut": built.cut,
                  "closure": built.closure}
        bid = self.record(**common, state="staged", prior_state=None)
        try:
            direct = not target.can_move
            target.put(built.path, name if direct else name + ".partial")
            self.hook("archive.after_partial")
            if not target.verify(name if direct else name + ".partial", built.size, built.sha256):
                target.delete(name if direct else name + ".partial")
                self.record(**common, state="failed", prior_state="staged", backup_id=bid,
                            failure="verification_failed")
                return Outcome(tid, "failed", name, bid, "verification_failed")
            self.record(**common, state="verified", prior_state="staged", backup_id=bid)
            self.hook("archive.after_verify")
            if not direct:
                target.move(name + ".partial", name)
            self.hook("archive.after_move")
            self.record(**common, state="current", prior_state="verified", backup_id=bid)
            self.hook("archive.after_record")
        except UpmsError as e:
            if e.code != "archive_failed":
                raise
            state = self._conn().execute("SELECT state FROM canonical.backup_inventory WHERE backup_id = %s",
                                         (bid,)).fetchone()[0]
            if state in STAGING_STATES:
                self.record(**common, state="failed", prior_state=state, backup_id=bid,
                            failure=e.fields.get("reason", "target_unavailable"))
            return Outcome(tid, "failed", name, bid, e.fields.get("reason", "target_unavailable"))
        removed = self._apply_policy(cfg_target, target)
        return Outcome(tid, "current", name, bid, removed=removed)

    def run(self, *, targets: list[str] | None = None) -> list[Outcome]:
        """``upms backup run [--target ⟨t⟩]``: build one archive and publish it to every due target."""
        cfg = current_config(self._conn(), self.tenant_id)
        if cfg is None or not cfg["targets"]:
            raise UpmsError("plan_invalid", reason="archives_not_enabled")
        due = [t for t in cfg["targets"] if targets is None or t["target_id"] in targets]
        opened = []
        for t in due:
            try:
                tgt = open_target(t, rclone_config=self.rclone_config, rclone=self.rclone)
                self.recover(t, tgt)
                opened.append((t, tgt))
            except UpmsError as e:
                if e.code != "archive_failed":
                    raise
                opened.append((t, None))
        archive_id = archive.new_archive_id()
        created = _now()
        name = archive.archive_name(self.instance, created, archive_id)
        try:
            built = archive.build(
                conninfo=self.ops.committer.conninfo, tenant_id=self.tenant_id, instance=self.instance,
                store=self.store, kms=self.kms, log=self.ops.log, log_key=self.log_key,
                recovery_public_key=cfg["recovery_public_key"], staging_root=self.staging_root,
                pg_bin=self.pg_bin, reserve_bytes=self.reserve_bytes,
                prefix_deadline_s=self.prefix_deadline_s, poll_s=self.poll_s,
                effective_mode=effective_mode(cfg), hook=self.hook, archive_id=archive_id, created=created)
        except UpmsError as e:
            if e.code != "archive_failed" or e.fields.get("reason") == "disk_reserve":
                raise                      # at the reserve no record changes (§14.5)
            # A failed build is an attempt that failed on every due target; nothing is published.
            for t, _ in opened:
                bid = self.record(archive_id=archive_id, target_id=t["target_id"], name=name, cut=0,
                                  closure={"closure": "unknown"}, state="staged", prior_state=None)
                self.record(archive_id=archive_id, target_id=t["target_id"], name=name, cut=0,
                            closure={"closure": "unknown"}, state="failed", prior_state="staged",
                            backup_id=bid, failure=e.fields.get("reason", "incomplete"))
            raise
        try:
            out = []
            for t, tgt in opened:
                if tgt is None:
                    bid = self.record(archive_id=archive_id, target_id=t["target_id"], name=name,
                                      cut=built.cut, closure=built.closure, state="staged", prior_state=None)
                    self.record(archive_id=archive_id, target_id=t["target_id"], name=name, cut=built.cut,
                                closure=built.closure, state="failed", prior_state="staged",
                                backup_id=bid, failure="target_unavailable")
                    out.append(Outcome(t["target_id"], "failed", name, bid, "target_unavailable"))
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


def discover(target: Target, kit: archive.Kit, workdir: str) -> tuple[Discovered | None, list[Discovered]]:
    """Apply §14.4 step 1's complete validation to every archive on a target, newest first;
    returns the newest valid one (or None) and every candidate with its outcome."""
    names = [n for n in target.names() if archive.NAME.fullmatch(n)]
    names.sort(key=lambda n: (archive.name_time(n), n), reverse=True)
    seen: list[Discovered] = []
    best = None
    for i, n in enumerate(names):
        local = os.path.join(workdir, f"candidate-{i}.upmsarc")
        try:
            target.fetch(n, local)
            v = archive.validate(local, kit, os.path.join(workdir, f"candidate-{i}"))
        except UpmsError as e:
            seen.append(Discovered(n, None, e.code))
            continue
        finally:
            if os.path.exists(local):
                os.unlink(local)
        d = Discovered(n, v, None)
        seen.append(d)
        if best is None or v.manifest["cut"] > best.validated.manifest["cut"] or (
                v.manifest["cut"] == best.validated.manifest["cut"]
                and v.manifest["created_at"] > best.validated.manifest["created_at"]):
            best = d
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


def protection(conn: psycopg.Connection, tenant_id: str, now: _dt.datetime | None = None) -> dict:
    """What ``upms status`` and ``upms backup status`` show (core 6.29 §12.7; D4 §14.5).

    The replica's effective protection needs the replica, which is not built: with
    ``replica_enabled`` the statement reports it configured and not synchronized."""
    now = now or _now()
    cfg = current_config(conn, tenant_id)
    mode = effective_mode(cfg)
    targets_out = []
    newest_off: dict | None = None
    any_failed_last = False
    for t in (cfg or {}).get("targets", []):
        rows = conn.execute(
            "SELECT name, lower(covered_positions), state, current_at, state_at, closure, failure"
            " FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'archive' AND target = %s",
            (tenant_id, t["target_id"])).fetchall()
        successes = [r for r in rows if r[3] is not None]
        last_success = max(successes, key=lambda r: r[3], default=None)
        attempts = [r for r in rows if r[2] in ("current", "failed") or r[3] is not None]
        last_attempt = max(attempts, key=lambda r: r[3] or r[4], default=None)
        last_outcome = None
        if last_attempt is not None:
            last_outcome = "failed" if last_attempt[2] == "failed" else "succeeded"
        any_failed_last |= last_outcome == "failed"
        current = [r for r in rows if r[2] == "current"]
        entry = {
            "target_id": t["target_id"], "class": t["class"], "policy": t["policy"],
            "configured": True, "effective": last_success is not None,
            "verified_off_machine": t["class"] == "remote",
            "declared": t["class"] == "declared_off_machine",
            "last_verified_success": None if last_success is None else
                {"time": last_success[3].isoformat(), "cut": last_success[1]},
            "last_attempt": None if last_attempt is None else
                {"time": (last_attempt[3] or last_attempt[4]).isoformat(), "outcome": last_outcome,
                 "failure": last_attempt[6] if last_outcome == "failed" else None},
            "current": [{"name": r[0], "cut": r[1], "closure": r[5]} for r in current],
            "period_hours": int(_period(t.get("schedule", DEFAULT_SCHEDULE)).total_seconds() // 3600),
        }
        targets_out.append(entry)
        if t["class"] == "remote" and last_success is not None:
            if newest_off is None or last_success[3] > newest_off["_at"]:
                newest_off = {"target_id": t["target_id"], "name": last_success[0], "cut": last_success[1],
                              "time": last_success[3].isoformat(), "_at": last_success[3],
                              "_period": _period(t.get("schedule", DEFAULT_SCHEDULE))}
    warnings = []
    if mode != "replica":
        if newest_off is None:
            warnings.append("no_verified_off_machine_copy")
        elif now - newest_off["_at"] > 2 * newest_off["_period"]:
            warnings.append("newest_off_machine_copy_too_old")
        if any_failed_last:
            warnings.append("last_attempt_failed")
    off = None if newest_off is None else {k: v for k, v in newest_off.items() if not k.startswith("_")}
    lines = {"no_verified_off_machine_copy": "no verified off-machine copy",
             "newest_off_machine_copy_too_old": "newest off-machine copy is old",
             "last_attempt_failed": "last archive attempt failed"}
    return {"mode": mode, "configured_replica": bool(cfg and cfg["replica_enabled"]),
            "replica_synchronized": False, "targets": targets_out,
            "newest_verified_off_machine": off, "warnings": warnings,
            "l0_line": None if not warnings else
                f"Backup: {'; '.join(lines[w] for w in warnings)}; see upms backup status",
            "would_lose": _would_lose(mode, off)}


def _would_lose(mode: str, off: dict | None) -> str:
    if mode == "replica":
        return "the replica is configured but not built in this slice; treat as none"
    if off is None:
        return "everything, if this machine is lost"
    return f"everything committed after {off['time']} (cut {off['cut']}), if this machine is lost"
