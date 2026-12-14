"""Recovery-cut replay and archive restore (D4 0.51 §§14.4–14.7).

``begin`` runs step 1 and step 2 into a **fresh instance**: an empty database and a data
directory that does not exist yet. ``acknowledge_unproven`` continues a restore that
step 2 could not prove. Both end in ``_complete``, which runs steps 3 and 4 and opens
the instance. The steps:

1. **Load.** The caller passes an archive already validated in §14.4 step 1's order
   (``archive.validate`` or ``backup.discover``) and confirms its cut and creation time.
   The database is migrated to this code's schema, a restore-state row is written so
   that the committer refuses to serve the instance until the restore completes
   (reading I-40), and then the database part, the keys and the payloads are loaded.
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
   Needed references found nowhere are listed as ``missing_references``. Then
   tombstones purge restored payloads.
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
import hashlib
import json
import os
import subprocess
from dataclasses import dataclass
from typing import Callable

import psycopg
from cryptography.exceptions import InvalidTag
from psycopg.types.json import Jsonb
from psycopg.types.range import Range

from . import embedding, similarity
from . import archive, authz, backup, credentials as creds, crypto, keys as scope_keys, recovery_log as rl
from . import deletion, reads, release
from .capture import parse_payload_ref
from .committer import CommitResult, Committer, Txn, derive_request_key, request_ref
from .config import Config, local_log_path
from .db import migrate
from .errors import UpmsError
from .ids import is_id, new_id
from .logged import LoggedOperations, PermissionRevision, Prepared, SessionGrant, VOID_REASON, entry_scope
from .objectstore import ObjectStore
from .bootstrap import DEFAULT_SESSION_GRANT
from .capture import LANGUAGE_PROCESSOR
from . import lang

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
_SOURCE_STAGE_VERSION = 44
_SOURCE_STAGE_BUILD_VERSION = 45
SOURCE_STAGE_MARKER = ".restore-source-stage"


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


def _schema_admissible(manifest: dict) -> None:
    """The archive's schema versions are this code's, and every later migration is DDL that accepts
    their rows, so the data loads into this code's schema (reading I-41)."""
    known = {m.version: m for m in migrate.MIGRATIONS}
    for version, digest in manifest["schema"]:
        if version not in known or known[version].digest() != digest:
            raise UpmsError("schema_unsupported", schema_version=version)
    top = max(v for v, _ in manifest["schema"])
    if any(m.kind != "ddl" for m in migrate.MIGRATIONS if m.version > top):
        raise UpmsError("schema_unsupported", schema_version=top)


def _source_stage_registry() -> tuple[migrate.Migration, ...]:
    # 45 changes only the worker's registry grants. New builds need their own
    # compatibility evidence for the source reducers and production finalizer.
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
        _schema_admissible(m)
        migrate.migrate(admin_conninfo)
    archive_version = max(ver for ver, _ in m["schema"])
    with psycopg.connect(admin_conninfo, autocommit=True) as c:
        # Written before any archived row: an interrupted restore is never served (I-40).
        c.execute("INSERT INTO upms_meta.restore_state (restore_id, tenant_id, archive_id, cut, cut_at,"
                  " state) VALUES (%s, %s, %s, %s, %s, 'loading')",
                  (restore_id, m["tenant_id"], v.archive_id, m["cut"], m["cut_at"]))
    for part in ("db/tenant.dump", "db/canonical.dump"):
        p = subprocess.run([os.path.join(pg_bin, "pg_restore"), "-d", admin_conninfo, "--data-only",
                            "--disable-triggers", "--single-transaction", v.part(part)],
                           capture_output=True, text=True)
        if p.returncode != 0:
            raise UpmsError("archive_failed", reason="verification_failed", part=part)
    with psycopg.connect(admin_conninfo, autocommit=True) as c:
        c.execute("SELECT upms_meta.index_deletion_units(tenant_id, deletion_id) FROM canonical.deletion"
                  " WHERE barrier_position IS NOT NULL AND custody_summary IS NULL")
        if archive_version < migrate.ANALYSIS_GENERATION_SCHEMA:
            c.execute("SELECT upms_meta.backfill_deferred_language(%s)", (m["tenant_id"],))
        if archive_version < migrate.HUB_CUSTODY_SCHEMA:
            # The import follows migration, so an older dump can reintroduce
            # exclusion proofs that did not cover the full sealed relation set.
            c.execute("UPDATE canonical.backup_inventory SET key_rewrite_position = NULL"
                      " WHERE tenant_id = %s AND key_rewrite_position IS NOT NULL", (m["tenant_id"],))
    if archive_version < scope_keys.FIRST_SCHEMA:
        # An archive of an earlier schema has no scope-key versions: each scope's key is its
        # version 1, as migration 5 records it (readings I-41, I-61).
        with psycopg.connect(admin_conninfo, autocommit=True) as c:
            scope_keys.backfill_versions(c)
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
    store = ObjectStore(places.objects)
    try:
        with psycopg.connect(admin_conninfo, autocommit=True) as c:
            refs = [r[0] for r in c.execute(
                "SELECT e.payload_ref FROM canonical.event e WHERE e.tenant_id = %s AND NOT EXISTS"
                " (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
                "  AND t.logical_or_revision_id = e.revision_id)", (m["tenant_id"],))]
        for ref in refs:
            unit, digest, run = parse_payload_ref(ref)
            with open(v.part(f"payloads/{unit}"), "rb") as f:
                data = f.read()
            if hashlib.sha256(data).hexdigest() != digest:
                raise UpmsError("archive_failed", reason="verification_failed", part=f"payloads/{unit}")
            store.publish(store.stage(run, unit, data))
            store.make_durable(unit, digest)
    finally:
        store.close()
    return {"log_key": log_key, "payloads": len(refs), "credentials_replaced": replaced}


