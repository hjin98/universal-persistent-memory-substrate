"""Recovery-cut replay and archive restore (D4 0.51 §§14.4–14.7).

``begin`` runs step 1 and step 2 into a **fresh instance**: an empty database and a data
directory that does not exist yet. ``acknowledge_unproven`` continues a restore that
step 2 could not prove. Both end in ``_complete``, which runs steps 3 and 4 and opens
the instance. The steps:

1. **Load.** The caller passes an archive already validated in §14.4 step 1's order
   (``archive.validate`` or ``backup.discover``) and confirms the verified offer with its warning.
   The database is migrated to the archive's schema, a restore-state row is written so
   that the committer refuses to serve the instance until the restore completes
   (reading I-40), and the database part is loaded. The later migrations then run on
   the loaded rows (reading I-41), and the keys and the payloads are loaded.
   The recovery private key stays in the caller's memory. During the load every credential
   is replaced (§14.7; ``credentials.replace_on_load``): a new server key, new secrets for
   the owner and the seven services, their hashes overwritten, the secrets written under
   pending names. When the load has completed, and before step 2's prompt, the pending
   files are renamed over the provisioned ones.
2. **Prove the latest position.** The archive's log and, if the caller passes one, a
   surviving local log are verified as authenticated chains under the archive's log
   key; they must agree where both hold a position. A surviving log proves the
   latest position only if it is the live writer's log **in place** and its head is at
   least every observed head. A replica candidate needs a marker scan and the owner's
   durable continuity attestation. An archive's log alone leaves the instance closed
   with ``restore_unproven{restore_id, interval}`` until the owner acknowledges.
3. **Decide in order, then apply.** The latest available log (the longest of the
   consistent chains) becomes the instance's local log. Its operation entries are
   processed once, in position order, against the restored canonical state, which
   is not served until the restore completes (the replay state; reading I-43):
   - a ``commit`` decision: the effect is re-established from the entry (``apply_decided``,
     idempotent where the state already holds it);
   - ``void``: not applied; ``disposition``: not applied;
   - for every decided entry the idempotency row is recreated from the request binding
     and the decision's receipt if it is missing, with a receipt result record if the
     result record did not survive (``missing_since_restore``);
   - no decision: an idempotency row present at that point decides it by its recorded
     outcome, and the matching decision is appended; with no row, the entry is
     **unresolved**: never decided ``commit`` or ``void``, its scope contained
     (``restore_unresolved``), listed in the restore record (SC-D442-01);
   - a known committed outcome (a ``commit`` decision, or a committed row) that this
     slice cannot re-establish (no handler, or an application that fails) refuses the
     restore, which stays closed: a known outcome is never treated as unknown (I-51).
   The replay records ordinary absent references and protected replacement gaps separately.
   Tombstones purge restored payloads, and the last older sends are closed.
   A required check that is blocked for now (the KMS, the log's copy, the database, a
   file) pauses all this with ``restore_incomplete{restore_id, cause?}``. It gives no
   entry an outcome, a hold or a missing reference, and the same restore goes on later.
4. **The restore record** is a log-first operation of kind ``restore`` by the tenant's
   owner. Its canonical transaction writes the restore record, an archive restore's
   ``open`` unresolved-copy row, and, after an acknowledged unproven restore, every scope's
   containment and the end of every earlier session (§14.6). Then the restore state
   is ``open`` and the committer serves the instance.

Step 5 opens the fidelity plane and E0. E1 and E2 report unavailable until their
scope publishes a rebuilt set. The archive command and physical source loaders
set up the cut and then pass it to this common replay and serve gate.

The owner's resolutions (``resolve``) and restore reviews (``review``) are log-first
operations too: ``restore_resolution`` (§14.4 step 3) and ``restore_review`` (§14.6).
"""
from __future__ import annotations

import datetime as _dt
import errno
import hashlib
import json
import os
import subprocess
import time
from contextlib import closing, contextmanager, nullcontext, suppress
from dataclasses import dataclass, field
from functools import partial
from typing import Callable, ContextManager

import psycopg
from .db.serving import connect, is_outage
from cryptography.exceptions import InvalidTag
from psycopg.types.json import Jsonb
from psycopg.types.range import Range

from . import embedding, similarity
from . import archive, authz, backup, barrier_times, credentials as creds, crypto, recovery_log as rl
from . import deletion, reads, release
from .capture import parse_payload_ref, payload_io
from .committer import CommitResult, Committer, Txn, derive_request_key, request_ref
from .config import Config, local_log_path
from .db import migrate
from .errors import UpmsError
from .ids import is_id, new_id
from .logged import (CONFIRMED, LoggedOperations, PermissionRevision, Prepared, SessionGrant, VOID_REASON, entry_scope,
                     in_force)
from .objectstore import ObjectConflict, ObjectStore, ObjectUnavailable
from .bootstrap import DEFAULT_SESSION_GRANT
from .capture import LANGUAGE_PROCESSOR
from . import lang, terminal

# The processor bindings this slice builds; a review may bind only these (F-R6A-04).
KNOWN_PROCESSORS = frozenset({LANGUAGE_PROCESSOR, embedding.PROCESSOR})

FAULT_CLASS = "machine_loss"            # an archive restore (§14.3; reading I-42)
FAULT_CLASSES = frozenset({FAULT_CLASS, "process_failure", "node_loss", "site_loss", "corruption"})
CONTINUITY_WARNING = ("A mistaken attestation can open an incomplete log without containment. "
                      "Answer unknown if continuity cannot be attested.")
LOG_KEY_SECRET = "upms/log_key"
WARNING = ("This restore cannot prove that it has the latest recovery-log position. Records committed "
           "after {archive_time} may be missing: deleted content may return, and restrictions and "
           "objections may be lost (core 6.29 §12.7). The instance will open under containment.")
ARCHIVE_WARNING = ("This backup may leave out cleaned notes. This check cannot tell whether any are kept "
                   "elsewhere or whether all removals are known. No other backup was searched for cleaned notes "
                   "or removals. You can "
                   "cancel and start a separate restore with a file you choose. That restore checks its "
                   "own history and may ask you to accept a gap. If a safety backup of the present instance "
                   "is made, it reflects what that instance held and may contain the fault you are trying to escape.")
_SOURCE_STAGE_VERSION = 44
_SOURCE_STAGE_BUILD_VERSION = 51
SOURCE_STAGE_MARKER = ".restore-source-stage"
# How long a restore keeps retrying a later step that a passing snapshot (autovacuum's) refuses. Only
# those retries: a step that has started, or waits for a lock, has no limit here.
SNAPSHOT_WAIT_S = 600

def _now() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


@dataclass(frozen=True)
class Places:
    """Where a restored instance keeps its files: everything under one new data directory."""

    data_dir: str
    key_store: str | None = None

    @property
    def objects(self) -> str:
        return os.path.join(self.data_dir, "objects")

    @property
    def keys(self) -> str:
        return self.key_store or os.path.join(self.data_dir, "keys", "scope_keys.json")

    @property
    def log(self) -> str:
        return local_log_path(self.data_dir)


# ==================================================================== step 1: load

def _fresh(admin_conninfo: str, places: Places, *, empty_cluster=False) -> None:
    """A restore writes only into a fresh instance (reading I-44): over a live one is not built."""
    if os.path.lexists(places.data_dir) and not empty_cluster:
        raise UpmsError("unsupported_in_slice", reason="restore_over_existing_data_directory")
    with psycopg.connect(admin_conninfo, autocommit=True) as c:
        if c.execute("SELECT to_regnamespace('upms_migration') IS NOT NULL").fetchone()[0]:
            raise UpmsError("unsupported_in_slice", reason="restore_over_live_instance")


def _archive_registry(manifest: dict) -> tuple[migrate.Migration, ...]:
    """The steps the archive records, which D4 §5.4's table must admit, and those up to the restore state
    that guards the load (I-40); step 3 changes no row that an archive of schema 2 can hold. The
    archive's rows load into this schema and every other step then runs on them (reading I-41)."""
    known = {m.version: m for m in migrate.MIGRATIONS}
    steps = migrate.step_list(manifest["schema"])       # ``archive.check_manifest`` has refused any other list
    for version, digest in steps.items():
        if version not in known or known[version].digest() != digest:
            raise UpmsError("schema_unsupported", schema_version=version)
    top = max(steps)
    recorded = {v: (digest, "applied") for v, digest in steps.items()}
    if migrate.admission(recorded, "restore") == migrate.REJECT \
            or any(m.kind != "ddl" for m in migrate.MIGRATIONS if m.version > top):
        raise UpmsError("schema_unsupported", schema_version=top)
    return tuple(m for m in migrate.MIGRATIONS if m.version in recorded or m.version <= migrate.RESTORE_STATE_SCHEMA)


def _migrate_loaded(admin_conninfo: str, archive_version: int) -> None:
    """Run every step the archive lacks on the loaded rows, as on an instance in place. A refused row
    ends it, and the error names the step."""
    deadline = time.monotonic() + SNAPSHOT_WAIT_S
    while True:
        try:
            migrate.migrate(admin_conninfo)
            return
        except psycopg.IntegrityError:          # a later step refuses a row of the archive
            with psycopg.connect(admin_conninfo, autocommit=True) as c:
                applied = {version for version, in c.execute(
                    "SELECT version FROM upms_migration.record WHERE state = 'applied'")}
            raise UpmsError("schema_unsupported", schema_version=archive_version, migration_version=next(
                m.version for m in migrate.MIGRATIONS if m.version not in applied)) from None
        except UpmsError as error:
            # Autovacuum visits a table that was just loaded; its snapshot passes.
            if error.fields.get("reason") != "migration_snapshot_active" or time.monotonic() >= deadline:
                raise
            time.sleep(max(0.0, min(0.2, deadline - time.monotonic())))
            if time.monotonic() >= deadline:
                raise


def _source_stage_registry() -> tuple[migrate.Migration, ...]:
    # Schema-44 replay applies checkpoint language controls by stored span number.
    # It does not read or write checkpoint parts. The target view presents the old marks.
    if migrate.CODE_VERSION != _SOURCE_STAGE_BUILD_VERSION:
        raise UpmsError("schema_unsupported", reason="recovery_profile_unavailable")
    return tuple(m for m in migrate.MIGRATIONS if m.version <= _SOURCE_STAGE_VERSION)


def require_no_source_stage(data_dir: str) -> None:
    """Ordinary commands have no authority over a private source-version stage."""
    try:
        os.lstat(os.path.join(data_dir, SOURCE_STAGE_MARKER))
    except FileNotFoundError:
        return
    except OSError:
        pass
    raise UpmsError("schema_unsupported", reason="maintenance")


def _source(v: archive.Validated, part: str, digest: str) -> bytes:
    """A part of the validated archive with the digest that the database or the manifest names."""
    data = v.read_part(part)
    if v.manifest["parts"][part] != digest:
        raise UpmsError("archive_failed", reason="verification_failed", part=part, cause="digest_mismatch")
    return data


def _load(v: archive.Validated, admin_conninfo: str, places: Places, pg_bin: str, restore_id: str,
          credential_places: creds.CredentialPlaces, hook: Callable[[str], None], *,
          source_stage=False) -> dict:
    m = v.manifest
    if source_stage:
        registry = _source_stage_registry()
        if m["schema"] != [[step.version, step.digest()] for step in registry]:
            raise UpmsError("schema_unsupported", schema_version=max(ver for ver, _ in m["schema"]),
                            reason="recovery_profile_unavailable")
        migrate.migrate(admin_conninfo, registry)
        with psycopg.connect(admin_conninfo, autocommit=True) as c:
            migrate.require_current(c, registry)
    else:
        migrate.migrate(admin_conninfo, _archive_registry(m))
    with psycopg.connect(admin_conninfo, autocommit=True) as c:
        # Written before any archived row: an interrupted restore is never served (I-40).
        c.execute("INSERT INTO upms_meta.restore_state (restore_id, tenant_id, archive_id, cut, cut_at,"
                  " state) VALUES (%s, %s, %s, %s, %s, 'loading')",
                  (restore_id, m["tenant_id"], v.archive_id, m["cut"], m["cut_at"]))
    for part in ("db/tenant.dump", "db/canonical.dump"):
        if not archive.load_dump(v, part, pg_bin, admin_conninfo):
            raise UpmsError("archive_failed", reason="verification_failed", part=part)
    if not source_stage:
        _migrate_loaded(admin_conninfo, max(ver for ver, _ in m["schema"]))
    keys = v.keys()
    os.makedirs(os.path.dirname(places.keys), mode=0o700)
    kms = crypto.LocalKeyStore(places.keys)
    kms.import_scope_keys(keys["scope_keys"])
    kms.put_secret(archive.SIGNING_SECRET, bytes.fromhex(keys["archive_signing_key"]))
    log_key = bytes.fromhex(keys["log_key"])
    kms.put_secret(LOG_KEY_SECRET, log_key)
    # §14.7: every credential is replaced while the restore state is still ``loading``.
    with psycopg.connect(admin_conninfo, autocommit=True) as c:
        replaced = creds.replace_on_load(c, kms, credential_places, m["tenant_id"], restore_id)
        c.execute("UPDATE upms_meta.restore_state SET credentials_replaced = %s WHERE restore_id = %s",
                  (Jsonb(replaced), restore_id))
    hook("restore.mid_load")

    def read_payload(unit, digest):
        return _source(v, f"payloads/{unit}", digest)

    with (closing(ObjectStore(places.objects)) as store,
          psycopg.connect(admin_conninfo) as c, c.cursor(name="restore_payloads") as refs):
        refs.itersize = 128
        refs.execute(
            "SELECT e.payload_ref FROM canonical.event e WHERE e.tenant_id = %s AND NOT EXISTS"
            " (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
            '  AND t.logical_or_revision_id = e.revision_id) ORDER BY e.payload_ref COLLATE "C"', (m["tenant_id"],))
        try:
            payloads = store.restore_payloads((parse_payload_ref(ref) for ref, in refs), read_payload)
        except (ObjectConflict, ObjectUnavailable, FileNotFoundError) as error:     # the archive was good: the new disk is not
            raise OSError(errno.EIO, "a restored payload does not read back") from error
    return {"log_key": log_key, "payloads": payloads, "credentials_replaced": replaced}


