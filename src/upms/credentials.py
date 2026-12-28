"""Credentials: the server key, the provisioned secrets, and their replacement on restore
(D4 0.51 §4.2, §14.7; D-173).

* **The server key** keys the principals' stored credential hashes (``bootstrap.credential_hmac``).
  It is a 256-bit secret held in the KMS under ``SERVER_KEY_SECRET`` and never leaves the
  instance: the archive writer exports the scope keys, the log key and the signing key by
  name, never this one (§14.5 step 3).
* **Provisioning** (``provision``) is the credential part of ``upms init``: a new server key,
  a 256-bit secret for the owner and for each service principal, each written to its place
  (``CredentialPlaces``) in a file of mode 0600, and the tenant bootstrapped with their hashes.
* **Replacement on restore** (``replace_on_load``) runs during the load of §14.4 step 1, while
  the restore state is still ``loading``: a new server key in the restored instance's KMS,
  a new secret for every principal, each principal's hash overwritten, and each secret
  written durably under a **pending name** that carries the restore identity. Principal
  identities and every other field are unchanged. Pending files of any other restore are
  removed first ("removed by the next restore").
* **The renames** (``complete_renames``) replace the provisioned files by the pending ones,
  each by one atomic rename, once the load has completed (the restore state has left
  ``loading``) and before any prompt of §14.4 step 2. A restored instance's start-up
  completes the renames of its own restore before it authenticates any connection
  (``Authenticator.start``); an instance whose load never completed authenticates nothing.

What a restore records is ``{"at", "principals"}``: the time and every principal identity
replaced, never a secret or a hash (§14.7 "Record").

There is no daemon, socket or front end in this slice yet: ``Authenticator`` is the gate
``upmsd`` will put in front of every connection, and its callers here are the tests and the
probes. Opaque tokens (§5.1) are not built (no consumer exists); when they are, they are
keyed from ``server_key``, so a restore invalidates them with the credentials.
"""
from __future__ import annotations

import datetime as _dt
import glob
import hmac
import os
import secrets
import threading
from dataclasses import dataclass
from typing import Callable

import psycopg
from .db.serving import connect

from . import authz, bootstrap, crypto
from .errors import UpmsError

SERVER_KEY_SECRET = "upms/server_key"
SECRET_BYTES = 32
OWNER = "owner"                 # the place name of the owner's credential


@dataclass(frozen=True)
class CredentialPlaces:
    """Where ``upms init`` puts each credential (§4.2): the owner's in the owner's UPMS
    configuration directory, each service principal's in the provisioned directory."""

    owner_dir: str
    service_dir: str

    def path(self, place: str) -> str:
        if place == OWNER:
            return os.path.join(self.owner_dir, "credential")
        if place not in bootstrap.SERVICES:
            raise ValueError(place)
        return os.path.join(self.service_dir, f"{place}.credential")

    def places(self) -> list[str]:
        """The owner first, then the services in ``bootstrap.SERVICES`` order."""
        return [OWNER, *bootstrap.SERVICES]


def pending_name(path: str, restore_id: str) -> str:
    return f"{path}.pending-{restore_id}"


