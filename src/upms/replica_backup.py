"""Physical replica backups and encrypted WAL, for a bound secondary repository.

PostgreSQL's archive_command stages completed segments on the primary. Only
encrypted objects cross to the secondary repository. A base's end LSN and
the later canonical snapshot's LSN delimit the required archived WAL.
"""
from __future__ import annotations

import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile
from contextlib import contextmanager, nullcontext

import psycopg
from psycopg.types.range import Range
import pyrage
from pyrage import x25519

from .db.serving import connect
from . import archive, backup_work, canonical, gateb_entry, mirror, mount_io, secondary_custody
from .capture import parse_payload_ref
from .errors import UpmsError
from .ids import is_id, new_id

RETENTION = dt.timedelta(days=7)
SECRET = "upms/physical_backup_key"
WAL_NAME = re.compile(r"[A-F0-9]{24}")
BACKUP_HISTORY_NAME = re.compile(r"[A-F0-9]{24}\.[A-F0-9]{8}\.backup")
SPOOL_STAGE = ".partial."
PUBLICATION_TEMP = ".tmp."
UNIDENTIFIED = "unidentified"
KINDS = ("base", "payload_snapshot", "key_inventory_snapshot")
NAMES = ("base.age", "payloads.age", "keys.age")
FLUSH_BYTES = 128 << 20


def now():
    return dt.datetime.now(dt.timezone.utc)


def day_due(last, at):
    return last is None or last.astimezone(dt.timezone.utc).date() < at.astimezone(dt.timezone.utc).date()


def lsn_bytes(value):
    high, low = value.split("/")
    return (int(high, 16) << 32) | int(low, 16)