# ==================================================================== step 2: the proof

def _cannot_apply(position: int, kind: str) -> UpmsError:
    """A decided entry this slice cannot re-establish: the restore stops, closed (F-R6A-08). A known
    outcome is never dispositioned as though it were unknown."""
    return UpmsError("unsupported_in_slice", reason="replay_cannot_apply", position=position, kind=kind)


def _raise_passing(error: Exception) -> None:
    """Raise an outage as what it is: the KMS, the log's copy or a file does not answer now (§§14.2, 15), a key's
    lease ran out, or another process has the committer. It says nothing about the entry or its text, and the same
    command can be tried again (F-P37R2-02, F-B33-05, F-B29-01)."""
    if _blocked_by(error) is not None or isinstance(error, UpmsError) and error.code == "fenced":
        raise error


def _blocked_by(error: Exception) -> dict | None:
    """The ``cause`` of §18 that a check which is blocked for now shows, and an empty answer where it shows none.
    None: the check did work, and ``error`` is its own answer."""
    if isinstance(error, rl.CopyUnavailable):
        return {"cause": "log"}
    if is_outage(error):
        return {"cause": "database"}
    if not isinstance(error, UpmsError):
        return {} if isinstance(error, OSError) else None
    reason = error.fields.get("reason")
    if error.code == "payload_unavailable" and reason == "database":
        return {"cause": "database"}
    if error.code == "recovery_log_unavailable" and reason in (None, "unreachable", "io_error"):
        return {"cause": "log"}
    if error.code == "payload_unavailable" and reason in ("kms", "payload_io"):
        return {"cause": "key_store" if reason == "kms" else "storage"}
    return {"reason": reason} if error.code == "payload_unavailable" and reason == "key_deadline" else None


@contextmanager
def _paused_by_a_block(restore_id: str, *, database_only=False):
    """§14.4 step 3: a required check that is blocked pauses the restore, closed, and decides nothing. What was
    established stays, and the same restore goes on from there (F-B29-01)."""
    try:
        yield
    except Exception as error:
        blocked = _blocked_by(error)
        if blocked is None or database_only and blocked.get("cause") != "database":
            raise
        raise UpmsError("restore_incomplete", restore_id=restore_id, **blocked) from None


@dataclass
class Proof:
    proven: bool
    source: str                     # "archive", "surviving_in_place" or "surviving_copy"
    frames: list[bytes]             # the latest available log, authenticated from position 1
    heads: dict


class DamagedLog(rl.LogError):
    """A log copy holds a complete frame that does not authenticate, or bytes beyond the archive's
    manifest: restore refuses it rather than read a shorter chain as the whole (F-R6A-06)."""


def _chain(log_key: bytes, raw: bytes, *, torn_tail_allowed: bool, copy="local") -> list[rl.Entry]:
    frames, end = rl.read_frames(raw)
    chain = rl.authenticated_prefix(log_key, frames)
    if len(chain) != len(frames):
        raise DamagedLog(f"frame {len(chain) + 1} does not authenticate", copy=copy)
    if end != len(raw) and not torn_tail_allowed:
        raise DamagedLog("an incomplete append after the last frame", copy=copy)
    return chain


def log_head(chain: list[rl.Entry]) -> dict:
    """What identifies an authenticated log and its head: to the owner, in the restore's record, and
    where the owner's answer is compared with the log it is used for."""
    first, last = (chain[0], chain[-1]) if chain else (None, None)
    return {"position": len(chain), "time": last and last.body["time"],
            "head_digest": last and hashlib.sha256(last.framed).hexdigest(),
            "first_digest": first and hashlib.sha256(first.framed).hexdigest()}


@dataclass(frozen=True, slots=True)
class LiveOwner:
    """The credential typed for this restore and the instance that verifies it (Amendment 4)."""
    credential: bytes = field(repr=False)
    tenant_id: str
    instance: Callable[[], ContextManager[tuple[psycopg.Connection, bytes]]]


@dataclass(frozen=True)
class _Answer:
    """The answer about a surviving log, made only by ``_ask``. ``owner`` is the principal verified there, or
    None where nobody re-authenticated; ``head`` is the ``log_head`` that was shown, ``file`` the identity of
    the file it was read from."""
    owner: str | None
    head: dict
    answer: str
    file: str | None = None

    def vouches(self, chain: list[rl.Entry]) -> bool:
        return self.owner is not None and self.answer == "yes" and self.head == log_head(chain)

    def record(self) -> dict:
        head = dict(self.head)
        return {"log": {"file": self.file, "first_digest": head.pop("first_digest")}, **head, "answer": self.answer}


@dataclass
class _Decision:
    """What the sources of one restore prove. Made only here, and used only for that restore."""
    restore_id: str
    tenant: str
    proof: Proof | None
    basis: dict | None


def surviving_log(path) -> tuple[bytes, str] | None:
    """A local log's bytes and the identity of the file they were read from."""
    try:
        with open(path, "rb") as log:
            at = os.fstat(log.fileno())
            return log.read(), f"{at.st_dev}:{at.st_ino}"
    except FileNotFoundError:
        return None
    except OSError:
        raise UpmsError("recovery_log_unavailable", copy="local", reason="io_error") from None


def _question(shown):
    """Amendment 4 of D4 §14.4 step 2: the head of the surviving log, and what the owner types to it."""
    print(json.dumps({"surviving_local_log": shown}, sort_keys=True), flush=True)
    try:
        line = terminal.answer_line("Is this the uninterrupted log of the live writer, never put back from a copied log or"
                     " volume? A mistaken yes opens an incomplete log as proven, without containment."
                     " Type yes, no or unknown: ")
        return line if len(line) <= terminal.ANSWER_CHARACTERS else "cut"
    except EOFError:
        return None
    except UnicodeError:
        print(terminal.ANSWER_ENCODING, file=os.sys.stderr)
        return "undecodable"
    except UpmsError as error:
        if error.code != "capture_rejected":
            raise
        return "cut"


def _ask(log_key, raw, file, owner: LiveOwner | None) -> _Answer:
    """Amendment 4 of D4 §14.4 step 2: verify the owner, show the surviving log's head, and ask whether the
    log is a witness. Only an explicit yes makes it one. Without an owner nobody is asked."""
    head = log_head(_chain(log_key, raw, torn_tail_allowed=True))
    if owner is None:
        return _Answer(None, head, "none", file)
    try:
        with owner.instance() as (conn, server_key):
            principal = _verified_owner(conn, server_key, owner.credential, owner.tenant_id)
    except UpmsError as error:
        raise UpmsError("forbidden", reason="reauthentication_required", **crypto.outage(error)) from None
    shown = _Answer(principal, head, "none", file).record()
    del shown["answer"]
    typed = (_question(shown) or "").strip()
    answer = typed if typed in ("yes", "no", "unknown") else "invalid" if typed else "none"
    return _Answer(principal, head, answer, file)


def _decide(restore_id: str, log_key: bytes, *, tenant: str, surviving: str | None = None, owner: LiveOwner | None = None,
           archive_log=b"", archive_last=None, replica_log=None, instance=None, signing_public=None,
           targets=()) -> _Decision:
    """§14.4 step 2 for the restore ``restore_id``: what its sources prove. ``surviving`` is the path of a local
    log. Its answer covers the bytes and the file that were shown: a log that changed since is refused."""
    if owner is not None and (type(owner) is not LiveOwner or owner.tenant_id != tenant):
        raise UpmsError("forbidden", reason="reauthentication_required")
    read = surviving_log(surviving) if surviving is not None else None
    if surviving is not None and read is None:
        raise UpmsError("recovery_log_unavailable", copy="local", reason="source_missing")
    said = _ask(log_key, *read, owner) if read is not None else None
    proof, basis = _select_head(log_key, archive_log=archive_log, archive_last=archive_last,
                                surviving=read and read[0], witness=said, replica_log=replica_log,
                                instance=instance, signing_public=signing_public, targets=targets)
    if said is not None:
        if surviving_log(surviving) != read:
            raise UpmsError("restore_incomplete", step="replay", reason="surviving_log_changed")
        basis = {**(basis or {}), "local_log": said.record()}
    return _Decision(restore_id, tenant, proof, basis)


@dataclass(frozen=True)
class _SourceHead:
    """The evidence of an upgrade's private stage: the head that the source instance's custodian
    established and bound to its journal. No owner is asked, and the stage cannot be published."""
    position: int
    digest: str

    def vouches(self, chain: list[rl.Entry]) -> bool:
        head = log_head(chain)
        return self.position > 0 and (head["position"], head["head_digest"]) == (self.position, self.digest)


def _prove(log_key: bytes, archive_log: bytes, surviving: bytes | None,
           witness: _Answer | _SourceHead | None = None, archive_last: int | None = None) -> Proof:
    """§14.4 step 2 for an archive restore without the online replica.

    Every complete frame of either log must authenticate as one chain; the archive's log must
    end exactly at its manifest's last position. Only a surviving log may end in a torn tail
    (a write that never completed, §14.2 (b)), which is dropped. Anything else is refused, not
    read as a shorter proof (F-R6A-06). The chains must agree at every position both hold.
    Only the live writer's surviving log in place, whose head is at least every other head
    found, proves the latest position; the archive's log never does. That it is this log, no caller
    can state: ``witness`` must vouch for the very chain verified here. Without one, or with one for
    another head, the log still supplies entries and proves nothing (Amendment 4)."""
    a = _chain(log_key, archive_log, torn_tail_allowed=False, copy="archive")
    if archive_last is not None and len(a) != archive_last:
        raise DamagedLog("the archive's log does not end at its manifest's last position",
                         copy="archive", reason="manifest_head_mismatch")
    s = _chain(log_key, surviving, torn_tail_allowed=True) if surviving is not None else []
    for x, y in zip(a, s):
        if x.framed != y.framed:
            raise rl.PositionConflict(x.position, copy="available_sources")
    in_place = surviving is not None and witness is not None and witness.vouches(s)
    heads = {"archive": len(a)} | ({"surviving": len(s)} if surviving is not None else {})
    if surviving is not None and len(s) >= len(a):
        return Proof(in_place, "surviving_in_place" if in_place else "surviving_copy",
                     [e.framed for e in s], heads)
    return Proof(False, "archive", [e.framed for e in a], heads)


def prove_replica_head(log_key, raw, *, instance, signing_public, targets, attest):
    """Evaluate the two witnesses for the replica head before the restore's serve gate.

    The supplied attestation callback belongs to the owner-direct restore
    route. This routine returns the observed basis for the restore record.
    """
    chain = _chain(log_key, raw, torn_tail_allowed=False, copy="offsite")
    head = chain[-1] if chain else None
    position = len(chain)
    markers, unreachable = observed_markers(instance, signing_public, targets)
    basis = {"position": position, "time": head.body["time"] if head is not None else None,
             "markers": markers, "unreachable": unreachable, "warning": CONTINUITY_WARNING}
    unobstructed = head is not None and not any(marker["position"] >= position for marker in markers)
    confirmed = unobstructed and attest(basis) is True
    basis["attestation"] = "yes" if confirmed else "unknown"
    return Proof(confirmed, "replica" if confirmed else "replica_unproven",
                 [entry.framed for entry in chain], {"replica": position}), basis


def observed_markers(instance, signing_public, targets):
    from . import disable_marker

    markers, unreachable = [], []
    for target in targets:
        try:
            for name in target.names():
                if name.endswith(disable_marker.STAGING_SUFFIX) or not disable_marker.name_matches(name, instance):
                    continue
                marker = disable_marker.verify(instance, name, target.head(name, 4096), signing_public)
                markers.append({**marker, "target": target.target_id})
        except OSError:
            unreachable.append(target.target_id)
        except UpmsError as error:
            if error.code != "archive_failed":
                raise
            unreachable.append(target.target_id)
        except (TypeError, ValueError):
            raise DamagedLog("a reachable replica disable marker failed verification",
                             copy="offsite", reason="invalid_marker") from None
    return sorted(markers, key=lambda marker: (marker["position"], marker["time"], marker["target"])), sorted(unreachable)


def _select_head(log_key, *, archive_log=b"", archive_last=None, surviving=None,
                 witness=None, replica_log=None, instance=None, signing_public=None, targets=()):
    """Select the replay prefix and bind the continuity offer to the authenticated replica head."""
    local = _prove(log_key, archive_log, surviving, witness, archive_last=archive_last)
    if replica_log is None:
        markers, _ = observed_markers(instance, signing_public, targets)
        if any(m["position"] > len(local.frames) for m in markers):
            local = Proof(False, local.source, local.frames, local.heads)
        return local, None
    replica, basis = prove_replica_head(log_key, replica_log, instance=instance,
                                       signing_public=signing_public, targets=targets, attest=lambda _: False)
    for position, (left, right) in enumerate(zip(local.frames, replica.frames), 1):
        if left != right:
            raise rl.PositionConflict(position, copy="available_sources")
    head = basis["position"]
    marker_head = max((m["position"] for m in basis["markers"]), default=-1)
    heads = {**local.heads, **replica.heads}
    if local.proven and len(local.frames) >= max(head, marker_head):
        return Proof(True, local.source, local.frames, heads), None
    basis.pop("attestation")
    basis["head_digest"] = hashlib.sha256(replica.frames[-1]).hexdigest() if head else None
    basis["eligible"] = head > 0 and head >= len(local.frames) and head > marker_head
    selected = replica if head >= len(local.frames) else local
    return Proof(False, selected.source, selected.frames, heads), basis