# ==================================================================== step 2: the proof

def _cannot_apply(position: int, kind: str) -> UpmsError:
    """A decided entry this slice cannot re-establish: the restore stops, closed (F-R6A-08). A known
    outcome is never dispositioned as though it were unknown."""
    return UpmsError("unsupported_in_slice", reason="replay_cannot_apply", position=position, kind=kind)


@dataclass
class Proof:
    proven: bool
    source: str                     # "archive", "surviving_in_place" or "surviving_copy"
    frames: list[bytes]             # the latest available log, authenticated from position 1
    heads: dict


class DamagedLog(rl.LogError):
    """A log copy holds a complete frame that does not authenticate, or bytes beyond the archive's
    manifest: restore refuses it rather than read a shorter chain as the whole (F-R6A-06)."""


def _torn(tail: bytes) -> bool:
    """Whether bytes after the last complete frame can be an append that never completed: an
    incomplete length header, or an admissible length with the frame incomplete (F-R6R-01)."""
    if len(tail) < 4:
        return True
    n = int.from_bytes(tail[:4], "big")
    return n <= rl.MAX_ENTRY_BYTES and len(tail) < 4 + n + rl.MAC_BYTES


def _chain(log_key: bytes, raw: bytes, *, torn_tail_allowed: bool, copy="local") -> list[rl.Entry]:
    frames, end = rl.read_frames(raw)
    chain = rl.authenticated_prefix(log_key, frames)
    if len(chain) != len(frames):
        raise DamagedLog(f"complete frame {len(chain) + 1} does not authenticate", copy=copy)
    if end != len(raw) and not (torn_tail_allowed and _torn(raw[end:])):
        raise DamagedLog("bytes after the last complete frame are not an incomplete append", copy=copy)
    return chain


def prove(log_key: bytes, archive_log: bytes, surviving: bytes | None, in_place: bool,
          archive_last: int | None = None) -> Proof:
    """§14.4 step 2 for an archive restore without the online replica.

    Every complete frame of either log must authenticate as one chain; the archive's log must
    end exactly at its manifest's last position. Only a surviving log may end in a torn tail
    (a write that never completed, §14.2 (b)), which is dropped. Anything else is refused, not
    read as a shorter proof (F-R6A-06). The chains must agree at every position both hold.
    Only the live writer's surviving log in place, whose head is at least every other head
    found, proves the latest position; the archive's log never does."""
    a = _chain(log_key, archive_log, torn_tail_allowed=False, copy="archive")
    if archive_last is not None and len(a) != archive_last:
        raise DamagedLog("the archive's log does not end at its manifest's last position",
                         copy="archive", reason="manifest_head_mismatch")
    s = _chain(log_key, surviving, torn_tail_allowed=True) if surviving is not None else []
    for x, y in zip(a, s):
        if x.framed != y.framed:
            raise rl.PositionConflict(x.position, copy="available_sources")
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