def wal_names(timeline, start, end, segment_bytes, *, end_exclusive=False):
    """Cover the WAL after the streamed base through the cut's final required byte."""
    first, last = lsn_bytes(start), lsn_bytes(end)
    if end_exclusive:
        last -= 1
    if first > last:
        raise ValueError("the backup ends after its bound cut")
    per_log = (1 << 32) // segment_bytes
    return [f"{timeline:08X}{number // per_log:08X}{number % per_log:08X}"
            for number in range(first // segment_bytes, last // segment_bytes + 1)]


def cut_wal_is_present(root, segments):
    return all((root / (name + ".age")).is_file() for name in segments)


def _sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _digest(path):
    with path.open("rb") as file:
        digest = hashlib.sha256()
        while block := file.read(1 << 20):
            mount_io.checkpoint()
            digest.update(block)
        return digest.hexdigest()


def _publish(source, dest, *, admit=nullcontext):
    """Atomically install immutable bytes and verify an earlier attempt on retry."""
    installed = False
    try:
        if not dest.is_file():
            mount_io.checkpoint()
            with (tempfile.NamedTemporaryFile(prefix=f"{PUBLICATION_TEMP}{dest.name}.", dir=dest.parent) as output,
                  source.open("rb") as file):
                mount_io.checkpoint()
                backup_work.mark(output.fileno(), "physical")
                dirty = 0
                while block := file.read(1 << 20):
                    mount_io.checkpoint()
                    output.write(block)
                    dirty += len(block)
                    if dirty >= FLUSH_BYTES:
                        output.flush()
                        mount_io.checkpoint()
                        os.fdatasync(output.fileno())
                        dirty = 0
                output.flush()
                mount_io.checkpoint()
                os.fsync(output.fileno())
                mount_io.checkpoint()
                _sync_dir(dest.parent)
                try:
                    with admit():
                        mount_io.checkpoint()
                        os.link(output.name, dest)
                        installed = True
                        mount_io.checkpoint()
                        installed = False
                except FileExistsError:
                    pass
        mount_io.checkpoint()
        if _digest(source) != _digest(dest):
            raise UpmsError("archive_failed", reason="verification_failed", part="physical_backup")
        with dest.open("rb") as file:
            os.fsync(file.fileno())
        mount_io.checkpoint()
        _sync_dir(dest.parent)
        mount_io.checkpoint()
    except mount_io.Unavailable:
        if installed:
            _remove_artifact(dest)
        raise


def _artifact_name(name):
    if name.startswith(PUBLICATION_TEMP):
        artifact, dot, suffix = name.removeprefix(PUBLICATION_TEMP).rpartition(".")
        return artifact if dot and re.fullmatch(r"[a-z0-9_]+", suffix) else None
    return name


def _publication_residue(dest):
    return [entry for entry in dest.parent.iterdir()
            if entry.name.startswith(PUBLICATION_TEMP) and _artifact_name(entry.name) == dest.name]


def _remove_artifact(dest, *staged):
    """Remove the identified artifact and its publication residue before a custody exit."""
    if not os.path.lexists(dest.parent):
        # The root caller syncs the parent of an absent bundle directory.
        return
    if dest.parent.is_symlink():
        raise OSError("physical backup artifact directory is a symlink")
    for path in (*staged, *_publication_residue(dest)):
        with backup_work.directory(path.parent) as parent:
            try:
                backup_work.remove_temporary(parent, path.name, "physical", private=True, alias=dest.name)
            except FileNotFoundError:
                if os.path.lexists(path):
                    raise
    dest.unlink(missing_ok=True)
    _sync_dir(dest.parent)
    if any(os.path.lexists(path) for path in (dest, *staged)) or _publication_residue(dest):
        raise OSError("physical backup artifact remains")


def _spool_artifacts(entries):
    artifacts = {}
    unidentified = False
    for entry in entries:
        name = _artifact_name(entry.name.removeprefix(SPOOL_STAGE))
        if name is not None and WAL_NAME.fullmatch(name) and not entry.is_symlink() and entry.is_file():
            artifacts[name] = "wal_segment"
        else:
            unidentified = True
    return artifacts, unidentified


def _secondary_artifacts(entries, artifacts):
    directories = []
    unidentified = False
    kinds = dict(zip(NAMES, KINDS)) | {"cut.age": "base"}
    for entry in entries:
        mount_io.checkpoint()
        if entry.name == "lost+found" and not entry.is_symlink() and entry.is_dir() and not any(entry.iterdir()):
            directories.append(entry)
            continue
        if not entry.is_symlink() and entry.is_dir() and is_id(entry.name):
            directories.append(entry)
            for member in entry.iterdir():
                mount_io.checkpoint()
                name = _artifact_name(member.name)
                if name in kinds and not member.is_symlink() and member.is_file():
                    artifacts[f"{entry.name}/{name if name in NAMES else 'base.age'}"] = kinds[name]
                else:
                    unidentified = True
            continue
        name = _artifact_name(entry.name)
        if (name is not None and name.endswith(".age") and WAL_NAME.fullmatch(name.removesuffix(".age"))
                and not entry.is_symlink() and entry.is_file()):
            artifacts[name] = "wal_segment"
        else:
            unidentified = True
    return unidentified, directories


def spool(segment, filename, directory):
    """The primary's archive command. PostgreSQL retains WAL until this succeeds."""
    if BACKUP_HISTORY_NAME.fullmatch(filename):
        # The streamed base carries its own backup_label for recovery.
        return
    if not WAL_NAME.fullmatch(filename):
        # Timeline changes need their own recovery boundary; do not claim a
        # timeline history file or a nonstandard segment was archived.
        raise ValueError("unsupported WAL archive name")
    with _spool_lock(directory) as parent:
        source, dest = Path(segment), Path(directory) / filename
        staged = dest.with_name(SPOOL_STAGE + filename)
        if not dest.is_file():
            if os.path.lexists(staged):
                backup_work.remove_temporary(parent, staged.name, "physical", private=True)
            with source.open("rb") as file, os.fdopen(os.open(
                    staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "wb") as output:
                shutil.copyfileobj(file, output, 1 << 20)
                output.flush()
                os.fsync(output.fileno())
            if _digest(source) != _digest(staged):
                raise UpmsError("archive_failed", reason="verification_failed", part="wal_spool")
            os.link(staged, dest)
        if _digest(source) != _digest(dest):
            raise UpmsError("archive_failed", reason="verification_failed", part="wal_spool")
        with dest.open("rb") as file:
            os.fsync(file.fileno())
        _sync_dir(dest.parent)
        staged.unlink(missing_ok=True)
        _sync_dir(dest.parent)


@contextmanager
def _spool_lock(directory, *, blocking=True):
    with backup_work.directory(directory) as fd:
        fcntl.flock(fd, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        yield fd


def _seal(source, dest, recipient):
    with source.open("rb") as file, dest.open("xb") as output:
        pyrage.encrypt_io(file, output, [recipient])
        output.flush()
        os.fsync(output.fileno())


class Repository:
    def __init__(self, *, root, spool_dir, replication_dsn, clock=now, io=None):
        self.root = Path(root).absolute()
        self.io = io or mount_io.Mount()
        self.pinned_target = None
        self.spool = Path(spool_dir).parent.resolve() / Path(spool_dir).name
        self.replication_dsn = replication_dsn
        self.clock = clock
        self.last_failure = None
        self.observed_target = None
        self._base_retry_at = self._retry_rewrite = None

    @property
    def target_id(self):
        return self.bound_target()

    def bound_target(self, *, short=False):
        return self.io.call(self._target_id, short=short)

    def _target_id(self):
        self._pin_root()
        if self.root.resolve() != self.root:
            raise backup_work.Unproved("repository_binding_changed")
        return self.pinned_target

    def _pin_root(self):
        if self.pinned_target is None:
            gateb_entry.require_off_scratch(self.root)
            mount_io.checkpoint()
            root = self.root.resolve()
            mount_io.checkpoint()
            self.root = root
            self.pinned_target = secondary_custody.identity("repository", os.fspath(root))

    @gateb_entry.guarded(lambda self, instance: instance.cfg, gateb_entry.Transaction.LAUNCH)
    def tick(self, instance):
        try:
            data = instance.cfg.data_dir
            # A second physical tick skips this lease. Custody and commits wait
            # only for the separate producer/commit fences at local effects.
            with backup_work._lock(data, fcntl.LOCK_EX, ".physical") as fd, backup_work.inherit(fd):
                self._tick(instance)
        except Exception as error:
            self._record_failure(error)
            raise

    def _record_failure(self, error):
        self.last_failure = {"kind": type(error).__name__, "at": self.clock().astimezone(dt.timezone.utc).isoformat()}

    @contextmanager
    def _publication(self, instance):
        with backup_work.producer(instance.cfg.data_dir), instance.committer._commit_lock:
            if not instance.replica.active or instance.replica.backups is not self:
                raise UpmsError("replica_unavailable")
            yield

    def _catalog_spool(self, committer):
        artifacts, unidentified = _spool_artifacts(self.spool.iterdir())
        self._catalog(committer, "primary_spool", artifacts, unidentified, [self.spool])

    def _catalog_secondary(self, committer, *, short=False):
        target_id = self.bound_target(short=short)
        known = self._catalog_names(committer, "secondary", target_id)
        artifacts = {}

        def scan():
            observed = {}
            try:
                unknown, directories = _secondary_artifacts(self.root.iterdir(), observed)
            except OSError as error:
                return observed, True, [], error
            return observed, unknown, [*directories, self.root], None

        try:
            artifacts, unidentified, directories, error = self.io.call(scan, short=short)
            if error is not None:
                self._record_failure(error)
            self._catalog(committer, "secondary", artifacts, unidentified, directories,
                          target_id=target_id, short=short, known=known)
        except OSError as error:
            self._record_failure(error)
            if short and isinstance(error, mount_io.Unavailable):
                raise
            # No partial or late listing proves absence.
            self._catalog(committer, "secondary", artifacts, True, [], target_id=target_id, known=known)
        self.observed_target = target_id

    def target_reachable(self, target, *, short=False):
        try:
            if target == "secondary":
                def scan():
                    self._target_id()
                    return _secondary_artifacts(self.root.iterdir(), {})
                self.io.call(scan, short=short)
            else:
                _spool_artifacts(self.spool.iterdir())
        except mount_io.Unavailable:
            raise
        except OSError:
            return False
        return True

    @staticmethod
    def _catalog_names(committer, target, target_id):
        with connect(committer.conninfo, autocommit=True) as conn:
            return {name for name, in conn.execute(
                "SELECT location FROM canonical.backup_inventory WHERE tenant_id = %s"
                " AND kind <> 'archive' AND target = %s AND exit_basis IS NULL"
                " AND secondary_target IS NOT DISTINCT FROM %s", (committer.tenant_id, target, target_id))}

    def _catalog(self, committer, target, artifacts, unidentified, directories, *,
                 target_id=None, short=False, known=None):
        if known is None:
            known = self._catalog_names(committer, target, target_id)
        if unidentified:
            artifacts[UNIDENTIFIED] = "physical_residual"
        clear_unknown = not unidentified and UNIDENTIFIED in known
        names = artifacts.keys() - known
        if not names and not clear_unknown:
            return
        if clear_unknown:
            def sync():
                for directory in directories:
                    mount_io.checkpoint()
                    _sync_dir(directory)
            if target == "secondary":
                self.io.call(sync, short=short)
            else:
                sync()
        at = self.clock().astimezone(dt.timezone.utc)

        def record(txn):
            for name in sorted(names):
                kind = artifacts[name]
                positions = Range(0, txn.position + 1) if kind == "wal_segment" else Range(None, None)
                rewrite = self._wal_rewrite(txn, name) if kind == "wal_segment" else None
                due = None if kind == "physical_residual" else at + RETENTION
                self._inventory(txn, kind, name, positions, at, due, state="staged",
                                target=target, secondary_target=target_id, key_rewrite_position=rewrite)
            if clear_unknown:
                txn.conn.execute(
                    "UPDATE canonical.backup_inventory SET state = 'removed', may_exist = false,"
                    " exit_basis = 'verified_removal', state_at = %s WHERE tenant_id = %s"
                    " AND kind = 'physical_residual' AND target = %s AND exit_basis IS NULL"
                    " AND secondary_target IS NOT DISTINCT FROM %s",
                    (txn.committed_at, txn.tenant_id, target, target_id))

        committer.internal(record)

    def _tick(self, instance):
        replica = instance.replica
        work = Path(instance.cfg.data_dir) / "replica-backup"
        at = self.clock().astimezone(dt.timezone.utc)
        # The producer lease excludes the sweep, which takes spool before commit.
        with (backup_work.producer(instance.cfg.data_dir), instance.committer._commit_lock,
              _spool_lock(self.spool)):
            self._catalog_spool(instance.committer)
            self._rotate_spool(instance.committer, work, at)
        if not replica.active or replica.mirror is None or not replica.kms_ready:
            self._catalog_secondary(instance.committer)
            return
        target_id = self.target_id
        tenant = instance.cfg.tenant
        with connect(instance.core_conninfo, autocommit=True) as conn:
            settings = dict(conn.execute(
                "SELECT name, setting FROM pg_settings WHERE name IN ('archive_mode', 'archive_timeout')"))
            if settings != {"archive_mode": "on", "archive_timeout": "60"}:
                raise UpmsError("archive_failed", reason="incomplete", part="wal_configuration")
            last_due = conn.execute(
                "SELECT max(rotation_due) FROM canonical.backup_inventory"
                " WHERE tenant_id = %s AND kind = 'base' AND current_at IS NOT NULL AND secondary_target = %s",
                (tenant, target_id)).fetchone()[0]

        last = None if last_due is None else last_due.astimezone(dt.timezone.utc) - RETENTION
        def create_root():
            self.root.mkdir(mode=0o700, exist_ok=True)
            mount_io.checkpoint()
            _sync_dir(self.root.parent)
        self.io.call(create_root)
        self._catalog_secondary(instance.committer)
        key = instance.kms.get_secret(SECRET)
        if key is None:
            # Serialize the first encryption-key creation with replica disable.
            with instance.committer._commit_lock:
                if not replica.active:
                    return
                key = instance.kms.get_secret(SECRET)
                if key is None:
                    key = str(x25519.Identity.generate()).encode("ascii")
                    instance.kms.put_secret(SECRET, key)
        recipient = x25519.Identity.from_str(key.decode("ascii")).to_public()
        pending = work / "pending"
        with backup_work.producer(instance.cfg.data_dir):
            work.mkdir(mode=0o700, exist_ok=True)
            _sync_dir(work.parent)
            for child in work.glob("building-*"):
                if is_id(child.name.removeprefix("building-")):
                    backup_work.remove_tree(child, "physical", private=True)
            _sync_dir(work)
            if pending.is_dir():
                index = json.loads((pending / "index.json").read_bytes())
                with connect(instance.core_conninfo, autocommit=True) as conn:
                    moved = conn.execute(
                        "SELECT 1 FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'base'"
                        " AND location = %s AND secondary_target IS DISTINCT FROM %s",
                        (tenant, f"{index['id']}/{NAMES[0]}", target_id)).fetchone()
                if moved or dt.datetime.fromisoformat(index["due"]) <= at:
                    backup_work.remove_tree(pending, "physical", private=True)
            with _spool_lock(self.spool), backup_work.directory(work) as parent:
                for name in os.listdir(parent):
                    if name.endswith(".age.partial") and WAL_NAME.fullmatch(name.removesuffix(".age.partial")):
                        backup_work.remove_temporary(parent, name, "physical", private=True)
        self._rotate(instance, at)
        self._send_wal(instance, work, recipient, at)
        if (not pending.is_dir() and day_due(last, at)
                and (self._base_retry_at is None or at >= self._base_retry_at)):
            try:
                with backup_work.producer(instance.cfg.data_dir):
                    self._build(instance, work, pending, recipient, at, target_id=target_id)
            except Exception:
                self._base_retry_at = at + dt.timedelta(minutes=1)
                raise
            else:
                self._base_retry_at = self._retry_rewrite = None
        if pending.is_dir():
            self._finish(instance, pending)

    def _build(self, instance, work, pending, recipient, at, *, target_id):
        tenant = instance.cfg.tenant
        identity = new_id()
        due = at + RETENTION
        scratch = work / ("building-" + identity)
        scratch.mkdir(mode=0o700)
        try:
            base, files, ready = (scratch / name for name in ("base", "files", "ready"))
            files.mkdir()
            ready.mkdir(mode=0o700)
            admission = archive.Admission(instance.cfg.data_dir, instance.cfg.allocation_bytes)
            with connect(instance.core_conninfo, autocommit=True) as conn:
                if conn.execute("SELECT count(*) FROM upms_meta.tenant").fetchone() != (1,):
                    raise UpmsError("archive_failed", reason="incomplete", part="tenant")
                estimate = conn.execute(
                    "SELECT coalesce(sum(pg_database_size(oid)), 0) FROM pg_database WHERE datallowconn").fetchone()[0]
            admission.require(int(estimate))
            with instance.committer._commit_lock:
                if not instance.replica.active:
                    return

                def stage(txn):
                    rewrite = self._physical_rewrite(txn)
                    for kind, name in zip(KINDS, NAMES):
                        self._inventory(txn, kind, f"{identity}/{name}", Range(None, None), at,
                                        due, state="staged", secondary_target=target_id,
                                        key_rewrite_position=rewrite if kind == "base" else None)
                    return rewrite

                self._retry_rewrite = instance.committer.internal(stage)
                # pg_basebackup can include WAL from the beginning of its first
                # segment. Leave the segment that spanned the rewrite behind.
                with connect(instance.core_conninfo, autocommit=True) as conn:
                    conn.execute("SELECT pg_catalog.pg_switch_wal()")
            pg_bin = instance.cfg.pg_bin
            def pg(args):
                if subprocess.run([str(Path(pg_bin) / "pg_basebackup"), *args],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                  timeout=3600, check=False, pass_fds=backup_work.child_fds()).returncode:
                    raise UpmsError("archive_failed", reason="incomplete", part="base")
            pg(["-d", self.replication_dsn, "-D", str(base), "--format=tar", "--gzip",
                "--checkpoint=fast", "--wal-method=stream", "--no-password"])
            ranges = json.loads((base / "backup_manifest").read_bytes())["WAL-Ranges"]
            if len(ranges) != 1:
                raise UpmsError("archive_failed", reason="incomplete", part="wal_timeline")

            with (admission.sampled(scratch, instance.committer.disk) as snapshot_admission,
                  instance.committer._commit_lock, connect(instance.core_conninfo) as conn):
                if not instance.replica.active:
                    return
                conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                if conn.execute("SELECT count(*) FROM upms_meta.tenant").fetchone() != (1,):
                    raise UpmsError("archive_failed", reason="incomplete", part="tenant")
                cut, cut_at, end, segment_bytes = conn.execute(
                    "SELECT last_position, clock_timestamp(), pg_current_wal_insert_lsn()::text,"
                    " pg_size_bytes(current_setting('wal_segment_size')) FROM upms_meta.tenant"
                    " WHERE tenant_id = %s", (tenant,)).fetchone()
                # PostgreSQL stops at a record start, whereas end is the insert
                # frontier. Materialize a payload-free record while the canonical
                # commit fence holds so archive recovery can reach that frontier.
                wal_end, last_segment = conn.execute(
                    "SELECT lsn::text, pg_catalog.pg_walfile_name(lsn)"
                    " FROM pg_catalog.pg_logical_emit_message(false, 'upms_recovery_cut', ''::text) AS marker(lsn)"
                ).fetchone()
                if lsn_bytes(wal_end) <= lsn_bytes(end):
                    raise UpmsError("archive_failed", reason="incomplete", part="wal_copy")
                segment = ranges[0]
                needed = wal_names(segment["Timeline"], segment["End-LSN"], wal_end,
                                   segment_bytes, end_exclusive=True)
                if needed[-1] != last_segment:
                    raise UpmsError("archive_failed", reason="incomplete", part="wal_timeline")
                payloads = files / "payloads.tar"
                with snapshot_admission.staging(tarfile.RECORDSIZE + tarfile.BLOCKSIZE) as account_padding:
                    with tarfile.open(payloads, "w") as tar:
                        for _, ref in mirror.live_references(conn, tenant):
                            unit, digest, _ = parse_payload_ref(ref)
                            ciphertext = instance.store.get(unit, digest)
                            # The temporary member coexists with its tar copy and framing.
                            need = 2 * len(ciphertext) + 4 * tarfile.BLOCKSIZE
                            with snapshot_admission.staging(need) as account:
                                staged = scratch / unit
                                staged.write_bytes(ciphertext)
                                offset = tar.offset
                                tar.add(staged, arcname=unit)
                                staged.unlink()
                                account(tar.offset - offset)
                        tar_bytes = tar.offset
                    account_padding(payloads.stat().st_size - tar_bytes)
                inventory = conn.execute(
                    "SELECT array_agg(DISTINCT scope_key_ref), coalesce(jsonb_agg(to_jsonb(k)), '[]')"
                    " FROM canonical.key_inventory k WHERE tenant_id = %s AND state <> 'destroyed'",
                    (tenant,)).fetchone()
                scopes = {ref for ref, in conn.execute(
                    "SELECT scope_key_ref FROM canonical.scope WHERE tenant_id = %s", (tenant,))}
                wrapped = instance.kms.export_scope_keys(sorted(scopes | set(inventory[0] or [])))
                data = canonical.dumps({"scope_keys": wrapped, "inventory": inventory[1]})
                sealed = pyrage.encrypt(data, [recipient])
                with snapshot_admission.staging(len(sealed)):
                    archive._write_file(str(ready / "keys.age"), sealed)

            with tarfile.open(files / "base.tar", "w") as tar:
                for entry in sorted(base.iterdir()):
                    admission.require(entry.stat().st_size)
                    tar.add(entry, arcname=entry.name)
            for filename, encrypted in zip(("base.tar", "payloads.tar"), NAMES[:2]):
                source = files / filename
                admission.require(source.stat().st_size)
                _seal(source, ready / encrypted, recipient)
            index = {"id": identity, "cut": cut, "cut_at": cut_at.astimezone(dt.timezone.utc).isoformat(),
                     "lsn": end, "wal_end": wal_end, "wal": needed, "due": due.isoformat()}
            (files / "cut.json").write_bytes(canonical.dumps(index))
            _seal(files / "cut.json", ready / "cut.age", recipient)
            archive._write_file(str(ready / "index.json"), canonical.dumps(index))
            _sync_dir(ready)
            os.rename(ready, pending)
            _sync_dir(work)
        finally:
            backup_work.remove_tree(scratch, "physical", private=True)

    def _physical_rewrite(self, txn):
        conn, tenant = txn.conn, txn.tenant_id
        prior = self._retry_rewrite
        if prior is not None and not conn.execute(
                "SELECT 1 FROM canonical.key_inventory WHERE tenant_id=%s"
                " AND (wrapped_removed_position > %s"
                " OR (wrapped_removed_position IS NULL AND destroyed_position > %s))"
                " UNION ALL SELECT 1 FROM upms_meta.hub_custody_exit WHERE tenant_id=%s AND commit_position>%s LIMIT 1",
                (tenant, prior, prior, tenant, prior)).fetchone():
            return prior
        try:
            with conn.transaction():
                rewritten, = conn.execute("SELECT upms_meta.rewrite_key_inventory()").fetchone()
                if not rewritten:
                    return None
        except psycopg.Error:
            # A refused or failed rewrite has no exclusion proof. The staged
            # and published base remain on the custody ledger until rotation.
            return None
        conn.execute(
            "INSERT INTO upms_meta.key_inventory_rewrite (tenant_id, wal_segment, commit_position)"
            " SELECT %s, pg_walfile_name(pg_current_wal_insert_lsn()), %s",
            (tenant, txn.position))
        return txn.position

    def _send_wal(self, instance, work, recipient, at):
        target_id = self.target_id
        with _spool_lock(self.spool):
            segments = sorted(self.spool.iterdir())
        for segment in segments:
            if not instance.replica.active:
                return
            if not WAL_NAME.fullmatch(segment.name):
                continue
            dest = self.root / (segment.name + ".age")
            with connect(instance.core_conninfo, autocommit=True) as conn:
                found = conn.execute(
                    "SELECT state, exit_basis FROM canonical.backup_inventory WHERE tenant_id = %s"
                    " AND kind = 'wal_segment' AND location = %s AND target = 'secondary' AND secondary_target = %s"
                    " ORDER BY (exit_basis IS NULL) DESC, commit_position DESC LIMIT 1",
                    (instance.cfg.tenant, dest.name, target_id)).fetchone()
            if found == ("current", None) and not self.io.call(dest.is_file):
                raise UpmsError("archive_failed", reason="incomplete", part="wal_copy")
            staged = work / dest.name
            if found is None:
                def record(txn):
                    self._inventory(txn, "wal_segment", dest.name, Range(0, txn.position + 1),
                                    at, at + RETENTION, state="staged", secondary_target=target_id,
                                    key_rewrite_position=self._wal_rewrite(txn, dest.name))
                instance.committer.internal(record)
            if found is None or found == ("staged", None):
                # Retain an encrypted staging file across an uncertain publish.
                # Encrypting the same segment again produces different bytes.
                with backup_work.producer(instance.cfg.data_dir), _spool_lock(self.spool):
                    if not staged.is_file():
                        if not segment.is_file():
                            continue
                        candidate = staged.with_name(staged.name + ".partial")
                        _seal(segment, candidate, recipient)
                        os.replace(candidate, staged)
                        _sync_dir(work)
                self.io.call(_publish, staged, dest, admit=mount_io.admission,
                             guard=lambda: self._publication(instance))
            with (backup_work.producer(instance.cfg.data_dir), instance.committer._commit_lock,
                  _spool_lock(self.spool)):
                if not instance.replica.active:
                    return
                if found is None or found == ("staged", None):
                    instance.committer.internal(lambda txn: txn.conn.execute(
                        "UPDATE canonical.backup_inventory SET state = 'current', state_at = %s, current_at = %s"
                        " WHERE tenant_id = %s AND location = %s AND target = 'secondary' AND state = 'staged'"
                        " AND secondary_target = %s",
                        (txn.committed_at, txn.committed_at, txn.tenant_id, dest.name, target_id)))
                self._remove_spooled(instance.committer, work, [segment.name])
        _sync_dir(work)

    def _remove_spooled(self, committer, work, names):
        for name in names:
            _remove_artifact(work / (name + ".age"), work / (name + ".age.partial"))
            _remove_artifact(self.spool / name, self.spool / (SPOOL_STAGE + name))
        committer.internal(lambda txn: txn.conn.execute(
            "UPDATE canonical.backup_inventory SET state = 'removed', may_exist = false,"
            " exit_basis = 'verified_removal', state_at = %s WHERE tenant_id = %s"
            " AND target = 'primary_spool' AND location = ANY(%s) AND exit_basis IS NULL",
            (txn.committed_at, txn.tenant_id, names)))

    def _rotate_spool(self, committer, work, at):
        with connect(committer.conninfo, autocommit=True) as conn:
            due = [name for name, in conn.execute(
                "SELECT location FROM canonical.backup_inventory WHERE tenant_id = %s"
                " AND target = 'primary_spool' AND kind = 'wal_segment' AND exit_basis IS NULL"
                " AND rotation_due <= %s", (committer.tenant_id, at)) if WAL_NAME.fullmatch(name)]
        if due:
            self._remove_spooled(committer, work, due)

    def _finish(self, instance, pending):
        if instance.replica.active and self._publish_pending(instance, pending):
            with backup_work.producer(instance.cfg.data_dir):
                backup_work.remove_tree(pending, "physical", private=True)

    def _publish_pending(self, instance, pending):
        index = json.loads((pending / "index.json").read_bytes())
        if not is_id(index["id"]) or any(not WAL_NAME.fullmatch(wal) for wal in index["wal"]):
            raise UpmsError("archive_failed", reason="verification_failed", part="recovery_cut")
        identity = index["id"]

        locations = [f"{identity}/{name}" for name in NAMES]
        target_id = self.target_id
        with connect(instance.core_conninfo, autocommit=True) as conn:
            rows = dict(conn.execute("SELECT location, state FROM canonical.backup_inventory WHERE tenant_id = %s"
                                     " AND location = ANY(%s) AND target = 'secondary' AND exit_basis IS NULL"
                                     " AND secondary_target = %s", (instance.cfg.tenant, locations, target_id)))
        if set(rows) != set(locations) or set(rows.values()) not in ({"staged"}, {"current"}):
            raise UpmsError("archive_failed", reason="verification_failed", part="backup_inventory")
        def install():
            if not cut_wal_is_present(self.root, index["wal"]):
                return False
            dest = self.root / identity
            with mount_io.admission():
                mount_io.checkpoint()
                dest.mkdir(mode=0o700, exist_ok=True)
            _sync_dir(dest.parent)
            for name in (*NAMES, "cut.age"):
                mount_io.checkpoint()
                _publish(pending / name, dest / name, admit=mount_io.admission)
            return True

        if not self.io.call(install, guard=lambda: self._publication(instance)):
            return
        if set(rows.values()) == {"staged"}:
            cut = index["cut"]

            def finish(txn):
                txn.conn.execute(
                    "UPDATE canonical.backup_inventory SET state = 'current', state_at = %s, current_at = %s,"
                    " covered_positions = CASE WHEN kind = 'base' THEN %s::int8range ELSE %s::int8range END,"
                    " cut_at = %s WHERE tenant_id = %s AND location = ANY(%s)"
                    " AND state = 'staged' AND target = 'secondary' AND secondary_target = %s",
                    (txn.committed_at, txn.committed_at, Range(0, cut + 1), Range(cut, cut + 1),
                     dt.datetime.fromisoformat(index["cut_at"]), txn.tenant_id, locations, target_id))
            with instance.committer._commit_lock:
                if not instance.replica.active:
                    return
                instance.committer.internal(finish)
        return True

    @staticmethod
    def _wal_rewrite(txn, name):
        segment = name.removesuffix(".age")
        rewrite, = txn.conn.execute(
            "SELECT max(commit_position) FROM upms_meta.key_inventory_rewrite"
            " WHERE tenant_id = %s AND left(wal_segment, 8) = %s AND wal_segment < %s",
            (txn.tenant_id, segment[:8], segment)).fetchone()
        return rewrite

    @staticmethod
    def _inventory(txn, kind, path, positions, cut_at, due, *, state="current", target="secondary",
                   key_rewrite_position=None, secondary_target=None):
        txn.insert("backup_inventory", {"backup_id": new_id(), "kind": kind, "location": path, "target": target,
                                        "covered_positions": positions, "rotation_due": due, "cut_at": cut_at,
                                        "state": state, "state_at": txn.committed_at, "may_exist": True,
                                        "current_at": txn.committed_at if state == "current" else None,
                                        "key_rewrite_position": key_rewrite_position,
                                        "secondary_target": secondary_target})

    @staticmethod
    def inventory(conn, tenant, current=None):
        copies = []
        for identity, kind, location, target, state, positions, basis, due, target_id in conn.execute(
                "SELECT backup_id, kind, location, target, state, covered_positions, exit_basis, rotation_due,"
                " secondary_target FROM canonical.backup_inventory WHERE tenant_id = %s AND kind <> 'archive'"
                " AND target IN ('secondary', 'primary_spool') ORDER BY rotation_due, kind, location", (tenant,)):
            item = {"backup_id": identity, "kind": kind, "location": location, "target": target, "state": state,
                    "covered_positions": [positions.lower, positions.upper], "exit_basis": basis,
                    "rotation_due": None if due is None else due.astimezone(dt.timezone.utc).isoformat()}
            if target_id is not None:
                item.update(target_id=target_id, target_state="bound" if target_id == current else "former")
            copies.append(item)
        return copies

    def status(self, conn, tenant):
        if self.observed_target is None:
            return {"current_cut": None, "last_failure": self.last_failure, "coverage": "unknown"}
        row = conn.execute(
            "SELECT upper(covered_positions) - 1, cut_at FROM canonical.backup_inventory"
            " WHERE tenant_id = %s AND target = 'secondary' AND kind = 'base' AND state = 'current'"
            " AND exit_basis IS NULL AND rotation_due > %s AND secondary_target = %s ORDER BY cut_at DESC LIMIT 1",
            (tenant, self.clock(), self.observed_target)).fetchone()
        cut = None if row is None else {"position": row[0], "at": row[1].astimezone(dt.timezone.utc).isoformat()}
        return {"current_cut": cut, "last_failure": self.last_failure}

    def _rotate(self, instance, at):
        with connect(instance.core_conninfo, autocommit=True) as conn:
            due = conn.execute(
                "SELECT backup_id, location, kind FROM canonical.backup_inventory WHERE tenant_id = %s"
                " AND kind <> 'archive' AND target = 'secondary'"
                " AND exit_basis IS NULL AND rotation_due <= %s AND secondary_target = %s",
                (instance.cfg.tenant, at, self.target_id)).fetchall()
        def remove():
            identities, bundles = [], set()
            for identity, location, kind in due:
                mount_io.checkpoint()
                path = Path(location)
                if kind == "wal_segment" and len(path.parts) == 1 and WAL_NAME.fullmatch(path.stem) and path.suffix == ".age":
                    _remove_artifact(self.root / path)
                elif kind in KINDS and len(path.parts) == 2 and is_id(path.parts[0]) and path.name in NAMES:
                    bundle = self.root / path.parts[0]
                    _remove_artifact(self.root / path)
                    if kind == "base":
                        _remove_artifact(bundle / "cut.age")
                    bundles.add(bundle)
                else:
                    continue
                identities.append(identity)
            for bundle in bundles:
                mount_io.checkpoint()
                if bundle.is_dir() and not any(bundle.iterdir()):
                    bundle.rmdir()
            if identities:
                _sync_dir(self.root)
            return identities

        if due and (identities := self.io.call(remove)):
            instance.committer.internal(lambda txn: txn.conn.execute(
                "UPDATE canonical.backup_inventory SET state = 'removed', may_exist = false,"
                " exit_basis = 'verified_removal', state_at = %s WHERE tenant_id = %s AND backup_id = ANY(%s)",
                (txn.committed_at, txn.tenant_id, identities)))


def main():
    from .terminal import ArgumentParser

    parser = ArgumentParser()
    parser.add_argument("segment")
    parser.add_argument("filename")
    parser.add_argument("directory")
    args = parser.parse_args()
    try:
        gateb_entry.require_off_scratch(Path(args.directory).absolute())
        spool(args.segment, args.filename, args.directory)
    except (OSError, ValueError, UpmsError):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