def begin(v: archive.Validated, *, admin_conninfo: str, core_conninfo: str, data_dir: str, pg_bin: str,
          confirm: Callable[[dict], bool], credentials: creds.CredentialPlaces,
          surviving: str | None = None, owner: LiveOwner | None = None,
          hook: Callable[[str], None] = lambda p: None, trace: creds.Trace | None = None,
          cfg: Config | None = None, fault_class: str = FAULT_CLASS, replica_log=None,
          targets=(), gap_end=None, replica_log_socket=None, scratch=False,
          stage_only=False, empty_cluster=False) -> dict:
    """Steps 1 and 2; then steps 3 and 4 if the latest position is proven.

    ``confirm`` is shown the archive's identity, cut and creation time and must return True
    before anything is written. ``credentials`` are the places ``upms init`` puts the owner's
    and the services' secrets on this machine; the new secrets replace the files there
    (§14.7). ``surviving`` is the path of a local log. Whether it is the live writer's and no
    copy, no caller can state: the restore verifies and asks the ``owner`` (reading I-45,
    Amendment 4 of D4), and without one the log proves nothing."""
    m = v.manifest
    if not scratch and not confirm({"archive_id": v.archive_id, "cut": m["cut"], "cut_at": m["cut_at"],
                                    "created_at": m["created_at"], "warning": ARCHIVE_WARNING}):
        return {"state": "not_confirmed"}
    places = Places(data_dir, cfg.key_store if cfg else None)
    _fresh(admin_conninfo, places, empty_cluster=empty_cluster)
    # The proof is classified before anything is written, so a damaged log changes nothing.
    log_key = bytes.fromhex(v.keys()["log_key"])
    archive_log = _source(v, "log/log.bin", m["parts"]["log/log.bin"])
    restore_id = new_id()
    decision = _decide(restore_id, log_key, tenant=m["tenant_id"], surviving=surviving, owner=owner,
                       archive_log=archive_log,
                      archive_last=m["log"]["last"], replica_log=replica_log, instance=m["instance"],
                      signing_public=v.kit_signing_public_key, targets=targets)
    os.makedirs(data_dir, mode=0o700, exist_ok=empty_cluster)
    _load(v, admin_conninfo, places, pg_bin, restore_id, credentials, hook)
    hook("restore.after_load")
    gap = _canonical_gap(_dt.datetime.fromisoformat(m["cut_at"]), gap_end) if gap_end is not None else None
    return _stage_loaded(core_conninfo, places, restore_id, m["cut_at"], decision,
                        fault_class=fault_class, gap=gap, credentials=credentials,
                        replica_log_socket=replica_log_socket, hook=hook, trace=trace, stage_only=stage_only)


def _offer(basis):
    """The replica's continuity offer, without the owner's answer about the local log beside it."""
    return {k: v for k, v in (basis or {}).items() if k != "local_log"} or None


def _answered(basis):
    """The recorded answer about the surviving local log, as it is stored beside an offer."""
    return {k: v for k, v in (basis or {}).items() if k == "local_log"}



def _stage_archive_at_source(v: archive.Validated, *, admin_conninfo: str, core_conninfo: str,
                             data_dir: str, pg_bin: str, surviving: bytes,
                             expected_head: int, expected_head_digest: str,
                             hook: Callable[[str], None] = lambda _: None) -> dict:
    """Load and finalize a proven archive inside a caller-owned private stage.

    The caller owns the custody and provenance of the original writer's log,
    checks all available heads and markers, and binds this archive to the
    pre-attempt journal. This function has no authority to publish the stage.
    """
    m = v.manifest
    places = Places(data_dir)
    _fresh(admin_conninfo, places, empty_cluster=True)
    proof = _prove(bytes.fromhex(v.keys()["log_key"]), _source(v, "log/log.bin", m["parts"]["log/log.bin"]), surviving,
                   _SourceHead(expected_head, expected_head_digest), archive_last=m["log"]["last"])
    if (not proof.proven or not proof.frames or len(proof.frames) != expected_head
            or hashlib.sha256(proof.frames[-1]).hexdigest() != expected_head_digest):
        raise UpmsError("restore_incomplete", step="prepare", reason="source_head_mismatch")
    os.makedirs(data_dir, mode=0o700, exist_ok=True)
    credentials = creds.CredentialPlaces(os.path.join(data_dir, "restore-owner"),
                                         os.path.join(data_dir, "credentials"))
    restore_id = new_id()
    archive._write_file(os.path.join(data_dir, SOURCE_STAGE_MARKER), restore_id.encode("ascii"))
    creds._fsync_dir(data_dir)
    _load(v, admin_conninfo, places, pg_bin, restore_id, credentials, hook, source_stage=True)
    hook("restore.after_load")
    _stage_loaded(core_conninfo, places, restore_id, m["cut_at"], _Decision(restore_id, m["tenant_id"], proof, None),
                 fault_class="corruption", hook=hook, stage_only=True)
    return _complete(core_conninfo=core_conninfo, places=places, restore_id=restore_id, hook=hook,
                     source_stage=True)



def _canonical_gap(cut_time, end):
    # A restoring host may report an earlier time than the cut's source host.
    return Range(cut_time, end if end > cut_time else None, "[)")


def _stage_loaded(core_conninfo, places, restore_id, cut_at, decision, *, fault_class,
                 gap=None, credentials=None, replica_log_socket=None, hook=lambda _: None, trace=None,
                 stage_only=False):
    """Publish the authenticated log and leave a resumable serve gate after the load."""
    if type(decision) is not _Decision or decision.restore_id != restore_id:
        raise UpmsError("restore_incomplete", step="prepare", reason="source_head_mismatch")
    now = _now()
    cut_time = _dt.datetime.fromisoformat(cut_at)
    with connect(core_conninfo, autocommit=True) as c, c.transaction():
        loaded = c.execute("SELECT 1 FROM upms_meta.restore_state WHERE restore_id = %s AND tenant_id = %s"
                           " AND state = 'loading' FOR UPDATE", (restore_id, decision.tenant)).fetchone()
        proof, basis = decision.proof, decision.basis
        if loaded is None or proof is None:
            raise UpmsError("restore_incomplete", step="prepare", reason="source_head_mismatch")
        decision.proof = None
        local = rl.FileLogCopy.open_local(places.log)
        local.replace_from(1, proof.frames)
        interval = None if proof.proven else Range(cut_time, max(now, cut_time + _dt.timedelta(microseconds=1)), "[)")
        c.execute("UPDATE upms_meta.restore_state SET state = %s, proof = %s, unproven_interval = %s,"
                  " log_head = %s, log_source = %s, fault_class = %s, gap_interval = %s,"
                  " continuity_candidate = %s, replica_log_socket = coalesce(%s, replica_log_socket)"
                  " WHERE restore_id = %s",
                  ("replaying" if proof.proven else "closed_unproven",
                   "proven" if proof.proven else "unproven", interval, len(proof.frames), proof.source,
                   fault_class, gap, Jsonb(basis) if basis else None, replica_log_socket, restore_id))
    # The load has completed: the pending credentials replace the provisioned ones, owner
    # first, before any prompt of step 2 (§14.7). A stop in between is completed by start-up.
    if credentials is not None and not stage_only:
        creds.complete_renames(credentials, restore_id, after_owner=lambda: hook("restore.mid_credential_rename"),
                               trace=trace)
    hook("restore.after_proof")
    if not proof.proven:
        return {"state": "restore_unproven", "restore_id": restore_id,
                "interval": [cut_at, now.isoformat()], "log_source": proof.source,
                "heads": proof.heads}
    if stage_only:
        return {"state": "replaying", "restore_id": restore_id}
    return _complete(core_conninfo=core_conninfo, places=places, restore_id=restore_id, hook=hook)


def acknowledge_unproven(restore_id: str, *, core_conninfo: str, data_dir: str,
                         confirm_warning: Callable[[str], bool], auth: creds.Authenticator,
                         owner_credential: bytes, hook: Callable[[str], None] = lambda p: None,
                         cfg=None) -> dict:
    """``upms restore acknowledge-unproven``, by the owner's re-authenticated direct entry: shown
    core 6.29 §12.7's warning, the owner opens the instance under containment (§14.4 step 2,
    §14.6). Nothing changes unless the credential is the owner's and the warning is confirmed."""
    places = Places(data_dir, cfg.key_store if cfg else None)
    with connect(core_conninfo, autocommit=True) as c:
        row = c.execute("SELECT state, cut_at, tenant_id, archive_id, proof FROM upms_meta.restore_state WHERE restore_id = %s",
                        (restore_id,)).fetchone()
        if row is None or row[0] not in ("closed_unproven", "replaying") or row[3] is None:
            raise UpmsError("plan_invalid", reason="no_unproven_restore")
        owner_entry(auth, owner_credential, conninfo=core_conninfo,
                    kms=crypto.LocalKeyStore(places.keys, create=False), tenant_id=row[2])
        if not confirm_warning(WARNING.format(archive_time=utc(row[1]))):
            return {"state": "restore_unproven", "restore_id": restore_id}
        if row[4] != "unproven":
            raise UpmsError("plan_invalid", reason="no_unproven_restore")
        if row[0] == "closed_unproven" and c.execute(
                "UPDATE upms_meta.restore_state SET state = 'replaying', acknowledged_at = clock_timestamp()"
                " WHERE restore_id = %s AND state = 'closed_unproven'", (restore_id,)).rowcount != 1:
            raise UpmsError("plan_invalid", reason="no_unproven_restore")
    return _complete(core_conninfo=core_conninfo, places=places, restore_id=restore_id, hook=hook)


def attest_continuity(restore_id, *, cfg, core_conninfo, auth, owner_credential,
                      candidate_digest, answer, hook=lambda _: None, remote=None):
    from .restore_command import refresh_continuity

    places = Places(cfg.data_dir, cfg.key_store)
    owner = owner_entry(auth, owner_credential, conninfo=core_conninfo,
                        kms=crypto.LocalKeyStore(places.keys, create=False), tenant_id=cfg.tenant)
    with connect(core_conninfo, autocommit=True) as conn:
        row = conn.execute("SELECT continuity_candidate, state, log_head, proof FROM upms_meta.restore_state"
                           " WHERE tenant_id = %s AND restore_id = %s", (cfg.tenant, restore_id)).fetchone()
        offer = _offer(row[0]) if row is not None else None
        if offer is None or continuity_digest(offer) != candidate_digest:
            raise UpmsError("revision_conflict", reason="continuity_candidate")
        if row[1] == "replaying" and row[3] == "proven" and answer == "yes":
            return _complete(core_conninfo=core_conninfo, places=places, restore_id=restore_id, hook=hook,
                             remote=remote)
        if row[1] != "closed_unproven":
            raise UpmsError("revision_conflict", reason="continuity_candidate")
        fresh = refresh_continuity(cfg, conn, offer)
        if continuity_digest(fresh) != candidate_digest:
            conn.execute("UPDATE upms_meta.restore_state SET continuity_candidate = %s WHERE restore_id = %s"
                         " AND tenant_id = %s AND state = 'closed_unproven'", (Jsonb({**fresh, **_answered(row[0])}), restore_id, cfg.tenant))
            raise UpmsError("revision_conflict", reason="continuity_candidate")
        basis = {**offer, "attestation": answer}
    if remote is None:
        remote = restore_remote(core_conninfo, cfg.tenant, restore_id)
    c, _, log, ops = instance(core_conninfo, cfg.data_dir, cfg.tenant, restoring=True, cfg=cfg)
    try:
        # Before replay, the selected prefix can require an extra copy. Only replay
        # can discharge a requirement that the cut already records.
        entries = log.entries()
        enabled = (_replica_mode(c._connection(), cfg.tenant)
                   or _replica_mode(c._connection(), cfg.tenant, entries[:row[2]]))
        _bind_restore_copy(log, remote, enabled)
        # The attestation authorizes replay. Its own commit must not run startup resolution
        # on the source prefix before restore has classified the historical outcomes.
        decisions = ops.log.resolved()
        ops.unresolved.update(e.position for e in entries
                              if e.body["kind"] in rl.OPERATION_KINDS and e.position not in decisions
                              and e.body["replayable_state"].get("kind") != "attest_continuity")
        result = ops.run(principal=owner, request_id=f"continuity:{restore_id}:{candidate_digest}", operation="attestation",
                         args={"kind": "attest_continuity", "restore_id": restore_id, "basis": basis})
        if result.outcome != "committed":
            raise UpmsError(result.result.get("error", "plan_invalid"))
        hook("restore.after_continuity_record")
        if answer != "yes" or not basis["eligible"]:
            return {"state": "restore_unproven", "restore_id": restore_id}
        c._connection().execute(
            "UPDATE upms_meta.restore_state SET state = 'replaying', proof = 'proven',"
            " unproven_interval = NULL, log_source = 'replica' WHERE restore_id = %s", (restore_id,))
    finally:
        c.close()
    return _complete(core_conninfo=core_conninfo, places=places, restore_id=restore_id, hook=hook, remote=remote)


def continuity_digest(basis):
    from .canonical import dumps

    return hashlib.sha256(dumps(basis)).hexdigest()


def restore_remote(conninfo, tenant, restore_id):
    from .replica_log import LogClient

    with connect(conninfo, autocommit=True) as conn:
        row = conn.execute("SELECT replica_log_socket FROM upms_meta.restore_state WHERE restore_id = %s"
                           " AND tenant_id = %s", (restore_id, tenant)).fetchone()
    return LogClient(row[0]) if row and row[0] else None