def select_head(log_key, *, archive_log=b"", archive_last=None, surviving=None,
                in_place=False, replica_log=None, instance=None, signing_public=None, targets=()):
    """Select the replay prefix and bind the continuity offer to the authenticated replica head."""
    local = prove(log_key, archive_log, surviving, in_place, archive_last=archive_last)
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
          surviving_log: str | None = None, surviving_log_in_place: bool = False,
          hook: Callable[[str], None] = lambda p: None, trace: creds.Trace | None = None,
          cfg: Config | None = None, fault_class: str = FAULT_CLASS, replica_log=None,
          targets=(), gap_end=None, replica_log_socket=None, scratch=False,
          stage_only=False, empty_cluster=False) -> dict:
    """Steps 1 and 2; then steps 3 and 4 if the latest position is proven.

    ``confirm`` is shown the archive's identity, cut and creation time and must return True
    before anything is written. ``credentials`` are the places ``upms init`` puts the owner's
    and the services' secrets on this machine; the new secrets replace the files there
    (§14.7). ``surviving_log_in_place`` is the caller's statement that ``surviving_log`` is
    this instance's live writer's log on this machine, not a copy: the command line passes
    it only for the configured log path (reading I-45)."""
    m = v.manifest
    if not confirm({"archive_id": v.archive_id, "cut": m["cut"], "cut_at": m["cut_at"],
                    "created_at": m["created_at"]}):
        return {"state": "not_confirmed"}
    if gap_end is None and not scratch:
        gap_end = _now()
    places = Places(data_dir, cfg.key_store if cfg else None)
    _fresh(admin_conninfo, places, empty_cluster=empty_cluster)
    # The proof is classified before anything is written, so a damaged log changes nothing.
    log_key = bytes.fromhex(v.keys()["log_key"])
    with open(v.part("log/log.bin"), "rb") as f:
        archive_log = f.read()
    surviving = None
    if surviving_log is not None:
        with open(surviving_log, "rb") as f:
            surviving = f.read()
    proof, basis = select_head(log_key, archive_log=archive_log, archive_last=m["log"]["last"],
                               surviving=surviving, in_place=surviving_log_in_place,
                               replica_log=replica_log, instance=m["instance"],
                               signing_public=v.kit_signing_public_key, targets=targets)
    os.makedirs(data_dir, mode=0o700, exist_ok=empty_cluster)
    restore_id = new_id()
    _load(v, admin_conninfo, places, pg_bin, restore_id, credentials, hook)
    hook("restore.after_load")
    return stage_loaded(core_conninfo, places, restore_id, m["cut_at"], proof, basis,
                        fault_class=fault_class, gap_end=gap_end, credentials=credentials,
                        replica_log_socket=replica_log_socket,
                        hook=hook, trace=trace, stage_only=stage_only)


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
    with open(v.part("log/log.bin"), "rb") as f:
        proof = prove(bytes.fromhex(v.keys()["log_key"]), f.read(), surviving,
                      in_place=True, archive_last=m["log"]["last"])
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
    stage_loaded(core_conninfo, places, restore_id, m["cut_at"], proof, None,
                 fault_class="corruption", hook=hook, stage_only=True)
    return _complete(core_conninfo=core_conninfo, places=places, restore_id=restore_id, hook=hook,
                     source_stage=True)



def _canonical_gap(cut_time, end):
    # A restoring host may report an earlier time than the cut's source host.
    return Range(cut_time, end if end > cut_time else None, "[)")