def _fsync_dir(d: str) -> None:
    fd = os.open(d, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _write_secret(path: str, secret: bytes) -> None:
    """Write a secret durably to a new file of mode 0600 (never over an existing one)."""
    d = os.path.dirname(path)
    os.makedirs(d, mode=0o700, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(secret.hex() + "\n")
        f.flush()
        os.fsync(f.fileno())
    _fsync_dir(d)


def read_credential(path: str) -> bytes:
    """The secret a front end presents on connection, read from its file."""
    with open(path) as f:
        return bytes.fromhex(f.read().strip())


def server_key(kms) -> bytes:
    key = kms.get_secret(SERVER_KEY_SECRET)
    if key is None:
        raise UpmsError("unauthenticated", cause="key")     # for the owner; the gates below pass on no cause (F-GP42-02)
    return key


def _now() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


# ==================================================================== upms init

def provision(committer, kms, places: CredentialPlaces, *, quota_bytes: int,
              narrative_language: str = "en", embedding_enabled: bool = False) -> dict:
    """The credential part of ``upms init`` and the tenant bootstrap (§4.2)."""
    if kms.get_secret(SERVER_KEY_SECRET) is not None:
        raise UpmsError("plan_invalid", reason="already_provisioned")
    key = secrets.token_bytes(SECRET_BYTES)
    kms.put_secret(SERVER_KEY_SECRET, key)
    issued = {p: secrets.token_bytes(SECRET_BYTES) for p in places.places()}
    for p, secret in issued.items():
        _write_secret(places.path(p), secret)
    return bootstrap.init_tenant(committer, server_key=key, owner_credential=issued[OWNER],
                                 service_credentials={s: issued[s] for s in bootstrap.SERVICES},
                                 quota_bytes=quota_bytes, narrative_language=narrative_language,
                                 embedding_enabled=embedding_enabled)


# ==================================================================== restore (§14.7)

def remove_stale_pending(places: CredentialPlaces, keep: str | None = None) -> list[str]:
    """Remove every pending file of a restore other than ``keep``: an interrupted restore's
    pending files never replace anything and are removed by the next restore."""
    removed = []
    for p in places.places():
        final = places.path(p)
        for f in glob.glob(glob.escape(final) + ".pending-*"):
            if keep is not None and f == pending_name(final, keep):
                continue
            os.unlink(f)
            removed.append(f)
    for d in {places.owner_dir, places.service_dir}:
        if removed and os.path.isdir(d):
            _fsync_dir(d)
    return removed


def replace_on_load(admin_conn: psycopg.Connection, kms, places: CredentialPlaces, tenant_id: str,
                    restore_id: str) -> dict:
    """§14.7 "What is replaced", during the load: the new server key, the new hashes and the
    pending files. Returns the record value ``{"at", "principals"}``."""
    remove_stale_pending(places)
    if kms.get_secret(SERVER_KEY_SECRET) is not None:
        # The restored key store is fresh and an archive never holds the server key.
        raise UpmsError("archive_failed", reason="verification_failed", part="keys")
    rows = admin_conn.execute(
        "SELECT principal_id, principal_kind, service_name FROM canonical.principal WHERE tenant_id = %s",
        (tenant_id,)).fetchall()
    by_place = {(OWNER if kind == "human" else name): pid for pid, kind, name in rows}
    if len(rows) != len(places.places()) or set(by_place) != set(places.places()):
        raise UpmsError("archive_failed", reason="verification_failed", part="db/principal")
    key = secrets.token_bytes(SECRET_BYTES)
    kms.put_secret(SERVER_KEY_SECRET, key)
    issued = {p: secrets.token_bytes(SECRET_BYTES) for p in places.places()}
    with admin_conn.transaction():
        for p, pid in by_place.items():
            admin_conn.execute("UPDATE canonical.principal SET credential_hmac = %s WHERE principal_id = %s",
                               (bootstrap.credential_hmac(key, issued[p]), pid))
    for p, secret in issued.items():
        _write_secret(pending_name(places.path(p), restore_id), secret)
    return {"at": _now().isoformat(), "principals": sorted(by_place.values())}


def complete_renames(places: CredentialPlaces, restore_id: str, *, after_owner: Callable[[], None] = lambda: None,
                     trace: "Trace | None" = None) -> list[str]:
    """Rename every pending file of ``restore_id`` over its provisioned file, owner first.
    Idempotent: a rename already done has no pending file left."""
    done = []
    for p in places.places():
        final = places.path(p)
        pending = pending_name(final, restore_id)
        if os.path.exists(pending):
            os.replace(pending, final)
            _fsync_dir(os.path.dirname(final))
            done.append(p)
            if trace is not None:
                trace.record("rename", p)
        if p == OWNER:
            after_owner()
    return done


def load_completed_restore(conn: psycopg.Connection) -> tuple[str, str] | None:
    """The instance's restore, if any: ``(restore_id, state)`` of the last; one without a record yet comes first."""
    return conn.execute("SELECT restore_id, state FROM upms_meta.restore_state"
                        " LEFT JOIN canonical.restore_record r USING (restore_id, tenant_id)"
                        " ORDER BY r.commit_position DESC LIMIT 1").fetchone()


# ==================================================================== start-up's gate

class Trace:
    """Test builds' failpoint trace: each completed rename and each authentication success,
    with a monotonic sequence number (evidence 1.53 BK-11 (d))."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.events: list[tuple[int, str, str]] = []

    def record(self, event: str, subject: str) -> None:
        with self._lock:
            self.events.append((len(self.events), event, subject))


def renames_precede_authentication(trace: Trace, places: CredentialPlaces) -> bool:
    """BK-11 (d)'s oracle: every rename of the restore completed before the first
    authentication success."""
    renamed: set[str] = set()
    for _, event, subject in trace.events:
        if event == "rename":
            renamed.add(subject)
        elif event == "auth_success" and renamed != set(places.places()):
            return False
    return renamed == set(places.places())


class Authenticator:
    """The gate in front of every connection (§4.2, §14.7). Until ``start`` has completed the
    renames of the instance's own restore, every connection gets ``unauthenticated``. An
    instance whose restore load never completed is never served (§14.4) and authenticates
    nothing, so an interrupted restore's secrets never authenticate."""

    def __init__(self, core_conninfo: str, kms, *, trace: Trace | None = None) -> None:
        self._conninfo, self._kms, self.trace = core_conninfo, kms, trace
        self._ready = threading.Event()

    def start(self, places: CredentialPlaces, *, hook: Callable[[str], None] = lambda p: None) -> None:
        with connect(self._conninfo, autocommit=True) as c:
            restore = load_completed_restore(c)
        if restore is not None and restore[1] == "loading":
            return                      # never ready: the load did not complete
        if restore is not None:
            complete_renames(places, restore[0], after_owner=lambda: hook("restore.hold_startup_rename"),
                             trace=self.trace)
        self._ready.set()

    @property
    def conninfo(self) -> str:
        return self._conninfo

    def holds(self, key: bytes) -> bool:
        """Whether this gate's instance is the one whose server key is ``key``: two instances
        restored from one archive share every identity but never a server key (F-R6A6A-01)."""
        try:
            return hmac.compare_digest(server_key(self._kms), key)
        except (UpmsError, crypto.KmsUnavailable):
            return False

    def authenticate(self, credential: bytes) -> str:
        """The principal ``credential`` authenticates, or ``unauthenticated`` and nothing else."""
        if not self._ready.is_set():
            raise UpmsError("unauthenticated")
        try:
            key = server_key(self._kms)
        except (UpmsError, crypto.KmsUnavailable):
            raise UpmsError("unauthenticated") from None   # the KMS's unavailability denies (core §13)
        with connect(self._conninfo, autocommit=True) as c:
            principal = authz.authenticate(c, key, credential)
        if self.trace is not None:
            self.trace.record("auth_success", principal)
        return principal