def _replica_mode(conn, tenant, entries=()):
    cfg = backup.current_config(conn, tenant)
    revision, enabled = (cfg["revision_no"], cfg["replica_enabled"]) if cfg else (0, False)
    committed = {e.body["decides"] for e in entries if e.body["kind"] == "commit"}
    for entry in entries:
        if entry.body["kind"] == "backup_config" and entry.position in committed:
            state = entry.body["replayable_state"]
            if state["revision_no"] > revision:
                revision, enabled = state["revision_no"], state["replica_enabled"]
    return enabled


def _bind_restore_copy(log, remote, enabled):
    if not enabled:
        log.configure_offsite(None)
        return
    if remote is None:
        raise UpmsError("recovery_log_unavailable", copy="offsite", reason="not_configured")
    if log.offsite is not remote:
        remote.sync()
        frames = remote.frames()
        if frames != log.local.frames()[:len(frames)]:
            raise rl.PositionConflict(len(frames))
        log.configure_offsite(remote, verified_head=len(frames))


def utc(at):
    return at.astimezone(_dt.timezone.utc).isoformat()


class Continuity:
    """The owner observation is durable even when the answer leaves the instance closed."""

    @staticmethod
    def validate(args):
        basis = args.get("basis")
        if (set(args) != {"kind", "restore_id", "basis"} or not is_id(args["restore_id"])
                or not isinstance(basis, dict) or basis.get("attestation") not in ("yes", "unknown")
                or set(basis) != {"attestation", "position", "time", "markers", "unreachable", "warning",
                                  "head_digest", "eligible"}):
            raise UpmsError("plan_invalid", reason="continuity_attestation")
        return args

    @staticmethod
    def prepare(conn, tenant, state):
        row = conn.execute("SELECT continuity_candidate FROM upms_meta.restore_state WHERE restore_id = %s"
                           " AND tenant_id = %s AND state = 'closed_unproven'",
                           (state["restore_id"], tenant)).fetchone()
        if row is None or _offer(row[0]) != {k: v for k, v in state["basis"].items() if k != "attestation"}:
            raise UpmsError("revision_conflict", reason="continuity_candidate")
        return Prepared(state, [], [], {}, backup._personal_scope(conn, tenant))

    @staticmethod
    def apply(txn, entry):
        state = entry["replayable_state"]
        digest = continuity_digest({k: v for k, v in state["basis"].items() if k != "attestation"})
        if txn.conn.execute("SELECT 1 FROM canonical.restore_continuity WHERE restore_id = %s AND tenant_id = %s"
                            " AND candidate_digest = %s", (state["restore_id"], txn.tenant_id, digest)).fetchone() is None:
            txn.insert("restore_continuity", {"restore_id": state["restore_id"],
                                             "candidate_digest": digest,
                                             "attesting_principal": entry["request_binding"]["principal"],
                                             "observed_at": entry["time"], "basis": Jsonb(state["basis"])})


# ==================================================================== steps 3 and 4

class _SourceStageCommitter(Committer):
    opening_schema = False

    def __init__(self, conninfo, tenant, kms, request_key, restore_id):
        super().__init__(conninfo, tenant, kms, request_key, restoring=True)
        self.restore_id = restore_id

    def require_schema(self, conn: psycopg.Connection) -> None:
        migrate.require_current(conn, _source_stage_registry())
        admissible = conn.execute(
            "SELECT 1 FROM upms_meta.restore_state WHERE restore_id = %s AND tenant_id = %s"
            " AND archive_id IS NOT NULL AND state = 'replaying' AND proof = 'proven'"
            " AND log_source = 'surviving_in_place' AND replica_log_socket IS NULL",
            (self.restore_id, self.tenant_id)).fetchone()
        if admissible is None:
            raise UpmsError("restore_incomplete", step="replay", reason="source_stage_required")


def instance(core_conninfo: str, data_dir: str, tenant_id: str, *, restoring: bool = False,
             cfg: Config | None = None, places: Places | None = None, remote=None, hook=None,
             _source_restore_id: str | None = None):
    """The restored instance's committer, key store, log and log-first operations."""
    places = places or Places(data_dir)
    if cfg is not None and (cfg.data_dir != data_dir or cfg.tenant != tenant_id):
        raise ValueError("configuration does not name this instance")
    kms = crypto.LocalKeyStore(cfg.key_store if cfg else places.keys, create=False)
    log_key = kms.get_secret(LOG_KEY_SECRET)
    request_key = derive_request_key(log_key)
    if _source_restore_id is None:
        committer = Committer(core_conninfo, tenant_id, kms, request_key, restoring=restoring)
    else:
        if not restoring or cfg is not None or remote is not None:
            raise ValueError("source-version replay requires a private restore stage")
        committer = _SourceStageCommitter(core_conninfo, tenant_id, kms, request_key, _source_restore_id)
    committer.acquire()
    try:
        local = rl.FileLogCopy.open_local(cfg.local_log if cfg else places.log)
        local_frames = local.frames()
        if remote is not None:
            remote.sync()
            frames = remote.frames()
            if frames != local_frames[:len(frames)]:
                raise rl.PositionConflict(len(frames))
        log = rl.RecoveryLog(log_key, local, remote, known=rl.floor(committer._connection(), tenant_id))
        ops = LoggedOperations(committer, log, handlers(tenant_id, committer=committer, hook=hook))
    except BaseException:
        committer.close()
        raise
    return committer, kms, log, ops


def handlers(tenant_id: str, *, committer=None, store=None, hook=None) -> dict:
    from .deletion import Attestation, Operation
    from .lifecycle import Barrier
    from .scope_controls import RestrictionTag, ScopeConfig

    return {**backup.handlers(tenant_id), "permission_revision": PermissionRevision(),
            "scope_config": ScopeConfig(), "restriction_tag": RestrictionTag(),
            **{kind: Operation(kind, committer) for kind in
               ("deletion_barrier", "deletion_schedule", "deletion_cancel")},
            **{kind: Barrier(kind, tenant_id, committer, store, hook) for kind in ("correction", "redaction")},
            "session_grant": SessionGrant(), "attestation": Attestation(tenant_id),
            "restore": RestoreRecord(), "restore_resolution": RestoreResolution(),
            "restore_review": RestoreReview(committer)}


def _complete(*, core_conninfo: str, places: Places, restore_id: str, hook, remote=None, scratch=False,
              source_stage=False) -> dict:
    if source_stage and (scratch or remote is not None):
        raise ValueError("source-version replay requires stage-local production finalization")
    # A test restore has its own report and no instance that waits.
    with nullcontext() if scratch else _paused_by_a_block(restore_id, database_only=True):
        return _complete_replay(core_conninfo, places, restore_id, hook, remote, scratch, source_stage)


def _complete_replay(core_conninfo, places, restore_id, hook, remote, scratch, source_stage):
    with connect(core_conninfo, autocommit=True) as c:
        st = c.execute("SELECT tenant_id, archive_id, cut, cut_at, proof, unproven_interval, log_head,"
                       " acknowledged_at, state, credentials_replaced, fault_class, gap_interval, started_at,"
                       " continuity_candidate"
                       " FROM upms_meta.restore_state"
                       " WHERE restore_id = %s", (restore_id,)).fetchone()
    tenant, archive_id, cut, cut_at, proof, interval, head, acknowledged_at, state, replaced, fault, gap, started, offered = st
    if state != "replaying":
        raise UpmsError("plan_invalid", reason="restore_not_replaying")
    step_3 = nullcontext if scratch else partial(_paused_by_a_block, restore_id)
    with step_3():
        if remote is None and not scratch and not source_stage:
            remote = restore_remote(core_conninfo, tenant, restore_id)
        committer, _kms, log, ops = instance(core_conninfo, places.data_dir, tenant, restoring=True,
                                            places=places, hook=hook,
                                            _source_restore_id=restore_id if source_stage else None)
    try:
        conn = committer._connection()

        def bind_copy():
            if source_stage:
                if _replica_mode(conn, tenant):
                    raise UpmsError("restore_incomplete", step="replay", reason="stage_requires_offsite")
            elif not scratch:
                _bind_restore_copy(log, remote, _replica_mode(conn, tenant))

        if source_stage:
            # Require every archived configuration and every logged proposal
            # to be archives-only. A later disable cannot discharge an earlier
            # off-site obligation during replay.
            protected = conn.execute("SELECT 1 FROM canonical.backup_config"
                                     " WHERE tenant_id = %s AND replica_enabled IS NOT FALSE LIMIT 1",
                                     (tenant,)).fetchone()
            if protected or any(e.body["kind"] == "backup_config"
                                and e.body["replayable_state"].get("replica_enabled") is not False
                                for e in log.entries()):
                raise UpmsError("restore_incomplete", step="replay", reason="stage_requires_offsite")
        hook("restore.before_log_apply")
        with step_3():
            report = replay(ops, restore_id, head, before_decision=bind_copy)
        gaps = report.pop("replacements_not_recovered")
        if source_stage and (ops.contained or report["missing_references"] or gaps):
            raise UpmsError("restore_incomplete", step="replay", reason="source_state_unproved")
        hook("restore.after_replay")
        with step_3():
            purged = _purge_tombstoned(committer, places)
        if scratch:
            return {**report, "purged_payloads": purged}
        hook("restore.after_purge")
        with step_3():
            # Replay wrote the barriers with their entries. They hold once no older send is left open.
            older = release.settle_exited(committer, [s for s, in conn.execute(
                "SELECT scope_id FROM canonical.scope WHERE tenant_id = %s", (tenant,))])
            if older.left != 0:                 # one may still go out, or nobody could look
                raise UpmsError("restore_incomplete", restore_id=restore_id)
        if gap is None and archive_id is not None:
            gap = Range(cut_at, None, "[)")
        owner = backup._owner(conn, tenant)
        found = conn.execute("SELECT basis FROM canonical.restore_continuity WHERE restore_id = %s AND tenant_id = %s"
                             " ORDER BY commit_position DESC LIMIT 1",
                             (restore_id, tenant)).fetchone()
        args = {"restore_id": restore_id, "archive_id": archive_id, "cut": cut,
                "cut_at": utc(cut_at), "log_position_applied": log.head,
                "proof": "proven" if proof == "proven" else "unproven_acknowledged",
                "unproven_interval": interval_json(interval),
                "acknowledged_at": None if acknowledged_at is None else utc(acknowledged_at),
                "unresolved_entries": report["unresolved_entries"],
                "missing_references": report["missing_references"],
                "credentials_replaced": replaced, "fault_class": fault, "gap_interval": interval_json(gap),
                "custody_at": utc(started),
                "continuity": {**(found[0] if found else {}), **_answered(offered)} or None}
        if gaps:
            args["replacements_not_recovered"] = gaps
        # A crash after the operation append (or its canonical commit) retries the same binding.
        entries = log.entries()[head:]
        for entry in entries:
            if entry.body["kind"] == "restore" and entry.body["replayable_state"]["restore_id"] == restore_id:
                args = entry.body["replayable_state"]
                break
        bind_copy()
        r = ops.run(principal=owner, request_id="restore:" + restore_id, operation="restore", args=args)
        if r.outcome != "committed":
            raise UpmsError("plan_invalid", reason="restore_record_refused", detail=r.result.get("error"))
        hook("restore.after_record")
        with connect(core_conninfo, autocommit=True) as c:
            c.execute("UPDATE upms_meta.restore_state SET state = 'open' WHERE restore_id = %s", (restore_id,))
        return {"state": "open", "restore_id": restore_id, "proof": args["proof"],
                "unresolved_entries": report["unresolved_entries"],
                "contained_scopes": sorted(ops.contained),
                "missing_references": report["missing_references"], "applied": report["applied"],
                "decided": report["decided"], "purged_payloads": purged}
    finally:
        committer.close()


def _row_for(conn, tenant: str, binding: dict):
    return conn.execute("SELECT outcome, result_ref FROM canonical.idempotency WHERE tenant_id = %s"
                        " AND principal = %s AND request_ref = %s",
                        (tenant, binding["principal"], bytes.fromhex(binding["request_ref"]))).fetchone()


def _recreate_row(txn: Txn, entry: dict, decision: dict, restore_id: str) -> None:
    """The idempotency row of a decided entry, from its request binding and the decision's
    terminal receipt; a result record that did not survive becomes a receipt (§14.4 step 3)."""
    b = entry["request_binding"]
    if _row_for(txn.conn, txn.tenant_id, b) is not None:
        return
    kind = decision["kind"]
    if kind == "commit":
        outcome, result_ref = "committed", decision["result_ref"]
        receipt = {"outcome": "committed", "result_ref": result_ref, "created": decision.get("created", [])}
        error = None
    elif kind == "void":
        outcome, result_ref = "void", decision["receipt"]["result_ref"]
        error = decision["receipt"]["error"]
        receipt = {"outcome": "void", "error": error, "result_ref": result_ref,
                   "identities": decision["receipt"].get("identities", {})}
    else:
        outcome, result_ref = "dispositioned", decision["receipt"]["result_ref"]
        error = None
        receipt = {"outcome": "dispositioned", "error": "unresolved_historical",
                   "dispositioned_by": decision["resolution"], "result_ref": result_ref}
    if not is_id(result_ref):
        raise rl.LogError("a decision's receipt names an invalid result identity")
    present = txn.conn.execute("SELECT 1 FROM canonical.result_record WHERE result_id = %s",
                               (result_ref,)).fetchone()
    if present is None:
        txn.insert("result_record", {"result_id": result_ref, "operation": entry["kind"], "outcome": outcome,
                                     "error_code": error, "sealed": None,
                                     "missing_since_restore": restore_id, "receipt": receipt})
    txn.insert("idempotency", {"principal": b["principal"], "request_ref": bytes.fromhex(b["request_ref"]),
                               "operation": entry["kind"], "request_digest": bytes.fromhex(b["request_digest"]),
                               "outcome": outcome, "result_ref": result_ref,
                               "log_position": entry["position"]})