def stage_loaded(core_conninfo, places, restore_id, cut_at, proof, basis, *, fault_class,
                 gap_end=None, credentials=None, replica_log_socket=None, hook=lambda _: None, trace=None,
                 stage_only=False):
    """Publish the authenticated log and leave a resumable serve gate after the load."""
    local = rl.FileLogCopy.open_local(places.log)
    local.replace_from(1, proof.frames)
    now = _now()
    cut_time = _dt.datetime.fromisoformat(cut_at)
    interval = None if proof.proven else Range(cut_time, max(now, cut_time + _dt.timedelta(microseconds=1)), "[)")
    gap = _canonical_gap(cut_time, gap_end) if gap_end is not None else None
    with psycopg.connect(core_conninfo, autocommit=True) as c:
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
    with psycopg.connect(core_conninfo, autocommit=True) as c:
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
    with psycopg.connect(core_conninfo, autocommit=True) as conn:
        row = conn.execute("SELECT continuity_candidate, state, log_head, proof FROM upms_meta.restore_state"
                           " WHERE tenant_id = %s AND restore_id = %s", (cfg.tenant, restore_id)).fetchone()
        if row is None or row[0] is None or continuity_digest(row[0]) != candidate_digest:
            raise UpmsError("revision_conflict", reason="continuity_candidate")
        if row[1] == "replaying" and row[3] == "proven" and answer == "yes":
            return _complete(core_conninfo=core_conninfo, places=places, restore_id=restore_id, hook=hook,
                             remote=remote)
        if row[1] != "closed_unproven":
            raise UpmsError("revision_conflict", reason="continuity_candidate")
        fresh = refresh_continuity(cfg, conn, row[0])
        if continuity_digest(fresh) != candidate_digest:
            conn.execute("UPDATE upms_meta.restore_state SET continuity_candidate = %s WHERE restore_id = %s"
                         " AND tenant_id = %s AND state = 'closed_unproven'", (Jsonb(fresh), restore_id, cfg.tenant))
            raise UpmsError("revision_conflict", reason="continuity_candidate")
        basis = {**row[0], "attestation": answer}
    if remote is None:
        remote = restore_remote(core_conninfo, cfg.tenant, restore_id)
    c, _, log, ops = instance(core_conninfo, cfg.data_dir, cfg.tenant, restoring=True, cfg=cfg)
    try:
        # Before replay, the selected prefix can require an extra copy. Only replay
        # can discharge a requirement that the cut already records.
        enabled = (_replica_mode(c._connection(), cfg.tenant)
                   or _replica_mode(c._connection(), cfg.tenant, log.entries()[:row[2]]))
        _bind_restore_copy(log, remote, enabled)
        # The attestation authorizes replay. Its own commit must not run startup resolution
        # on the source prefix before restore has classified the historical outcomes.
        decisions = ops.log.resolved()
        ops.unresolved.update(e.position for e in ops.log.entries()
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

    with psycopg.connect(conninfo, autocommit=True) as conn:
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
        raise UpmsError("recovery_log_unavailable", pending=True, copy="offsite", reason="not_configured")
    if log.offsite is not remote:
        try:
            remote.sync()
            frames = remote.frames()
        except rl.CopyUnavailable:
            raise UpmsError("recovery_log_unavailable", pending=True, copy="offsite", reason="unreachable") from None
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
        if row is None or row[0] != {k: v for k, v in state["basis"].items() if k != "attestation"}:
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
        try:
            local = rl.FileLogCopy.open_local(cfg.local_log if cfg else places.log)
            local_frames = local.frames()
        except OSError:
            raise UpmsError("recovery_log_unavailable", copy="local", reason="io_error") from None
        if remote is not None:
            remote.sync()
            frames = remote.frames()
            if frames != local_frames[:len(frames)]:
                raise rl.PositionConflict(len(frames))
        log = rl.RecoveryLog(log_key, local, remote)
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
            "restore_review": RestoreReview()}