_REF_TABLES = (("scope", "scope_id"), ("record", "revision_id"), ("record", "logical_id"),
               ("result_record", "result_id"), ("principal", "principal_id"), ("session", "session_id"))


def _exists(conn, ref: str) -> bool:
    return any(conn.execute(f"SELECT 1 FROM canonical.{t} WHERE {c} = %s LIMIT 1", (ref,)).fetchone()
               for t, c in _REF_TABLES)


def outcome_conflicts(row, decision):
    kind = decision["kind"]
    outcome = {"commit": "committed", "void": "void", "disposition": "dispositioned"}[kind]
    expected = decision.get("result_ref") if kind == "commit" else decision["receipt"].get("result_ref")
    return row[0] != outcome or row[1] != expected


def replay(ops: LoggedOperations, restore_id: str, head: int, *, before_decision=lambda: None) -> dict:
    """Step 3 over the log's first ``head`` entries, in position order (§14.4 step 3)."""
    committer, log = ops.committer, ops.log
    entries = log.entries()[:head]
    decisions = {e.body["decides"]: e.body for e in entries if e.body["kind"] in rl.DECISION_KINDS}
    unresolved: list[int] = []
    conditions: dict[int, str] = {}         # why no outcome can be established: what the entry's row shows
    missing: list[dict] = []
    replacements: list[dict] = []
    restriction_tags: dict[str, set[str]] = {}
    applied = decided = 0

    def leave(body: dict, condition: str) -> None:
        unresolved.append(body["position"])
        conditions[body["position"]] = condition
        ops.unresolved.add(body["position"])
        ops.contained.setdefault(entry_scope(body), body["position"])

    def references(body):
        conn = committer._connection()
        state = body["replayable_state"]
        replacement = state.get("replacement") if body["kind"] == "redaction" else None
        if replacement:
            replacements.append({"position": body["position"], "ref": replacement,
                                 "control": body["allocated_ids"][0]})
        if body["kind"] == "restriction_tag":
            restriction_tags.setdefault(state["target"], set()).add(state["tag"])
        for ref in body.get("needed_refs", []):
            if isinstance(ref, str) and ref != replacement and not _exists(conn, ref):
                missing.append({"position": body["position"], "ref": ref})

    from . import secondary_custody

    def record_custody(txn, history):
        current = secondary_custody.latest(txn.conn, txn.tenant_id)
        for binding in history:
            if current is None or binding["epoch"] > current[0]:
                secondary_custody.record(txn, binding)

    for e in entries:
        b = e.body
        if b["kind"] not in rl.OPERATION_KINDS:
            continue
        handler = ops.handlers.get(b["kind"])
        d = decisions.get(b["position"])
        state = b.get("replayable_state")
        if not isinstance(state, dict):
            raise rl.LogError(reason="invalid_chain")
        if history := state.get("secondary_history"):
            if not isinstance(history, list) or not all(secondary_custody.valid(item) for item in history):
                raise _cannot_apply(e.position, b["kind"])
            committer.internal(lambda txn: record_custody(txn, history))
            b = secondary_custody.without_history(b)
        if d is None:
            # A prior interrupted attempt may have recovered this entry's decision outside the source prefix.
            recovered = log.resolved().get(b["position"])
            if recovered is not None:
                before_decision()
                log.flush_pending(through=recovered.position)
                d = recovered.body
        row = _row_for(committer._connection(), committer.tenant_id, b["request_binding"])
        if d is not None and row is not None and outcome_conflicts(row, d):
            leave(b, "conflict")
            continue
        if d is None:
            conn = committer._connection()
            row = conn.execute("SELECT outcome, result_ref, commit_position FROM canonical.idempotency"
                               " WHERE tenant_id = %s AND log_position = %s",
                               (committer.tenant_id, b["position"])).fetchone()
            if row is None:
                leave(b, "absent")              # its outcome cannot be established (SC-D442-01)
                continue
            if row[0] == "committed" and handler is None:
                raise _cannot_apply(b["position"], b["kind"])    # a known outcome (F-R6R-04)
            try:
                stored = committer.open_result(conn, row[1])
            except (UpmsError, ValueError, InvalidTag, crypto.ScopeKeyAbsent) as error:
                _raise_passing(error)
                leave(b, "damaged")
                continue
            code = stored.get("error")
            if row[0] == "void" and code not in VOID_REASON or \
                    row[0] == "dispositioned" and not isinstance(stored.get("dispositioned_by"), int):
                leave(b, "damaged")             # a damaged row contains the scope
                continue
            before_decision()
            ops._decide(b, CommitResult(row[2], row[0], stored, True, row[1]), None)
            decided += 1
            if row[0] == "committed":
                try:
                    committer.internal(lambda txn: handler.apply_decided(txn, b))
                except (UpmsError, psycopg.Error) as error:
                    _raise_passing(error)
                    raise _cannot_apply(b["position"], b["kind"]) from None
                ops._after_commit(b, CommitResult(row[2], "committed", stored, True, row[1]), None)
                references(b)
            continue
        if d["kind"] == "commit" and handler is None:
            raise _cannot_apply(b["position"], b["kind"])
        try:
            if d["kind"] == "commit":
                committer.internal(lambda txn: (handler.apply_decided(txn, b),
                                                _recreate_row(txn, b, d, restore_id)))
                applied += 1
                # A committed resolution without the disposition it implies gets it (SC-D445-01).
                ops._after_commit(b, CommitResult(d.get("canonical_position"), "committed", {}, True,
                                                  d.get("result_ref")), None)
                references(b)
            else:
                committer.internal(lambda txn: _recreate_row(txn, b, d, restore_id))
        except (UpmsError, psycopg.Error) as error:
            _raise_passing(error)
            raise _cannot_apply(b["position"], b["kind"]) from None
    # An entry a later resolution in this log dispositioned is no longer unresolved.
    unresolved = [p for p in unresolved if p in ops.unresolved]
    from .restore_coverage import replacement_needed

    conn, tenant = committer._connection(), committer.tenant_id
    gaps = []
    for gap in replacements:
        if replacement_needed(conn, tenant, gap["control"], gap["ref"]):
            tags = restriction_tags.get(gap["ref"])
            gaps.append(dict(gap, restriction_tags=sorted(tags)) if tags else gap)
    return {"unresolved_entries": unresolved, "conditions": conditions, "missing_references": missing,
            "applied": applied, "decided": decided, "replacements_not_recovered": gaps}


def _purge_tombstoned(committer: Committer, places: Places) -> int:
    """Tombstones purge restored payloads before serving (§14.4 step 3)."""
    with connect(committer.conninfo, autocommit=True) as c:
        refs = [r[0] for r in c.execute(
            "SELECT DISTINCT e.payload_ref FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
            " JOIN canonical.tombstone t ON t.tenant_id = e.tenant_id"
            " AND t.logical_or_revision_id IN (e.revision_id, r.logical_id)"
            " WHERE e.tenant_id = %s", (committer.tenant_id,))]
    with payload_io(), closing(ObjectStore(places.objects)) as store:
        return sum(1 for ref in refs if store.remove(parse_payload_ref(ref)[0]))


# ==================================================================== kind ``restore`` (step 4)

def _tenant_owner(conn, tenant: str) -> str | None:
    return backup._owner(conn, tenant)


def _require_owner(conn, principal: str) -> None:
    row = conn.execute("SELECT tenant_id, principal_kind FROM canonical.principal WHERE principal_id = %s",
                       (principal,)).fetchone()
    if row is None or row[1] != "human" or _tenant_owner(conn, row[0]) != principal:
        raise UpmsError("forbidden")


def owner_entry(auth: creds.Authenticator, credential: bytes, *, conninfo: str, kms, tenant_id: str) -> str:
    """The owner's re-authenticated direct entry for one command (reading R-25): ``credential``
    must authenticate **the command's target instance**, through that instance's start-up gate,
    as the tenant's human owner. After a restore that is the new owner credential (§14.7 "What it
    establishes").

    Instances restored from one archive keep every tenant and principal identity, so identities
    cannot tell them apart (F-R6A6A-01). The binding is the target's own server key and
    database: the gate must hold the target's server key, and the credential must verify
    against the target's stored hashes under that key, as the same principal the gate found.
    Anything else is ``unauthenticated``, before anything changes."""
    try:
        key = creds.server_key(kms)
    except (UpmsError, crypto.KmsUnavailable):
        raise UpmsError("unauthenticated") from None
    if not auth.holds(key):
        raise UpmsError("unauthenticated")
    principal = auth.authenticate(credential)
    with connect(conninfo, autocommit=True) as c:
        if _verified_owner(c, key, credential, tenant_id) != principal:
            raise UpmsError("unauthenticated")
    return principal


def _verified_owner(conn, server_key: bytes, credential: bytes, tenant_id: str) -> str:
    """The tenant's human owner, whose stored hash in this instance ``credential`` matches."""
    principal = authz.authenticate(conn, server_key, credential)
    _require_owner(conn, principal)
    if backup_tenant(conn, principal) != tenant_id:
        raise UpmsError("forbidden")
    return principal


def _interval(v):
    return None if v is None else Range(_dt.datetime.fromisoformat(v[0]),
                                        _dt.datetime.fromisoformat(v[1]) if v[1] is not None else None, "[)")


def interval_json(value):
    return None if not value else [utc(value.lower), utc(value.upper) if value.upper is not None else None]


def _credentials_value(v) -> bool:
    """``credentials_replaced``: the time and the principal identities, nothing else (§14.7)."""
    return isinstance(v, dict) and set(v) == {"at", "principals"} and isinstance(v["at"], str) \
        and isinstance(v["principals"], list) and all(is_id(p) for p in v["principals"])


class RestoreRecord:
    """The restore record of §14.4 step 4, as a log-first operation of kind ``restore``.

    Its replayable state is the record itself (identities, positions, the proof, the
    unresolved entries and the missing references; no content), so a later restore that
    replays this entry recreates the record and its containment."""

    kind = "restore"
    _FIELDS = {"restore_id", "archive_id", "cut", "cut_at", "log_position_applied", "proof",
               "unproven_interval", "acknowledged_at", "unresolved_entries", "missing_references",
               "credentials_replaced"}
    _ASSEMBLY_FIELDS = {"fault_class", "gap_interval", "custody_at", "continuity"}

    def validate(self, args: dict) -> dict:
        fields = args.keys() - {"replacements_not_recovered"}
        if fields not in (self._FIELDS, self._FIELDS | self._ASSEMBLY_FIELDS) or not is_id(args["restore_id"]) \
                or args["proof"] not in ("proven", "unproven_acknowledged") \
                or (args["proof"] == "unproven_acknowledged") != (args["unproven_interval"] is not None) \
                or not all(isinstance(p, int) for p in args["unresolved_entries"]) \
                or (args["archive_id"] is not None and not _credentials_value(args["credentials_replaced"])) \
                or args.get("fault_class", FAULT_CLASS) not in FAULT_CLASSES:
            raise UpmsError("plan_invalid", reason="restore_record")
        return dict(args)

    def authorize(self, conn, principal: str, state: dict) -> None:
        _require_owner(conn, principal)

    def prepare(self, conn, principal: str, state: dict) -> Prepared:
        tenant = conn.execute("SELECT tenant_id FROM canonical.principal WHERE principal_id = %s",
                              (principal,)).fetchone()[0]
        return Prepared(replayable_state=state, allocated_ids=[state["restore_id"]], needed_refs=[],
                        preconditions={}, result_scope=backup._personal_scope(conn, tenant))

    def preconditions_hold(self, conn, entry: dict) -> bool:
        return True

    def _write(self, txn: Txn, entry: dict) -> None:
        from .escalation import end_at_restore

        end_at_restore(txn)
        s = entry["replayable_state"]
        rid = s["restore_id"]
        scope = backup._personal_scope(txn.conn, txn.tenant_id)
        txn.insert("record", {"revision_id": rid, "logical_id": rid, "kind": "control", "home_scope": scope,
                              "owner": entry["request_binding"]["principal"], "schema_version": 1,
                              "source_classes": ["A"]})
        txn.insert("control", {"revision_id": rid, "control_kind": "restore", "target_refs": [],
                               "state": "applied"})
        unproven = s["proof"] == "unproven_acknowledged"
        txn.insert("restore_record", {
            "restore_id": rid, "fault_class": s.get("fault_class", FAULT_CLASS), "archive_id": s["archive_id"],
            "backup_position": s["cut"], "log_position_applied": s["log_position_applied"],
            "gap_interval": _interval(s.get("gap_interval", s["unproven_interval"])), "proof": s["proof"],
            "unproven_interval": _interval(s["unproven_interval"]),
            "acknowledged_at": s["acknowledged_at"], "missing_references": s["missing_references"],
            "unresolved_entries": s["unresolved_entries"],
            **({"replacements_not_recovered": Jsonb(s["replacements_not_recovered"])}
               if s.get("replacements_not_recovered") else {}),
            # Absent from a restore entry written before schema version 4.
            "credentials_replaced": None if s.get("credentials_replaced") is None
            else Jsonb(s["credentials_replaced"]),
            "continuity": Jsonb(s["continuity"]) if s.get("continuity") is not None else None})
        if s["archive_id"] is not None:
            txn.insert("unresolved_copy", {"restore_id": rid, "archive_time": s["cut_at"], "state": "open",
                                           "custody_at": s.get("custody_at", entry["time"])})
        if unproven:
            # §14.6: every scope contained under this restore; every earlier session ended.
            for (sid,) in txn.conn.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s",
                                           (txn.tenant_id,)).fetchall():
                txn.conn.execute("UPDATE canonical.scope SET containment = %s WHERE scope_id = %s", (rid, sid))
                txn.advance_epoch(sid, evidence=False, barrier=True)
            txn.conn.execute("UPDATE canonical.session SET ended_by_restore = %s WHERE tenant_id = %s"
                             " AND ended_by_restore IS NULL", (rid, txn.tenant_id))

    def apply_live(self, txn: Txn, entry: dict) -> dict:
        self._write(txn, entry)
        s = entry["replayable_state"]
        return {"restore_id": s["restore_id"], "proof": s["proof"],
                "unresolved_entries": s["unresolved_entries"]}

    def apply_decided(self, txn: Txn, entry: dict) -> None:
        if txn.conn.execute("SELECT 1 FROM canonical.restore_record WHERE restore_id = %s",
                            (entry["replayable_state"]["restore_id"],)).fetchone() is None:
            self._write(txn, entry)


# ==================================================================== kind ``restore_resolution``

RESOLUTION_CHOICES = ("set_aside", "reissue")
REISSUABLE = frozenset({"permission_revision", "scope_config", "restriction_tag", "session_grant",
                        "redaction", "correction", "deletion_barrier", "deletion_schedule",
                        "deletion_cancel", "backup_config", "restore_review"})


def _needs_deletion_confirmation(old):
    return old["kind"] in CONFIRMED


def _replacement_lost():
    return UpmsError("payload_unavailable", reason="reissue_replacement_lost", disposition="set_aside")


def _correction_replacement(ops, conn, state):
    from cryptography.exceptions import InvalidTag

    try:
        return ops.handlers["correction"].replacement_for_reissue(conn, state["replacement"])
    except (crypto.ScopeKeyAbsent, InvalidTag, ValueError, KeyError):
        raise _replacement_lost() from None
    except UpmsError as error:
        _raise_passing(error)
        if error.code != "payload_unavailable":
            raise
        raise _replacement_lost() from None


class RestoreResolution:
    """``upms restore resolve ⟨position⟩ --set-aside | --reissue`` (§14.4 step 3; SC-D445-01).

    An ordinary logged request R. Its canonical transaction writes R's own result and
    idempotency row, and the old request's idempotency row with outcome ``dispositioned``
    and the receipt ``unresolved_historical, dispositioned by ⟨R⟩``. After ``commit(R)``
    the old entry's ``disposition`` decision, naming R, is appended (``after_commit``).
    Neither choice records a historical outcome for the old entry. ``--reissue`` is then
    a new request by the ordinary path (``resolve``)."""

    kind = "restore_resolution"

    def __init__(self) -> None:
        self.ops: LoggedOperations | None = None

    def validate(self, args: dict) -> dict:
        if set(args) != {"position", "choice"} or not isinstance(args["position"], int) \
                or isinstance(args["position"], bool) or args["position"] < 1 \
                or args["choice"] not in RESOLUTION_CHOICES:
            raise UpmsError("plan_invalid", reason="resolution_arguments")
        return dict(args)

    def authorize(self, conn, principal: str, state: dict) -> None:
        _require_owner(conn, principal)

    def _old(self, position: int) -> dict:
        entry = self.ops.log.entry(position)
        old = entry.body if entry is not None else None
        if old is None or old["kind"] not in rl.OPERATION_KINDS or position not in self.ops.unresolved:
            raise UpmsError("plan_invalid", reason="not_restore_unresolved")
        if position in self.ops.log.resolved():
            raise UpmsError("restore_unresolved", reason="conflicting_outcome", position=position)
        return old

    def prepare(self, conn, principal: str, state: dict) -> Prepared:
        old = self._old(state["position"])
        if state["choice"] == "reissue":
            kind, original = old["kind"], old["replayable_state"]
            if kind not in REISSUABLE or (kind == "deletion_cancel" and original.get("reason_class") == "preview_changed"):
                raise UpmsError("unsupported_in_slice", reason="reissue_kind")
            if kind == "correction" and original.get("mode") == "replacement":
                _correction_replacement(self.ops, conn, original)
            if kind == "redaction":
                committer = self.ops.committer
                caller = authz.Caller(old["request_binding"]["principal"], original["actor_session"])
                try:
                    target = reads.target(conn, caller, committer.tenant_id, original["target"], payload_only=True)
                    reads._text(committer, self.ops.handlers[kind].store, target, allow_waiting=True)
                except OSError:
                    raise UpmsError("payload_unavailable", reason="payload_io") from None
                except UpmsError as error:
                    _raise_passing(error)
                    if error.code == "payload_unavailable" or (error.code == "not_found_or_unauthorized"
                            and conn.execute(
                                "SELECT 1 FROM canonical.event e WHERE e.tenant_id = %s AND e.revision_id = %s"
                                " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t"
                                " WHERE t.tenant_id = e.tenant_id AND t.logical_or_revision_id = e.revision_id)",
                                (committer.tenant_id, original["target"])).fetchone() is None):
                        raise _replacement_lost() from None
                    raise
        restore_id = next((r[0] for r in conn.execute(
            "SELECT restore_id FROM canonical.restore_record WHERE tenant_id = %s"
            " AND unresolved_entries @> %s::jsonb ORDER BY commit_position DESC",
            (backup_tenant(conn, principal), json.dumps([state["position"]])))), None)
        allocated = [new_id()] + ([new_id()] if state["choice"] == "reissue" else [])
        rs = {"old_position": state["position"], "choice": state["choice"], "restore_id": restore_id,
              "old_kind": old["kind"], "old_binding": old["request_binding"],
              "old_scope": entry_scope(old), "reissue_request": allocated[1] if len(allocated) > 1 else None}
        return Prepared(replayable_state=rs, allocated_ids=allocated, needed_refs=[],
                        preconditions={"old_has_no_row": True}, result_scope=entry_scope(old))

    def preconditions_hold(self, conn, entry: dict) -> bool:
        return True

    def _write_old(self, txn: Txn, entry: dict) -> dict:
        s = entry["replayable_state"]
        receipt = {"error": "unresolved_historical", "dispositioned_by": entry["position"],
                   "choice": s["choice"]}
        b = s["old_binding"]
        if _row_for(txn.conn, txn.tenant_id, b) is None:
            rid = entry["allocated_ids"][0]
            txn.insert("result_record", {"result_id": rid, "operation": s["old_kind"],
                                         "outcome": "dispositioned", "error_code": None,
                                         "sealed": txn.seal(rid, s["old_scope"], "result", receipt)})
            txn.insert("idempotency", {"principal": b["principal"], "request_ref": bytes.fromhex(b["request_ref"]),
                                       "operation": s["old_kind"],
                                       "request_digest": bytes.fromhex(b["request_digest"]),
                                       "outcome": "dispositioned", "result_ref": rid,
                                       "log_position": s["old_position"]})
        return receipt

    def apply_live(self, txn: Txn, entry: dict) -> dict:
        s = entry["replayable_state"]
        row = _row_for(txn.conn, txn.tenant_id, s["old_binding"])
        if row is not None:
            raise UpmsError("revision_conflict", current_revision=row[0])   # an outcome was recovered
        receipt = self._write_old(txn, entry)
        return {"old_position": s["old_position"], "choice": s["choice"], "receipt": receipt,
                "reissue_request": s["reissue_request"]}

    def apply_decided(self, txn: Txn, entry: dict) -> None:
        self._write_old(txn, entry)

    def after_commit(self, ops: LoggedOperations, entry: dict, result: CommitResult) -> None:
        """The old entry's ``disposition`` naming R, once ``commit(R)`` is durable (idempotent)."""
        s = entry["replayable_state"]
        decision = ops.log.resolved().get(s["old_position"])
        if decision is None:
            old_row = _row_for(ops.committer._connection(), ops.committer.tenant_id, s["old_binding"])
            ops.log.append({"kind": "disposition", "decides": s["old_position"],
                            "time": _now().isoformat(), "resolution": entry["position"],
                            "choice": s["choice"],
                            "receipt": {"error": "unresolved_historical", "dispositioned_by": entry["position"],
                                        "result_ref": old_row[1] if old_row else None}})
        elif decision.body["kind"] == "disposition" and decision.body["resolution"] == entry["position"]:
            ops.log.flush_pending(through=decision.position)
        ops.unresolved.discard(s["old_position"])
        ops.recontain()


def backup_tenant(conn, principal: str) -> str:
    return conn.execute("SELECT tenant_id FROM canonical.principal WHERE principal_id = %s",
                        (principal,)).fetchone()[0]


def resolve(ops: LoggedOperations, *, auth: creds.Authenticator, owner_credential: bytes, position: int,
            choice: str, request_id: str | None = None) -> dict:
    """The owner's resolution of one restore-unresolved entry, then, for ``--reissue``, the new
    request through the ordinary path. A repeated resolution of a dispositioned entry returns the
    first disposition, and logs nothing.

    Mutations and delivery are serialized (F-R6U-01). A retry can first observe a pending
    resolution or its child's fence without acquiring either lock. The instance's resolution
    lock then serializes each replay through the reissued request's delivery (reading I-50)."""
    rid, binding = request_id or f"resolve:{position}:{choice}", None
    args = {"position": position, "choice": choice}
    try:
        owner = owner_entry(auth, owner_credential, conninfo=ops.committer.conninfo, kms=ops.committer.kms,
                            tenant_id=ops.committer.tenant_id)
        binding = ops.committer.binding(owner, rid, "restore_resolution", args)
        return _resolve(ops, owner, args, binding, rid)
    except (UpmsError, psycopg.Error) as error:
        if binding is not None and is_outage(error):
            # An early failure may have interrupted a retry of either binding. Recover the child
            # identity from the committed resolution before selecting its reply.
            with connect(ops.committer.conninfo, autocommit=True) as conn:
                _require_owner(conn, owner)
                known = _known_reissue(ops, conn, binding) if choice == "reissue" else None
                if known is not None:
                    old, principal, nid, ref, entry = known
                    unlogged = None
                    if entry is None:
                        with suppress(UpmsError):       # A conflicting child cannot prove this reply.
                            unlogged = _unlogged_reissue(ops.committer, conn, old["kind"], principal, ref)
            if known is not None:
                if entry is None:
                    if unlogged is not None:
                        child, _ = unlogged
                        with ops._reply_errors(child, nid):
                            raise
                    _reissued_fence(ops, position, binding)
                    raise
                with ops._reply_errors(entry["request_binding"], nid, entry["replayable_state"].get("transmitter")):
                    raise
            with ops._reply_errors(binding, rid):
                raise
        if binding is not None and choice == "reissue" and isinstance(error, UpmsError) and (
                error.code == "recovery_log_unavailable"):
            _reissued_fence(ops, position, binding)
        raise


def _known_reissue(ops, conn, binding):
    parent, _ = ops._reply_entry(conn, binding, committed_only=True)
    if parent is not None and (decision := ops._decision(parent)) is not None and decision.body["kind"] == "commit":
        return _reissue_entry(ops, parent["position"])
    return None


def _resolve(ops: LoggedOperations, owner, args, binding, rid) -> dict:
    ops._retry_pending(binding, rid)
    if args["choice"] == "reissue":
        with connect(ops.committer.conninfo, autocommit=True) as conn:
            known = _known_reissue(ops, conn, binding)
        if known is None:
            _reissued_fence(ops, args["position"], binding)
        elif known[-1] is not None:
            _, _, nid, _, entry = known
            child, transmitter = entry["request_binding"], entry["replayable_state"].get("transmitter")
            with ops._reply_errors(child, nid, transmitter):
                ops._retry_pending(child, nid, transmitter, watch_fence=True)
    with barrier_times.turn(ops.resolution_lock):
        return _resolve_serialized(ops, owner, args, binding, rid)


def _resolve_serialized(ops: LoggedOperations, owner, args, binding, rid) -> dict:
    position, choice = args["position"], args["choice"]
    conn = ops.committer._connection()
    _require_owner(conn, owner)
    known = ops.committer.stored(conn, binding) is not None or ops._pending_for(binding) is not None
    if not known:
        # A new request: authorized first; then a repeated target returns its first disposition.
        # A known request identity is a retry of R, replayed or refused as a conflict (F-R6A-03).
        decision = ops.log.resolved().get(position)
        if decision is not None and decision.body["kind"] == "disposition":
            ops.log.flush_pending(through=decision.position)
            return {"disposition": decision.body, "repeated": True}
        old = ops.log.entry(position)
        if choice == "reissue" and old is not None and _needs_deletion_confirmation(old.body) \
                and "targets" not in old.body["replayable_state"]:
            # A repeated confirmation names no targets: the first one scheduled the deletion.
            raise UpmsError("unsupported_in_slice", reason="reissue_duplicate_confirmation")
    with ops.committer.key_cache.attempt() as reply:        # it holds both results, and a replacement opened between them
        r = ops.run(principal=owner, request_id=rid, operation="restore_resolution", args=args)
        out, began, mine = {"resolution": r}, reply.started, reply.prove
        if r.outcome == "committed" and choice == "reissue":
            delivery = _deliver_reissue(ops, binding)
            out["reissue" if isinstance(delivery, CommitResult) else "reissue_confirmation"] = delivery
        crypto.admit()                                  # each of the two steps has its own proof (§14.4 step 3)
        theirs = crypto.answering(rid, mine)
        crypto.admit(began)
        crypto.answering(*theirs)
        return out


def _check_reissue_kind(original, found):
    # A fresh preview can change an immediate deletion into a scheduled one or vice versa.
    if not (found in CONFIRMED if original in CONFIRMED else found == original):
        raise UpmsError("idempotency_conflict")