def _complete(*, core_conninfo: str, places: Places, restore_id: str, hook, remote=None, scratch=False,
              source_stage=False) -> dict:
    if source_stage and (scratch or remote is not None):
        raise ValueError("source-version replay requires stage-local production finalization")
    with psycopg.connect(core_conninfo, autocommit=True) as c:
        st = c.execute("SELECT tenant_id, archive_id, cut, cut_at, proof, unproven_interval, log_head,"
                       " acknowledged_at, state, credentials_replaced, fault_class, gap_interval, started_at"
                       " FROM upms_meta.restore_state"
                       " WHERE restore_id = %s", (restore_id,)).fetchone()
    tenant, archive_id, cut, cut_at, proof, interval, head, acknowledged_at, state, replaced, fault, gap, started = st
    if state != "replaying":
        raise UpmsError("plan_invalid", reason="restore_not_replaying")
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
                                     " WHERE tenant_id = %s AND replica_enabled LIMIT 1",
                                     (tenant,)).fetchone()
            if protected or any(e.body["kind"] == "backup_config"
                                and e.body["replayable_state"].get("replica_enabled") is not False
                                for e in log.entries()):
                raise UpmsError("restore_incomplete", step="replay", reason="stage_requires_offsite")
        hook("restore.before_log_apply")
        report = replay(ops, restore_id, head, before_decision=bind_copy)
        if source_stage and (report["unresolved_entries"] or report["missing_references"]):
            raise UpmsError("restore_incomplete", step="replay", reason="source_state_unproved")
        hook("restore.after_replay")
        if scratch:
            return {**report, "purged_payloads": _purge_tombstoned(committer, places)}
        if gap is None and archive_id is not None:
            gap = _canonical_gap(cut_at, started)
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
                "custody_at": utc(started), "continuity": found[0] if found else None}
        # A crash after the operation append (or its canonical commit) retries the same binding.
        for entry in log.entries()[head:]:
            if entry.body["kind"] == "restore" and entry.body["replayable_state"]["restore_id"] == restore_id:
                args = entry.body["replayable_state"]
                break
        bind_copy()
        r = ops.run(principal=owner, request_id="restore:" + restore_id, operation="restore", args=args)
        if r.outcome != "committed":
            raise UpmsError("plan_invalid", reason="restore_record_refused", detail=r.result.get("error"))
        hook("restore.after_record")
        purged = _purge_tombstoned(committer, places)
        hook("restore.after_purge")
        with psycopg.connect(core_conninfo, autocommit=True) as c:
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
    missing: list[dict] = []
    applied = decided = 0

    def leave(body: dict) -> None:
        unresolved.append(body["position"])
        ops.unresolved.add(body["position"])
        ops.contained.setdefault(entry_scope(body), body["position"])

    for e in entries:
        b = e.body
        if b["kind"] not in rl.OPERATION_KINDS:
            continue
        handler = ops.handlers.get(b["kind"])
        d = decisions.get(b["position"])
        if d is None:
            # A prior interrupted attempt may have recovered this entry's decision outside the source prefix.
            recovered = log.resolved().get(b["position"])
            if recovered is not None:
                before_decision()
                log.flush_pending(through=recovered.position)
                d = recovered.body
        row = _row_for(committer._connection(), committer.tenant_id, b["request_binding"])
        if d is not None and row is not None and outcome_conflicts(row, d):
            leave(b)
            continue
        if d is None:
            conn = committer._connection()
            row = conn.execute("SELECT outcome, result_ref, commit_position FROM canonical.idempotency"
                               " WHERE tenant_id = %s AND log_position = %s",
                               (committer.tenant_id, b["position"])).fetchone()
            if row is None:
                leave(b)                        # its outcome cannot be established (SC-D442-01)
                continue
            if row[0] == "committed" and handler is None:
                raise _cannot_apply(b["position"], b["kind"])    # a known outcome (F-R6R-04)
            try:
                stored = committer.open_result(conn, row[1])
            except (UpmsError, ValueError, InvalidTag, crypto.ScopeKeyAbsent):
                leave(b)
                continue
            code = stored.get("error")
            if row[0] == "void" and code not in VOID_REASON or \
                    row[0] == "dispositioned" and not isinstance(stored.get("dispositioned_by"), int):
                leave(b)                        # a row that cannot be read contains the scope
                continue
            before_decision()
            ops._decide(b, CommitResult(row[2], row[0], stored, True, row[1]), None)
            decided += 1
            if row[0] == "committed":
                try:
                    committer.internal(lambda txn: handler.apply_decided(txn, b))
                except (UpmsError, rl.LogError):
                    raise _cannot_apply(b["position"], b["kind"]) from None
                ops._after_commit(b, CommitResult(row[2], "committed", stored, True, row[1]), None)
                for ref in b.get("needed_refs", []):
                    if isinstance(ref, str) and not _exists(committer._connection(), ref):
                        missing.append({"position": b["position"], "ref": ref})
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
                for ref in b.get("needed_refs", []):
                    if isinstance(ref, str) and not _exists(committer._connection(), ref):
                        missing.append({"position": b["position"], "ref": ref})
            else:
                committer.internal(lambda txn: _recreate_row(txn, b, d, restore_id))
        except (UpmsError, rl.LogError):
            raise _cannot_apply(b["position"], b["kind"]) from None
    # An entry a later resolution in this log dispositioned is no longer unresolved.
    unresolved = [p for p in unresolved if p in ops.unresolved]
    return {"unresolved_entries": unresolved, "missing_references": missing, "applied": applied,
            "decided": decided}