def _reissue_row(conn, tenant, principal, ref, kind):
    row = conn.execute("SELECT request_digest, outcome, result_ref, commit_position, log_position, operation"
                       " FROM canonical.idempotency WHERE tenant_id = %s AND principal = %s AND request_ref = %s",
                       (tenant, principal, bytes.fromhex(ref))).fetchone()
    if row is not None:
        _check_reissue_kind(kind, row[-1])
        return row[:-1]


def _unlogged_reissue(committer, conn, kind, principal, ref):
    """The exact binding and terminal row of a reissue that was refused before logging."""
    row = _reissue_row(conn, committer.tenant_id, principal, ref, kind)
    if row is not None and row[4] is None:
        return {"principal": principal, "request_ref": ref, "request_digest": bytes(row[0]).hex()}, row


def _reissued_fence(ops: LoggedOperations, position: int, binding: dict) -> None:
    """The reissued request can stand committed though the log cannot be read: its fence holds for that refusal too
    (§14.2). The committed resolution names it, in its entry or in its sealed result, and the row of the old request
    that the resolution closed names its asker. If one of them is missing, nothing is guessed and nothing is said."""
    c = ops.committer
    with connect(c.conninfo, autocommit=True) as conn:
        parent, row = ops._reply_entry(conn, binding, committed_only=True)
        if row is None or row[1] != "committed":
            return
        named = parent["replayable_state"] if parent is not None else {}
        if parent is None:
            with suppress(UpmsError, ValueError, InvalidTag, crypto.ScopeKeyAbsent):
                named = c.open_result(conn, row[2])
        old = conn.execute("SELECT principal, operation FROM canonical.idempotency WHERE tenant_id = %s"
                           " AND log_position = %s AND outcome = 'dispositioned'", (c.tenant_id, position)).fetchone()
        nid = named.get("reissue_request")
        if nid is not None and old is not None:
            confirmed = old[1] in CONFIRMED
            principal = binding["principal"] if confirmed else old[0]
            ref = request_ref(c.request_key, c.tenant_id, principal, nid).hex()
            try:
                child = _reissue_row(conn, c.tenant_id, principal, ref, old[1])
            except UpmsError:               # Keep the original dependency refusal.
                return
            if child is not None:
                def authorize(conn, row, cutoff):
                    _require_owner(conn, binding["principal"])
                    original = ops.log.entry(position)
                    if original is None:
                        raise UpmsError("recovery_log_unavailable")
                    state = original.body["replayable_state"]
                    ops.authorize_canonical_fence(conn, row, cutoff, principal, nid, old[1], state,
                                                  state.get("transmitter"))

                ops._reply_fence(conn, None, child, nid, None, authorize)


def _reissue_entry(ops: LoggedOperations, position: int):
    entries = {e.position: e.body for e in ops.log.entries()}
    parent = entries[position]
    old = entries[parent["replayable_state"]["old_position"]]
    s, c = parent["replayable_state"], ops.committer
    principal = parent["request_binding"]["principal"] if _needs_deletion_confirmation(old) else s["old_binding"]["principal"]
    nid = s["reissue_request"]
    ref = request_ref(c.request_key, c.tenant_id, principal, nid).hex()
    entry = next((b for b in entries.values() if b["kind"] in rl.OPERATION_KINDS
                  and b["request_binding"]["principal"] == principal
                  and b["request_binding"]["request_ref"] == ref), None)
    if entry is not None:
        _check_reissue_kind(old["kind"], entry["kind"])
        selection = entry["replayable_state"].get("selection") or {}
        if _needs_deletion_confirmation(old) and selection.get("reissue_request") != nid:
            raise UpmsError("idempotency_conflict")
    return old, principal, nid, ref, entry


def _deliver_reissue(ops: LoggedOperations, binding: dict) -> CommitResult | dict:
    """The reissued request N, by its own pre-allocated identity (§14.4 step 3; F-R6R-02, F-R6R-03,
    F-R6S-01, F-R6S-03).

    N's identity comes from R's logged state, never from R's result, which may survive a
    restore only as a receipt. If N's operation entry exists, N goes through the ordinary
    log-first completion by that entry alone: earlier entries are resolved first, and an
    undecided N is decided from its canonical row or by steps 3 and 4, so its result returns
    only once its decision is durable; a restore-unresolved N is refused ``restore_unresolved``.
    Only if N was never submitted is it built, once, from the state at that moment. N refused before
    it was logged has a stored terminal result and no entry; that result is returned as it is, never
    rebuilt (F-R6T-01)."""
    c = ops.committer
    row = c.stored(c._connection(), binding)
    old, principal, nid, ref, entry = _reissue_entry(ops, row[4])

    def prove(child, transmitter, error):
        with ops._reply_errors(child, nid, transmitter):
            raise error

    crypto.answering(nid)                       # what is proved of R says nothing about N
    if entry is None:
        if (unlogged := _unlogged_reissue(c, c._connection(), old["kind"], principal, ref)) is not None:
            child, done = unlogged
            crypto.answering(nid, partial(prove, child, None))
            with ops._reply_errors(child, nid):
                return CommitResult(done[3], done[1], c.open_result(c._connection(), done[2]), True, done[2])
        if _needs_deletion_confirmation(old):
            original = old["replayable_state"]
            scope = original["scope_id"]
            bulk = old["kind"] == "deletion_schedule" or original.get("execute_at") is not None
            preview = deletion.preview(c, authz.Caller(principal), scope, new_id(),
                                       {"targets": original["targets"]}, reissue_request=nid, reissue_bulk=bulk)
            if preview.outcome != "committed":
                return preview
            return {"request_id": nid, "preview_ref": preview.result_id, "scope": scope}
        return _reissue(ops, old, nid)
    kind, state, child = entry["kind"], entry["replayable_state"], entry["request_binding"]
    transmitter = state.get("transmitter")
    crypto.answering(nid, partial(prove, child, transmitter))

    def complete():
        with ops._operation_lock(), ops._working_on(child):
            ops._authorize_reply(c._connection(), entry, nid, transmitter)
            ops.log.flush_pending()
            ops._resolve_before(entry["position"], barrier=entry if kind == "deletion_barrier" else None)
            if kind == "deletion_barrier" and (row := c.stored(c._connection(), child)) is not None:
                return ops._stored(child, kind, ops.handlers[kind], state, row, nid)
            return ops._resolve(entry, request_id=None)

    with ops._reply_errors(child, nid, transmitter):
        result = ops._watch_fence(child, nid, transmitter, complete)
        _finish_reissue(ops, kind, result, state, request_id=nid)
        with connect(c.conninfo, autocommit=True) as conn:
            _require_owner(conn, binding["principal"])
            ops._authorize_reply(conn, entry, nid, transmitter)
        return result


def _finish_reissue(ops, kind, result, state=None, *, request_id=None):
    if kind == "deletion_barrier" and result.outcome == "committed":
        # The stored result can be missing since a restore; the entry still names the deletion (F-GP39R-02).
        deletion.finish(ops, state["deletion_id"])
        if "result_missing_since_restore" not in result.result:
            caller = authz.Caller(state["principal"], state.get("actor_session"))
            deletion.seal_pending_receipt(ops, result.result_id, caller=caller, request_id=request_id)
        return result
    with in_force(outcome=result.outcome):
        if result.outcome == "committed" and result.result.get("barrier_cutoff") is not None:
            if kind in ("correction", "redaction"):
                ops.handlers[kind].finish(result)
            elif kind in ("session_grant", "scope_config", "restriction_tag"):
                release.wait_for_senders(ops.committer, result.result["barrier_cutoff"])
    if kind == "redaction" and result.outcome == "committed" and "error" not in result.result:
        result.result["search_words_notice"] = deletion.SEARCH_WORDS
    return result


def _reissue(ops: LoggedOperations, old: dict, request_id: str) -> CommitResult:
    """A new request of the old kind over the same targets, validated afresh (§14.4 step 3)."""
    s = old["replayable_state"]
    kind = old["kind"]
    conn = ops.committer._connection()
    handler = ops.handlers[kind]
    transmitter = None
    if kind in ("permission_revision", "scope_config"):
        current = handler._current(conn, s["scope_id"])
        fields = (("entries",) if kind == "permission_revision" else
                  ("eligible_processors", "quota_bytes", "default_session_grant"))
        args = {key: s[key] for key in ("scope_id", *fields)}
        args["expected_revision"] = current or 1
    elif kind == "session_grant":
        args = {key: s[key] for key in ("scope_id", "session_id", "grant")}
        args["expected_revision"] = handler._current(conn, s)
        transmitter = s.get("transmitter") or conn.execute(
            "SELECT principal_id FROM canonical.principal WHERE tenant_id = %s AND service_name = 'cli'",
            (ops.committer.tenant_id,)).fetchone()[0]
        args["transmitter"] = transmitter
    elif kind == "restriction_tag":
        if "consent" not in s:
            raise UpmsError("plan_invalid", reason="question_confirmation_required")
        args = {key: s[key] for key in ("target", "tag", "consent")}
    elif kind == "redaction":
        args = {"event_revision": s["target"],
                "remove_spans": [{"byte_start": start, "byte_end": end} for start, end in s["remove_spans"]],
                "actor_session": s["actor_session"]}
    elif kind == "correction":
        args = {"target_revision": s["target"], "actor_session": s["actor_session"]}
        if s["mode"] == "retraction":
            args["retraction"] = True
        elif s["mode"] == "language_tag":
            tag = s["language_tag"]
            args["language_tag"] = {"span": s.get("named_span", tag["span"]), "tag": tag["tag"]}
        else:
            args["replacement"] = _correction_replacement(ops, conn, s)
    elif kind == "deletion_cancel":
        args = {key: s[key] for key in ("deletion_id", "actor_session")}
    elif kind == "backup_config":
        args = {key: s[key] for key in ("replica_enabled", "targets", "recovery_public_key", "signing_public_key")}
        args["expected_revision"] = handler._current(conn)
    elif kind == "restore_review":
        if "review_ref" in s:
            args = {"scope_id": s["review_scope"], "review_ref": s["review_ref"],
                    "expected_revision": old["preconditions"]["config_revision"],
                    "language_binding": s["config"]["language_binding"]}
        else:
            args = {"scope_id": s["review_scope"], "restore_id": s["restore_id"],
                    "eligible_processors": s["config"]["eligible_processors"],
                    "default_session_grant": s["config"]["default_session_grant"],
                    "entries": s["permission"]["entries"],
                    **({"language_binding": s["config"]["language_binding"]}
                       if s["config"].get("language_binding") is not None else {})}
    else:
        raise UpmsError("unsupported_in_slice", reason="reissue_kind")
    return ops.run(principal=old["request_binding"]["principal"], request_id=request_id,
                   operation=kind, args=args, transmitter=transmitter, watch_fence=True,
                   finish=lambda result: _finish_reissue(ops, kind, result))


# ==================================================================== kind ``restore_review`` (§14.6)

class RestoreReview:
    """``upms restore review ⟨scope⟩``: the owner confirms or changes the scope's restored
    configuration (eligible processors by exact binding, the permission entries, the default
    session grant). One log-first operation commits the new ``scope_config`` and
    ``permission_revision`` revisions, each with ``restore_ref``, and clears the scope's
    containment; its log entry carries both complete revisions (reading I-46). It does not
    resolve a ``restore_unresolved`` scope, which stays contained by §14.4's rule."""

    kind = "restore_review"
    RENEWAL_FIELDS = {"review_ref", "expected_revision", "language_binding"}

    def __init__(self, committer=None):
        self.committer = committer

    def validate(self, args: dict) -> dict:
        """Closed and content-free before anything is logged (F-R6A-04): the grant has exactly the
        default grant's fields, each a Boolean; processors are bindings this slice knows."""
        if args.keys() == self.RENEWAL_FIELDS | {"scope_id"}:
            if (not is_id(args["scope_id"]) or not is_id(args["review_ref"])
                    or type(args["expected_revision"]) is not int or args["expected_revision"] < 1
                    or args["language_binding"] is None or args["language_binding"] != lang.binding()):
                raise UpmsError("plan_invalid", reason="review_language_binding")
            return {"review_scope": args["scope_id"], **{k: args[k] for k in self.RENEWAL_FIELDS}}
        if set(args) - {"language_binding"} != {"scope_id", "restore_id", "eligible_processors", "entries", "default_session_grant"} \
                or not is_id(args["scope_id"]) or not is_id(args["restore_id"]) \
                or not isinstance(args["eligible_processors"], list) \
                or not all(isinstance(p, str) and p in KNOWN_PROCESSORS for p in args["eligible_processors"]):
            raise UpmsError("plan_invalid", reason="review_arguments")
        g = args["default_session_grant"]
        if not isinstance(g, dict) or set(g) != set(DEFAULT_SESSION_GRANT) \
                or not all(isinstance(v, bool) for v in g.values()):
            raise UpmsError("plan_invalid", reason="review_session_grant")
        entries = PermissionRevision().validate({"scope_id": args["scope_id"], "expected_revision": 1,
                                                 "entries": args["entries"]})["entries"]
        binding = args.get("language_binding")
        if binding is not None and (LANGUAGE_PROCESSOR not in args["eligible_processors"] or binding != lang.binding()):
            raise UpmsError("plan_invalid", reason="review_language_binding")
        return {"review_scope": args["scope_id"], "restore_id": args["restore_id"], "language_binding": binding,
                "eligible_processors": sorted(set(args["eligible_processors"])), "entries": entries,
                "default_session_grant": {k: g[k] for k in sorted(DEFAULT_SESSION_GRANT)}}

    def authorize(self, conn, principal: str, state: dict) -> None:
        row = conn.execute("SELECT 1 FROM canonical.scope s JOIN canonical.principal p USING (tenant_id)"
                           " WHERE s.scope_id = %s AND p.principal_id = %s",
                           (state["review_scope"], principal)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        _require_owner(conn, principal)

    def prepare(self, conn, principal: str, state: dict) -> Prepared:
        scope = state["review_scope"]
        if "review_ref" in state:
            if self.committer is not None:
                self.committer.check_open(scope)
            review_ref, rid, cfg = _renewal_state(conn, scope)
            if review_ref != state["review_ref"] or cfg["revision_no"] != state["expected_revision"]:
                raise UpmsError("revision_conflict", current_revision=str(cfg["revision_no"]))
            config = {**cfg, "revision_no": cfg["revision_no"] + 1, "language_binding": state["language_binding"]}
            return Prepared(replayable_state={"review_scope": scope, "review_ref": review_ref,
                                              "restore_id": rid, "config": config},
                            allocated_ids=[new_id()], needed_refs=[scope, review_ref],
                            preconditions={"config_revision": cfg["revision_no"]}, result_scope=scope)
        row = conn.execute("SELECT containment FROM canonical.scope WHERE scope_id = %s", (scope,)).fetchone()
        if row[0] != state["restore_id"]:
            raise UpmsError("plan_invalid", reason="scope_not_contained_by_restore")
        cfg = conn.execute("SELECT revision_no, narrative_language, quota_bytes FROM canonical.scope_config"
                           " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope,)).fetchone()
        perm = conn.execute("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                            (scope,)).fetchone()[0]
        rs = {"review_scope": scope, "restore_id": state["restore_id"],
              "config": {"revision_no": cfg[0] + 1, "eligible_processors": state["eligible_processors"],
                         "narrative_language": cfg[1], "quota_bytes": cfg[2],
                         "default_session_grant": state["default_session_grant"],
                         "language_binding": state["language_binding"]},
              "permission": {"revision_no": perm + 1, "entries": state["entries"]}}
        return Prepared(replayable_state=rs, allocated_ids=[new_id(), new_id(), new_id()],
                        needed_refs=[scope], preconditions={"config_revision": cfg[0], "permission_revision": perm},
                        result_scope=scope)

    def preconditions_hold(self, conn, entry: dict) -> bool:
        return True

    def _write(self, txn: Txn, entry: dict) -> None:
        s = entry["replayable_state"]
        scope, rid = s["review_scope"], s["restore_id"]
        c = s["config"]
        renew = "review_ref" in s
        if renew:
            config_id, = entry["allocated_ids"]
            controls = [(config_id, "scope_config", [scope, s["review_ref"]])]
        else:
            review_id, config_id, perm_id = entry["allocated_ids"]
            controls = [(review_id, "restore_review", [scope, rid]), (config_id, "scope_config", [scope]),
                        (perm_id, "permission_revision", [scope])]
        owner = entry["request_binding"]["principal"]
        for cid, kind, refs in controls:
            txn.insert("record", {"revision_id": cid, "logical_id": cid, "kind": "control", "home_scope": scope,
                                  "owner": owner, "schema_version": 1, "source_classes": ["A"]})
            txn.insert("control", {"revision_id": cid, "control_kind": kind, "target_refs": refs,
                                   "state": "applied"})
        txn.insert("scope_config", {"scope_id": scope, "revision_no": c["revision_no"],
                                    "eligible_processors": c["eligible_processors"],
                                    "narrative_language": c["narrative_language"], "quota_bytes": c["quota_bytes"],
                                    "default_session_grant": c["default_session_grant"],
                                    "applied_by": owner, "restore_ref": rid,
                                    "reviewed_language_binding": c.get("language_binding")})
        if renew:
            txn.conn.execute("UPDATE canonical.scope SET config_revision = %s WHERE scope_id = %s",
                             (c["revision_no"], scope))
            return
        p = s["permission"]
        txn.conn.execute(
            "INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id, commit_position,"
            " committed_at, entries, restore_ref) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (scope, p["revision_no"], txn.tenant_id, txn.position, txn.committed_at, Jsonb(p["entries"]), rid))
        txn.conn.execute("UPDATE canonical.scope SET containment = NULL, config_revision = %s"
                         " WHERE scope_id = %s AND containment = %s", (c["revision_no"], scope, rid))
        txn.advance_epoch(scope, evidence=False, barrier=True)
        txn.outbox("restore_reviewed", [scope])

    def apply_live(self, txn: Txn, entry: dict) -> dict:
        s = entry["replayable_state"]
        binding = s["config"].get("language_binding")
        if binding is not None and binding != lang.binding():
            raise UpmsError("plan_invalid", reason="review_language_binding")
        if "review_ref" in s:
            txn._committer.check_open(s["review_scope"])
            review_ref, rid, cfg = _renewal_state(txn.conn, s["review_scope"])
            if ((review_ref, rid, cfg["revision_no"]) !=
                    (s["review_ref"], s["restore_id"], entry["preconditions"]["config_revision"])):
                raise UpmsError("revision_conflict", current_revision=str(cfg["revision_no"]))
            self._write(txn, entry)
            return {"scope_id": s["review_scope"], "review_ref": review_ref, "config_revision": s["config"]["revision_no"]}
        cur = txn.conn.execute("SELECT max(revision_no) FROM canonical.scope_config WHERE scope_id = %s",
                               (s["review_scope"],)).fetchone()[0]
        perm = txn.conn.execute("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                                (s["review_scope"],)).fetchone()[0]
        cont = txn.conn.execute("SELECT containment FROM canonical.scope WHERE scope_id = %s",
                                (s["review_scope"],)).fetchone()[0]
        if cur != entry["preconditions"]["config_revision"] or perm != entry["preconditions"]["permission_revision"] \
                or cont != s["restore_id"]:
            raise UpmsError("revision_conflict", current_revision=str(cur))
        self._write(txn, entry)
        return {"scope_id": s["review_scope"], "restore_id": s["restore_id"],
                "config_revision": s["config"]["revision_no"], "permission_revision": s["permission"]["revision_no"]}

    def apply_decided(self, txn: Txn, entry: dict) -> None:
        s = entry["replayable_state"]
        if txn.conn.execute("SELECT 1 FROM canonical.scope_config WHERE scope_id = %s AND revision_no = %s",
                            (s["review_scope"], s["config"]["revision_no"])).fetchone() is None:
            self._write(txn, entry)


def _renewal_state(conn, scope):
    row = conn.execute(
        "SELECT s.containment, c.revision_no, c.eligible_processors, c.narrative_language, c.quota_bytes,"
        " c.default_session_grant, review.revision_id, review.restore_id"
        " FROM canonical.scope s JOIN canonical.scope_config c"
        " ON (c.tenant_id, c.scope_id, c.revision_no) = (s.tenant_id, s.scope_id, s.config_revision)"
        " LEFT JOIN LATERAL (SELECT ctl.revision_id, ctl.target_refs->>1 AS restore_id"
        " FROM canonical.record r JOIN canonical.control ctl USING (tenant_id, revision_id)"
        " WHERE r.tenant_id = s.tenant_id AND r.home_scope = s.scope_id"
        " AND ctl.control_kind = 'restore_review' AND ctl.state = 'applied'"
        " ORDER BY r.commit_position DESC LIMIT 1) review ON true WHERE s.scope_id = %s",
        (scope,)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    contained, revision, processors, language, quota, grant, review_ref, rid = row
    if contained is not None or review_ref is None or LANGUAGE_PROCESSOR not in processors:
        raise UpmsError("plan_invalid", reason="scope_not_released_for_binding")
    return review_ref, rid, {"revision_no": revision, "eligible_processors": processors,
                            "narrative_language": language, "quota_bytes": quota, "default_session_grant": grant}


def renewal_items(conn, scope):
    review_ref, _, config = _renewal_state(conn, scope)
    binding = lang.binding()
    if binding is None:
        raise UpmsError("plan_invalid", reason="review_language_binding")
    return {"scope": scope, "review_ref": review_ref, "expected_revision": config["revision_no"],
            "language_binding": binding}


def review(ops: LoggedOperations, *, auth: creds.Authenticator, owner_credential: bytes, scope_id: str,
           request_id: str | None = None, **fields) -> CommitResult:
    """Review or renew by the owner's re-authenticated direct entry (§14.6)."""
    owner = owner_entry(auth, owner_credential, conninfo=ops.committer.conninfo, kms=ops.committer.kms,
                        tenant_id=ops.committer.tenant_id)
    original = fields.get("restore_id", fields.get("review_ref"))
    # The older in-process caller could pass a null language binding explicitly.
    if fields.get("language_binding") is None and "review_ref" not in fields:
        fields.pop("language_binding", None)
    return ops.run(principal=owner, request_id=request_id or f"review:{original}:{scope_id}",
                   operation="restore_review", args={"scope_id": scope_id, **fields})


def review_items(conn, scope_id: str) -> dict:
    """What ``upms restore review`` shows before the owner confirms: the restored configuration
    and the interval warning (§14.6)."""
    cfg = conn.execute("SELECT eligible_processors, default_session_grant, revision_no FROM canonical.scope_config"
                       " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope_id,)).fetchone()
    perm = conn.execute("SELECT entries, revision_no FROM canonical.permission_revision WHERE scope_id = %s"
                        " ORDER BY revision_no DESC LIMIT 1", (scope_id,)).fetchone()
    tags = sorted({t for (ts,) in conn.execute("SELECT restriction_tags FROM canonical.record"
                                                " WHERE home_scope = %s", (scope_id,)) for t in (ts or [])})
    rr = conn.execute("SELECT r.restore_id, lower(r.unproven_interval) FROM canonical.scope s"
                      " JOIN canonical.restore_record r ON r.restore_id = s.containment WHERE s.scope_id = %s",
                      (scope_id,)).fetchone()
    return {"eligible_processors": cfg[0], "default_session_grant": cfg[1], "config_revision": cfg[2],
            "permission_entries": perm[0], "permission_revision": perm[1], "restriction_tags": tags,
            "language_binding": lang.binding(),
            "restore_id": rr[0] if rr else None,
            "warning": WARNING.format(archive_time=rr[1].isoformat()) if rr else None}


# ==================================================================== status

def status(conn, tenant_id: str, ops: LoggedOperations | None = None) -> dict:
    """The restore part of ``upms status`` (§14.4 steps 2, 4 and 5; §14.6)."""
    out: dict = {"serving_plane": "not_built"}
    for tier in ("e1", "e2"):
        out[tier] = {scope: "unavailable" if ready is None else "published"
                     for scope, ready in conn.execute(
                         f"SELECT s.scope_id, r.key_version FROM canonical.scope s"
                         f" LEFT JOIN serving.{tier}_ready r USING (tenant_id, scope_id)"
                         " WHERE s.tenant_id = %s", (tenant_id,))}
        if "published" in out[tier].values():
            out["serving_plane"] = "partial"
    available = similarity.ready_scopes(conn, tenant_id, embedding.served(tenant_id))
    out["a"] = {scope: "published" if scope in available else "unavailable" for scope in out["e1"]}
    if available:
        out["serving_plane"] = "partial"
    st = conn.execute("SELECT restore_id, state, s.unproven_interval, continuity_candidate, cut_at, s.archive_id"
                      " FROM upms_meta.restore_state s LEFT JOIN canonical.restore_record r USING (restore_id, tenant_id)"
                      " WHERE tenant_id = %s ORDER BY r.commit_position DESC LIMIT 1", (tenant_id,)).fetchone()
    offer = _offer(st[3]) if st is not None else None
    if st is not None and st[1] == "closed_unproven":
        out["restore_unproven"] = {"restore_id": st[0],
                                   "interval": interval_json(st[2])}
        if st[5] is not None:
            out["acknowledgment_warning"] = WARNING.format(archive_time=utc(st[4]))
        if offer is not None:
            out["continuity_candidate"] = {**offer, "candidate_digest": continuity_digest(offer)}
    elif st is not None and st[1] != "open":
        out["restore_incomplete"] = {"restore_id": st[0], "state": st[1]}
        if st[1] == "replaying":
            if offer is not None:
                out["continuity_candidate"] = {**offer, "candidate_digest": continuity_digest(offer)}
            if st[5] is not None and st[2] is not None:
                out["acknowledgment_warning"] = WARNING.format(archive_time=utc(st[4]))
    from .restore_coverage import gap_lines, unproven_line

    lines = []
    for rid, lower, replaced in conn.execute(
            "SELECT restore_id, lower(unproven_interval), credentials_replaced FROM canonical.restore_record"
            " WHERE tenant_id = %s AND (proof = 'unproven_acknowledged' OR credentials_replaced IS NOT NULL)"
            " ORDER BY commit_position", (tenant_id,)):
        parts = [] if lower is None else [unproven_line(rid, lower)]
        if replaced is not None:
            parts.append(f"credentials replaced at {replaced['at']}; earlier owner and service credentials"
                         f" no longer authenticate" + ("" if parts else f" (restore {rid})"))
        lines.append("; ".join(parts))
    out["restore_lines"] = lines
    out["restore_coverage"] = gap_lines(conn, tenant_id, individual=True)
    if st is not None:
        out["restore_tiers"] = {"fidelity": "available" if st[1] == "open" else "unavailable",
                                "E0": "available" if st[1] == "open" else "unavailable"}
    out["contained_scopes"] = [{"scope_id": s, "restore_id": r} for s, r in conn.execute(
        "SELECT scope_id, containment FROM canonical.scope WHERE tenant_id = %s AND containment IS NOT NULL"
        " ORDER BY scope_id", (tenant_id,))]
    if ops is not None:
        out["restore_unresolved"] = [{"scope_id": s, "position": p} for s, p in sorted(ops.contained.items())]
    return out