def _purge_tombstoned(committer: Committer, places: Places) -> int:
    """Tombstones purge restored payloads before serving (§14.4 step 3)."""
    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        refs = [r[0] for r in c.execute(
            "SELECT DISTINCT e.payload_ref FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
            " JOIN canonical.tombstone t ON t.tenant_id = e.tenant_id"
            " AND t.logical_or_revision_id IN (e.revision_id, r.logical_id)"
            " WHERE e.tenant_id = %s", (committer.tenant_id,))]
    store = ObjectStore(places.objects)
    try:
        return sum(1 for ref in refs if store.remove(parse_payload_ref(ref)[0]))
    finally:
        store.close()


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
    with psycopg.connect(conninfo, autocommit=True) as c:
        if authz.authenticate(c, key, credential) != principal:
            raise UpmsError("unauthenticated")
        _require_owner(c, principal)
        if backup_tenant(c, principal) != tenant_id:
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
        if set(args) not in (self._FIELDS, self._FIELDS | self._ASSEMBLY_FIELDS) or not is_id(args["restore_id"]) \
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
    return old["kind"] in ("deletion_schedule", "deletion_barrier")


def _replacement_lost():
    return UpmsError("payload_unavailable", reason="reissue_replacement_lost", disposition="set_aside")


def _correction_replacement(ops, conn, state):
    from cryptography.exceptions import InvalidTag

    try:
        return ops.handlers["correction"].replacement_for_reissue(conn, state["replacement"])
    except (crypto.ScopeKeyAbsent, InvalidTag, ValueError, KeyError):
        raise _replacement_lost() from None
    except UpmsError as error:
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
                    target = reads.target(conn, caller, committer.tenant_id, original["target"])
                    reads._text(committer, self.ops.handlers[kind].store, target)
                except UpmsError as error:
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
        if s["old_position"] not in ops.log.resolved():
            old_row = _row_for(ops.committer._connection(), ops.committer.tenant_id, s["old_binding"])
            ops.log.append({"kind": "disposition", "decides": s["old_position"],
                            "time": _now().isoformat(), "resolution": entry["position"],
                            "choice": s["choice"],
                            "receipt": {"error": "unresolved_historical", "dispositioned_by": entry["position"],
                                        "result_ref": old_row[1] if old_row else None}})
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

    **Whole calls are serialized** (F-R6U-01): the operations' resolution lock is held from the
    first lookup through the reissued request's delivery, so no call classifies the reissued
    request while another is submitting it. The lock is the instance's own; one ``upmsd`` holds
    the tenant's committer, so every resolution of the instance runs through it (reading I-50)."""
    owner = owner_entry(auth, owner_credential, conninfo=ops.committer.conninfo, kms=ops.committer.kms,
                        tenant_id=ops.committer.tenant_id)
    with ops.resolution_lock:
        return _resolve_serialized(ops, owner=owner, position=position, choice=choice,
                                   request_id=request_id)


def _resolve_serialized(ops: LoggedOperations, *, owner: str, position: int, choice: str,
                        request_id: str | None) -> dict:
    rid = request_id or f"resolve:{position}:{choice}"
    args = {"position": position, "choice": choice}
    binding = ops.committer.binding(owner, rid, "restore_resolution", args)
    conn = ops.committer._connection()
    known = ops.committer.stored(conn, binding) is not None or ops._pending_for(binding) is not None
    if not known:
        # A new request: authorized first; then a repeated target returns its first disposition.
        # A known request identity is a retry of R, replayed or refused as a conflict (F-R6A-03).
        _require_owner(conn, owner)
        decision = ops.log.resolved().get(position)
        if decision is not None and decision.body["kind"] == "disposition":
            return {"disposition": decision.body, "repeated": True}
        old = ops.log.entry(position)
        if choice == "reissue" and old is not None and _needs_deletion_confirmation(old.body) \
                and "targets" not in old.body["replayable_state"]:
            # A repeated confirmation names no targets: the first one scheduled the deletion.
            raise UpmsError("unsupported_in_slice", reason="reissue_duplicate_confirmation")
    r = ops.run(principal=owner, request_id=rid, operation="restore_resolution", args=args)
    out = {"resolution": r}
    if r.outcome == "committed" and choice == "reissue":
        delivery = _deliver_reissue(ops, binding)
        out["reissue" if isinstance(delivery, CommitResult) else "reissue_confirmation"] = delivery
    return out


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
    r_entry = ops.log.entry(row[4]).body
    s = r_entry["replayable_state"]
    old = ops.log.entry(s["old_position"]).body
    principal = binding["principal"] if _needs_deletion_confirmation(old) else s["old_binding"]["principal"]
    nid = s["reissue_request"]
    ref = request_ref(c.request_key, c.tenant_id, principal, nid).hex()
    entry = next((e.body for e in ops.log.entries() if e.body["kind"] in rl.OPERATION_KINDS
                  and e.body["request_binding"]["principal"] == principal
                  and e.body["request_binding"]["request_ref"] == ref), None)
    if entry is None:
        done = c._connection().execute(
            "SELECT outcome, result_ref, commit_position FROM canonical.idempotency WHERE tenant_id = %s"
            " AND principal = %s AND request_ref = %s AND log_position IS NULL",
            (c.tenant_id, principal, bytes.fromhex(ref))).fetchone()
        if done is not None:            # submitted, and refused before it was logged (F-R6T-01)
            return CommitResult(done[2], done[0], c.open_result(c._connection(), done[1]), True, done[1])
        if _needs_deletion_confirmation(old):
            original = old["replayable_state"]
            scope = original["scope_id"]
            bulk = old["kind"] == "deletion_schedule" or original.get("execute_at") is not None
            preview = deletion.preview(c, authz.Caller(principal), scope, new_id(),
                                       {"targets": original["targets"]}, reissue_request=nid, reissue_bulk=bulk)
            if preview.outcome != "committed":
                return preview
            return {"request_id": nid, "preview_ref": preview.result_id, **preview.result["preview"]}
        return _reissue(ops, old, nid)
    with ops._lock:
        try:
            ops.log.flush_pending()
        except rl.CopyUnavailable:
            raise UpmsError("recovery_log_unavailable", pending=True, request_id=nid,
                            copy="offsite", reason="unreachable") from None
        ops._resolve_before(entry["position"])
        result = ops._resolve(entry, request_id=None)
    return _finish_reissue(ops, entry["kind"], result)


def _finish_reissue(ops, kind, result):
    if kind == "deletion_barrier" and result.outcome == "committed":
        deletion.finish(ops, result.result["deletion_id"])
        deletion.seal_pending_receipt(ops.committer, result.result_id)
    elif result.outcome == "committed" and result.result.get("barrier_cutoff") is not None:
        if kind in ("correction", "redaction"):
            ops.handlers[kind].finish(result)
        elif kind == "session_grant":
            release.wait_for_senders(ops.committer, result.result["barrier_cutoff"])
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
        args = {key: s[key] for key in ("target", "tag")}
    elif kind == "redaction":
        args = {"event_revision": s["target"],
                "remove_spans": [{"byte_start": start, "byte_end": end} for start, end in s["remove_spans"]],
                "actor_session": s["actor_session"]}
    elif kind == "correction":
        args = {"target_revision": s["target"], "actor_session": s["actor_session"]}
        if s["mode"] == "retraction":
            args["retraction"] = True
        elif s["mode"] == "language_tag":
            args["language_tag"] = {key: s["language_tag"][key] for key in ("span", "tag")}
        else:
            args["replacement"] = _correction_replacement(ops, conn, s)
    elif kind == "deletion_cancel":
        args = {key: s[key] for key in ("deletion_id", "actor_session")}
    elif kind == "backup_config":
        args = {key: s[key] for key in ("replica_enabled", "targets", "recovery_public_key", "signing_public_key")}
        args["expected_revision"] = handler._current(conn)
    elif kind == "restore_review":
        args = {"scope_id": s["review_scope"], "restore_id": s["restore_id"],
                "eligible_processors": s["config"]["eligible_processors"],
                "default_session_grant": s["config"]["default_session_grant"],
                "entries": s["permission"]["entries"],
                **({"language_binding": s["config"]["language_binding"]}
                   if s["config"].get("language_binding") is not None else {})}
    else:
        raise UpmsError("unsupported_in_slice", reason="reissue_kind")
    result = ops.run(principal=old["request_binding"]["principal"], request_id=request_id,
                     operation=kind, args=args, transmitter=transmitter)
    return _finish_reissue(ops, kind, result)


# ==================================================================== kind ``restore_review`` (§14.6)

class RestoreReview:
    """``upms restore review ⟨scope⟩``: the owner confirms or changes the scope's restored
    configuration (eligible processors by exact binding, the permission entries, the default
    session grant). One log-first operation commits the new ``scope_config`` and
    ``permission_revision`` revisions, each with ``restore_ref``, and clears the scope's
    containment; its log entry carries both complete revisions (reading I-46). It does not
    resolve a ``restore_unresolved`` scope, which stays contained by §14.4's rule."""

    kind = "restore_review"

    def validate(self, args: dict) -> dict:
        """Closed and content-free before anything is logged (F-R6A-04): the grant has exactly the
        default grant's fields, each a Boolean; processors are bindings this slice knows."""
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
        row = conn.execute("SELECT owner FROM canonical.scope WHERE scope_id = %s",
                           (state["review_scope"],)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        if row[0] != principal:
            raise UpmsError("forbidden")
        _require_owner(conn, principal)

    def prepare(self, conn, principal: str, state: dict) -> Prepared:
        scope = state["review_scope"]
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
        c, p = s["config"], s["permission"]
        review_id, config_id, perm_id = entry["allocated_ids"]
        owner = entry["request_binding"]["principal"]
        for cid, kind, refs in ((review_id, "restore_review", [scope, rid]), (config_id, "scope_config", [scope]),
                                (perm_id, "permission_revision", [scope])):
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


def review(ops: LoggedOperations, *, auth: creds.Authenticator, owner_credential: bytes, scope_id: str,
           restore_id: str, eligible_processors: list, entries: list, default_session_grant: dict,
           request_id: str | None = None, language_binding: dict | None = None) -> CommitResult:
    """``upms restore review ⟨scope⟩``, by the owner's re-authenticated direct entry (§14.6)."""
    owner = owner_entry(auth, owner_credential, conninfo=ops.committer.conninfo, kms=ops.committer.kms,
                        tenant_id=ops.committer.tenant_id)
    return ops.run(principal=owner, request_id=request_id or f"review:{restore_id}:{scope_id}",
                   operation="restore_review",
                   args={"scope_id": scope_id, "restore_id": restore_id, "eligible_processors": eligible_processors,
                         "entries": entries, "default_session_grant": default_session_grant,
                         **({"language_binding": language_binding} if language_binding is not None else {})})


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
    st = conn.execute("SELECT restore_id, state, unproven_interval, continuity_candidate, cut_at, archive_id"
                      " FROM upms_meta.restore_state"
                      " WHERE tenant_id = %s ORDER BY started_at DESC LIMIT 1", (tenant_id,)).fetchone()
    if st is not None and st[1] == "closed_unproven":
        out["restore_unproven"] = {"restore_id": st[0],
                                   "interval": interval_json(st[2])}
        if st[5] is not None:
            out["acknowledgment_warning"] = WARNING.format(archive_time=utc(st[4]))
        if st[3] is not None:
            out["continuity_candidate"] = {**st[3], "candidate_digest": continuity_digest(st[3])}
    elif st is not None and st[1] != "open":
        out["restore_incomplete"] = {"restore_id": st[0], "state": st[1]}
        if st[1] == "replaying":
            if st[3] is not None:
                out["continuity_candidate"] = {**st[3], "candidate_digest": continuity_digest(st[3])}
            if st[5] is not None and st[2] is not None:
                out["acknowledgment_warning"] = WARNING.format(archive_time=utc(st[4]))
    lines = []
    for rid, lower, replaced in conn.execute(
            "SELECT restore_id, lower(unproven_interval), credentials_replaced FROM canonical.restore_record"
            " WHERE tenant_id = %s AND (proof = 'unproven_acknowledged' OR credentials_replaced IS NOT NULL)"
            " ORDER BY commit_position", (tenant_id,)):
        parts = []
        if lower is not None:
            parts.append(f"records committed after {lower.isoformat()} may be missing, including deletions,"
                         f" restrictive controls and objections")
        if replaced is not None:
            parts.append(f"credentials replaced at {replaced['at']}; earlier owner and service credentials"
                         f" no longer authenticate")
        lines.append("; ".join(parts) + f" (restore {rid})")
    out["restore_lines"] = lines
    from .restore_coverage import gap_lines

    out["restore_coverage"] = gap_lines(conn, tenant_id)
    if st is not None:
        out["restore_tiers"] = {"fidelity": "available" if st[1] == "open" else "unavailable",
                                "E0": "available" if st[1] == "open" else "unavailable", "A": "unavailable"}
    out["contained_scopes"] = [{"scope_id": s, "restore_id": r} for s, r in conn.execute(
        "SELECT scope_id, containment FROM canonical.scope WHERE tenant_id = %s AND containment IS NOT NULL"
        " ORDER BY scope_id", (tenant_id,))]
    if ops is not None:
        out["restore_unresolved"] = [{"scope_id": s, "position": p} for s, p in sorted(ops.contained.items())]
    return out
