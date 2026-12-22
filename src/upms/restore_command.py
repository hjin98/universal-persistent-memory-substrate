"""Owner restore orchestration and the disposable cluster used to validate a cut."""
from __future__ import annotations

import argparse
import contextlib
import ctypes
import fcntl
from dataclasses import replace
from datetime import datetime, timezone
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import time

import psycopg

from . import archive, backup, backup_worker, credentials, crypto, delivery, gateb_entry, gateb_lock, recovery_log, restore
from .client import Client
from .errors import UpmsError, restore_diagnostic
from .ids import is_id, new_id
from .capture import parse_payload_ref


@contextlib.contextmanager
def checked(step, reason, *, recovering=None):
    try:
        yield
    except (OSError, ValueError, psycopg.Error, subprocess.SubprocessError, delivery._Injected) as error:
        fields = {"step": step, "reason": reason}
        if isinstance(error, psycopg.Error) and error.sqlstate is not None:
            fields["sqlstate"] = error.sqlstate
        if recovering is not None:
            diagnosis = _pg_start_check(recovering, fallback=None)
            if (diagnosis is None and reason == "connection_refused"
                    and not (Path(recovering.pg_data) / "postmaster.pid").exists()):
                diagnosis = "server_not_running"
            if diagnosis is not None:
                fields["recovery"] = diagnosis
        raise UpmsError("restore_incomplete", **fields) from None


_VERIFY_FAILURES = (
    (rb"checksum mismatch for file", "pg_verify_checksum"),
    (rb"present (?:on disk but not in the manifest|in the manifest but not on disk)", "pg_verify_file_set"),
    (rb"has size .* on disk but size .* in the manifest", "pg_verify_file_size"),
    (rb"(?:could not parse backup manifest|manifest checksum mismatch)", "pg_verify_manifest"),
)


def pg(cfg, command, *args):
    reason = "pg_promote" if command == "pg_ctl" else command
    cmd = [os.path.join(cfg.pg_bin, command), *args]
    with checked("load", reason):
        if command != "pg_verifybackup":
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120, check=True)
            return
        # This is a short, disposable diagnostic. The verifier stops at the
        # first error, and the path and message never reach the caller.
        result = subprocess.run([cmd[0], "--exit-on-error", *args], stdout=subprocess.DEVNULL,
                                stderr=subprocess.PIPE, timeout=120)
        if result.returncode:
            reason = next((name for pattern, name in _VERIFY_FAILURES if re.search(pattern, result.stderr)), reason)
            raise UpmsError("restore_incomplete", step="load", reason=reason)


def peer_configuration(cfg, user):
    pg_dir = Path(cfg.pg_data)
    (pg_dir / "pg_hba.conf").write_text("local all all peer map=upms\n")
    roles = (user, "upms_core", "upms_worker", "upms_backup")
    (pg_dir / "pg_ident.conf").write_text("".join(f"upms {user} {role}\n" for role in roles))



# These PostgreSQL messages identify failures of the recovery checks. Only
# their mapped names leave the job, never the PostgreSQL log or its paths.
_PG_START_FAILURES = (
    (rb"recovery ended before configured recovery target was reached", "recovery_target_not_reached"),
    (rb"^recovery has paused\s*$", "recovery_target_paused"),
    (rb"requested WAL segment .* (?:has already been removed|could not be restored)", "wal_segment_missing"),
    (rb"could not (?:open|restore) (?:file|WAL segment) .*\b[0-9A-F]{24}\b.*"
     rb"(?:No such file or directory|not found)", "wal_segment_missing"),
    (rb"(?:requested timeline .* (?:not in this server's history|not a child|does not contain)"
     rb"|recovery target timeline .* does not exist|belongs to a different timeline)", "timeline_mismatch"),
    (rb"WAL ends before end of online backup", "wal_backup_end_missing"),
    (rb"could not locate a valid checkpoint record", "wal_checkpoint_missing"),
    (rb"has invalid permissions", "pg_data_permissions"),
)
_START_LOG_LIMIT = 64 << 10
_PG_LOG_LABEL = re.compile(rb"\b(FATAL|PANIC|ERROR|LOG|STATEMENT|DETAIL|HINT|CONTEXT):")


def _pg_start_check(cfg, *, fallback="pg_start"):
    path = Path(cfg.data_dir) / "pg.log"
    try:
        with path.open("rb") as log:
            log.seek(max(0, path.stat().st_size - _START_LOG_LIMIT))
            for line in reversed(log.read(_START_LOG_LIMIT).splitlines()):
                label = _PG_LOG_LABEL.search(line)
                if label is None or label[1] not in (b"FATAL", b"PANIC", b"ERROR", b"LOG"):
                    continue
                message = line[label.end():].lstrip()
                if message.startswith(b"database system is ready to accept connections"):
                    break
                if message.startswith(b"database system is shut down"):
                    fallback = "server_not_running"
                if (message.startswith(b"database system is ready to accept read-only connections")
                        and fallback in (None, "pg_start")):
                    fallback = "read_only_after_recovery"
                for pattern, reason in _PG_START_FAILURES:
                    if re.search(pattern, message):
                        return reason
    except OSError:
        pass
    return fallback


@contextlib.contextmanager
def cluster(cfg, *, fresh, extra_options=""):
    from .daemon import pg_start, pg_stop

    user = getpass.getuser()
    if fresh:
        pg(cfg, "initdb", "-D", cfg.pg_data, "--data-checksums", "-A", "peer", "-E", "UTF8",
           "--locale=C", "-U", user)
    with checked("load", "peer_configuration"):
        peer_configuration(cfg, user)
    try:
        with checked("load", "pg_start"):
            try:
                pg_start(cfg, extra_options=extra_options)
            except subprocess.CalledProcessError:
                raise UpmsError("restore_incomplete", step="load", reason=_pg_start_check(cfg)) from None
        if fresh:
            with checked("load", "database_create"), psycopg.connect(
                    cfg.super_conninfo(user, "postgres"), autocommit=True) as conn:
                conn.execute(psycopg.sql.SQL("CREATE DATABASE {}").format(psycopg.sql.Identifier(cfg.database)))
        yield cfg.super_conninfo(user)
    except BaseException:
        # Stop the cluster even if pg_ctl failed after starting it. Keep the
        # original diagnostic if the cleanup command itself cannot run.
        with contextlib.suppress(OSError, subprocess.SubprocessError):
            pg_stop(cfg)
        raise
    else:
        with checked("load", "pg_stop"):
            pg_stop(cfg)


_RECOVERY_WAIT_SECONDS = 120
_RECOVERY_POLL_SECONDS = 0.25
_PG_PROBE_SECONDS = 2


def wait_for_recovery(cfg, admin, *, timeout=_RECOVERY_WAIT_SECONDS):
    """Wait for SQL readiness after pg_ctl accepts the recovering postmaster."""
    from .daemon import pg_running

    deadline = time.monotonic() + timeout
    reason = "recovery_wait_timeout"
    probe = [os.path.join(cfg.pg_bin, "psql"), "-X", "-w", "-Atq", "--dbname", admin,
             "--command", "SELECT pg_catalog.pg_is_in_recovery()"]
    with checked("load", "recovery_probe", recovering=cfg):
        while (remaining := deadline - time.monotonic()) > 0:
            try:
                if not pg_running(cfg, timeout=min(_PG_PROBE_SECONDS, remaining)):
                    reason = "server_not_running"
                    break
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                result = subprocess.run(probe, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, timeout=min(_PG_PROBE_SECONDS, remaining))
                if result.returncode == 0 and result.stdout.strip() == b"f":
                    return
            except subprocess.TimeoutExpired:
                pass
            time.sleep(max(0, min(_RECOVERY_POLL_SECONDS, deadline - time.monotonic())))

    diagnosis = _pg_start_check(cfg, fallback=None)
    raise UpmsError("restore_incomplete", step="load", reason=reason, recovery=diagnosis)


@gateb_entry.guarded(lambda instance, *args, **kwargs: instance.cfg, gateb_entry.Transaction.LAUNCH)
def guard_archive(instance, signing_public, owner):
    """Write and read back a local archive, before allowing the serving process to exit."""
    cfg = instance.cfg
    signing = instance.kms.get_secret(archive.SIGNING_SECRET)
    if signing is None or archive.signing_public_hex(signing) != signing_public:
        raise UpmsError("archive_identity_mismatch")
    with instance.archives.busy, psycopg.connect(instance.core_conninfo, autocommit=True) as conn:
        if conn.execute("SELECT 1 FROM canonical.release_right WHERE tenant_id = %s"
                        " AND state IN ('sending', 'uncertain') LIMIT 1", (cfg.tenant,)).fetchone():
            raise UpmsError("restore_incomplete", reason="outstanding_send")
        current = backup.current_config(conn, cfg.tenant)
        if current is None or not current["recovery_public_key"]:
            raise UpmsError("archive_failed", reason="incomplete", part="recovery_key")
        writer = instance.archives.writer()
        from .reconcile import target_history

        history = target_history(conn, cfg.tenant)
        if any(t["class"] != "remote" and writer._inside_allocation(t["locator"]["path"])
               for t in history.values()):
            raise UpmsError("restore_incomplete", reason="archive_target_inside_replacement")
        root = os.path.join(cfg.owner_dir, "restore-archives")
        if writer._inside_allocation(root):
            raise UpmsError("archive_failed", reason="target_unavailable")
        os.makedirs(root, mode=0o700, exist_ok=True)
        if os.path.islink(root) or os.stat(root).st_mode & 0o077:
            raise UpmsError("archive_failed", reason="target_unavailable")
        active = current["targets"]
        guard = next((t for t in active if t["class"] == "local" and t["locator"]["path"] == root), None)
        if guard is None:
            guard = next((t for t in history.values()
                          if t["class"] == "local" and t["locator"]["path"] == root), None)
        if guard is None:
            guard = backup._check_target({"target_id": new_id(), "class": "local", "policy": "dated",
                                          "locator": {"path": root}})
        temporary = guard not in active

        def configure(targets):
            outcome = backup.set_config(instance.logged, owner=owner, targets=targets,
                                        replica_enabled=current["replica_enabled"],
                                        recovery_public_key=current["recovery_public_key"],
                                        signing_public_key=current["signing_public_key"])
            if outcome.outcome != "committed":
                raise UpmsError("archive_failed", reason="incomplete", part="restore_guard_target")

        if temporary:
            configure([*active, guard])
        try:
            outcomes = writer.run(targets=[guard["target_id"]])
            if len(outcomes) != 1 or outcomes[0].state != "current":
                raise UpmsError("archive_failed", reason="verification_failed", part="restore_guard")
            outcome = outcomes[0]
            copy = next(c for c in writer.copies(guard["target_id"]) if c["backup_id"] == outcome.backup_id)
        finally:
            if temporary:
                configure(active)
        instance.failpoints.hit("restore.after_live_archive")
        return {"name": copy["name"], "cut": copy["cut"], "cut_at": copy["cut_at"]}


def _settings(log_key, revision_lists, surviving=None, replica=None):
    """Target history may reach beyond the cut in an authenticated log."""
    targets = {}
    revisions = list(revision_lists)
    for copy, raw in (("local", surviving), ("offsite", replica)):
        if raw is None:
            continue
        chain = restore._chain(log_key, raw, torn_tail_allowed=copy == "local", copy=copy)
        committed = {entry.body["decides"] for entry in chain if entry.body["kind"] == "commit"}
        for entry in chain:
            if entry.body["kind"] == "backup_config" and entry.position in committed:
                revisions.append(entry.body["replayable_state"])
    for revision in revisions:
        for target in revision["targets"]:
            bound = backup._check_target(target)
            tid = bound["target_id"]
            if tid in targets and backup._binding(bound) != backup._binding(targets[tid]):
                raise UpmsError("plan_invalid", reason="target_rebound")
            targets[tid] = bound
    return list(targets.values())


def refresh_continuity(cfg, conn, basis):
    """Retain every authenticated marker observed and check again immediately before the answer."""
    kms = crypto.LocalKeyStore(cfg.key_store, create=False)
    signing = kms.get_secret(archive.SIGNING_SECRET)
    signing_public = archive.signing_public_hex(signing) if signing is not None else None
    revisions = [{"targets": row[0]} for row in conn.execute(
        "SELECT targets FROM canonical.backup_config WHERE tenant_id = %s ORDER BY revision_no", (cfg.tenant,))]
    settings = _settings(kms.get_secret(restore.LOG_KEY_SECRET), revisions, _local_log(cfg.local_log))
    with tempfile.TemporaryDirectory(prefix="upms-markers-", dir=gateb_entry.temporary_parent()) as work:
        with _transfer(cfg, work, any(t["class"] == "remote" for t in settings)) as transfer:
            targets = [_MarkerTarget(t, transfer) for t in settings]
            observed, unreachable = restore.observed_markers(cfg.tenant, signing_public, targets)
    markers = {restore.continuity_digest(m): m for m in (*basis["markers"], *observed)}
    listed = sorted(markers.values(), key=lambda m: (m["position"], m["time"], m["target"]))
    eligible = basis["eligible"] and all(m["position"] < basis["position"] for m in listed)
    return {**basis, "markers": listed, "unreachable": unreachable, "eligible": eligible}


class _MarkerTarget:
    def __init__(self, settings, transfer):
        self.settings, self.transfer = settings, transfer
        self.target_id = settings["target_id"]

    def _open(self):
        dump = self.transfer.config_dump() if self.settings["class"] == "remote" and self.transfer else None
        backup.require_off_scratch(backup.scratch_refusal(self.settings, dump, read=True))
        if self.settings["class"] == "remote" and self.transfer is not None:
            return self.transfer.target(self.settings)
        return backup.open_target(self.settings)

    def names(self):
        return self._open().names()

    def head(self, name, size):
        return self._open().head(name, size)


@contextlib.contextmanager
def _transfer(cfg, work, needed):
    if not needed:
        yield None
        return
    location = os.path.join(cfg.owner_dir, "backup", "rclone.conf")
    lock = _transfer_lock(Path(location).parent, Path(work), cfg.tenant)
    with backup_worker.start(location, cfg.tenant, lock, data_dir=cfg.data_dir, restore_reader=True) as session:
        yield session


@contextlib.contextmanager
def _transfer_lock(private, work, tenant):
    # All readers of this provider configuration share the snapshot namespace.
    # A dead parent leaves the lock with the worker until the transfer has stopped.
    lock_path = work / "transfer.lock"
    if not private.is_symlink() and private.is_dir():
        lock_path = private / (".restore-reader-" + tenant)
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield fd
    finally:
        os.close(fd)


def _archive_source(cfg, name, kit, work):
    if os.path.isfile(name):
        return archive.validate(name, kit, os.path.join(work, "verified"), pg_bin=cfg.pg_bin)
    if ":" not in name:
        raise UpmsError("archive_failed", reason="target_unavailable")
    backend, path = name.split(":", 1)
    folder, basename = path.rsplit("/", 1) if "/" in path else ("", path)
    if not archive.NAME.fullmatch(basename):
        raise UpmsError("archive_failed", reason="target_unavailable")
    local = os.path.join(work, "source.upmsarc")
    with _transfer(cfg, work, True) as transfer:
        settings = backup._check_target({"target_id": new_id(), "class": "remote", "policy": "single",
                                         "locator": {"remote": backend, "path": folder, "backend": "local"}})
        backup.require_off_scratch(backup.scratch_refusal(settings, transfer.config_dump(), read=True))
        target = transfer.target(settings)
        target.fetch(basename, local)
    return archive.validate(local, kit, os.path.join(work, "verified"), pg_bin=cfg.pg_bin)


def _read_kit(cfg, args):
    try:
        kit = archive.Kit.parse(Path(args.kit).read_text())
        if args.recovery_key:
            kit = replace(kit, recovery_identity=Path(args.recovery_key).read_text().strip())
    except (ValueError, OSError):
        raise UpmsError("recovery_key_mismatch") from None
    if kit.instance != cfg.tenant:
        raise UpmsError("archive_identity_mismatch")
    return kit


@gateb_entry.guarded(lambda instance, **kwargs: instance.cfg, gateb_entry.Transaction.LAUNCH)
def repair_payloads(instance, *, archive_name, kit_path, recovery_key):
    """Verify the whole archive and every selected digest before publishing any object."""
    cfg = instance.cfg
    require_inputs_off_scratch(archive_name, kit_path, recovery_key)
    args = argparse.Namespace(kit=kit_path, recovery_key=recovery_key)
    kit = _read_kit(cfg, args)
    recovered = 0
    with tempfile.TemporaryDirectory(prefix="payload-repair-", dir=cfg.data_dir) as work:
        validated = _archive_source(cfg, archive_name, kit, work)
        if validated.manifest["tenant_id"] != cfg.tenant:
            raise UpmsError("archive_identity_mismatch")
        parts = validated.manifest["parts"]
        with instance.committer._commit_lock, psycopg.connect(instance.core_conninfo, autocommit=True) as conn:
            candidates = []
            remaining = dict(instance.payload_repairs)
            from . import mirror

            secondary = mirror.pending_copy(instance.committer)
            for revision, ref in mirror.live_references(conn, cfg.tenant):
                if remaining.get(revision) != ref:
                    continue
                unit, digest, run = parse_payload_ref(ref)
                part = f"payloads/{unit}"
                if part not in parts:
                    continue
                if parts[part] != digest:
                    raise UpmsError("archive_failed", reason="verification_failed", part="payloads")
                candidates.append((revision, unit, digest, run, validated.part(part)))
            try:
                for revision, unit, digest, run, path in candidates:
                    data = Path(path).read_bytes()
                    if hashlib.sha256(data).hexdigest() != digest:
                        raise UpmsError("archive_failed", reason="verification_failed", part="payloads")
                    staged = instance.store.find_staged(run, unit, digest) or instance.store.stage(run, unit, data)
                    instance.store.publish(staged, repair=True)
                    instance.store.make_durable(unit, digest)
                    if secondary is not None:
                        mirror.copy(instance.store, secondary, unit, digest, run, repair=True)
                    recovered += 1
                    remaining.pop(revision)
            finally:
                instance.payload_repairs = remaining
    return {"repaired": recovered}


def _scratch(base, socket, cfg):
    os.mkdir(base, 0o700)
    return replace(cfg, data_dir=base, pg_socket_dir=socket,
                   owner_dir=os.path.join(base, "restore-owner"),
                   service_dir=os.path.join(base, "credentials"))


def _approved(prompt):
    try:
        return input(prompt + " Type yes to continue: ").strip() == "yes"
    except EOFError:
        return False


def _local_log(path):
    try:
        return Path(path).read_bytes()
    except FileNotFoundError:
        return None
    except OSError:
        raise UpmsError("recovery_log_unavailable", copy="local", reason="io_error") from None


def _replica_log(path):
    if path is None:
        return None
    from .replica_log import LogClient

    copy = LogClient(path)
    try:
        copy.sync()
        return b"".join(copy.frames())
    except recovery_log.CopyUnavailable:
        return None


def _stage_archive(cfg, stage, validated, work, args, hook, *, in_place, gap_end):
    surviving = _local_log(cfg.local_log) if in_place else None
    replica = _replica_log(args.replica_log)
    if surviving is not None:
        # Pass a private copy; proof comes from its configured provenance, established before copying.
        local = os.path.join(work, "surviving.log")
        archive._write_file(local, surviving)
    else:
        local = None
    key = bytes.fromhex(validated.keys()["log_key"])
    with open(validated.part("config/backup_config.json")) as settings:
        targets = _settings(key, json.load(settings), surviving, replica)
    with _transfer(cfg, work, any(t["class"] == "remote" for t in targets) and replica is not None) as transfer:
        marker_targets = [_MarkerTarget(t, transfer) for t in targets]
        with cluster(stage, fresh=True) as admin:
            with checked("load", "archive_load"):
                result = restore.begin(
                    validated, admin_conninfo=admin, core_conninfo=stage.core_conninfo(), data_dir=stage.data_dir,
                    pg_bin=stage.pg_bin, cfg=stage, confirm=lambda _: True,
                    credentials=credentials.CredentialPlaces(stage.owner_dir, stage.service_dir),
                    surviving_log=local, surviving_log_in_place=in_place, replica_log=replica,
                    targets=marker_targets, fault_class="corruption" if in_place else (args.fault_class or "machine_loss"),
                    gap_end=gap_end, replica_log_socket=args.replica_log, scratch=args.test,
                    hook=hook, stage_only=True, empty_cluster=True)
            if args.test:
                with checked("load", "archive_validation"):
                    report = archive.check_test_restore(validated, admin)
                    if not report["ok"]:
                        raise UpmsError("archive_failed", reason="verification_failed", part="test_restore")
                rid = result["restore_id"]
                with psycopg.connect(stage.core_conninfo(), autocommit=True) as conn:
                    conn.execute("UPDATE upms_meta.restore_state SET state = 'replaying' WHERE restore_id = %s", (rid,))
                with checked("replay", "logged_replay"):
                    report["replay"] = restore._complete(
                        core_conninfo=stage.core_conninfo(), places=restore.Places(stage.data_dir, stage.key_store),
                        restore_id=rid, hook=hook, scratch=True)
                return report
            return result


def _provision_pending(stage, cfg, rid):
    source = credentials.CredentialPlaces(stage.owner_dir, stage.service_dir)
    target = credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)
    credentials.remove_stale_pending(target, keep=rid)
    for principal in source.places():
        final = target.path(principal)
        relative = os.path.relpath(final, cfg.data_dir)
        if not relative.startswith("../"):
            final = os.path.join(stage.data_dir, relative)
        destination = credentials.pending_name(final, rid)
        origin = credentials.pending_name(source.path(principal), rid)
        if origin != destination:
            credentials._write_secret(destination, credentials.read_credential(origin))
            os.unlink(origin)


def _preserve_service_files(stage, cfg, source_dir=None):
    relative = os.path.relpath(cfg.service_dir, cfg.data_dir)
    if relative.startswith("../"):
        return  # the existing provisioned service files live outside the replaced directory
    source = credentials.CredentialPlaces(cfg.owner_dir, source_dir or cfg.service_dir)
    target = credentials.CredentialPlaces(cfg.owner_dir, os.path.join(stage.data_dir, relative))
    for service in target.places()[1:]:
        credentials._write_secret(target.path(service), credentials.read_credential(source.path(service)))


def _published_name(cfg, identity):
    data = Path(cfg.data_dir)
    return data.with_name(f".{data.name}.restore-{identity}")


def _sync_directory(path):
    credentials._fsync_dir(os.fspath(path))


def _retired(data):
    marker = data / ".restore-retired"
    try:
        fd = os.open(marker, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError
            kind, sep, identity = os.read(fd, 64).decode("ascii").strip().partition(":")
        finally:
            os.close(fd)
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        raise UpmsError("restore_incomplete", reason="replacement_marker") from None
    # Pre-repair markers did not attest that the old directory was archived.
    if not sep:
        kind, identity = "retain", kind
    if kind not in ("archived", "retain") or not is_id(identity):
        raise UpmsError("restore_incomplete", reason="replacement_marker")
    return data.with_name(f".{data.name}.restore-{identity}"), kind


def _staging_dirs(data):
    if not data.parent.exists():
        return []
    prefix = f".{data.name}.restore-"
    return sorted(path for path in data.parent.iterdir()
                  if path.name.startswith(prefix) and path.name != prefix + "tests"
                  and (path.is_symlink() or path.is_dir()))


def _test_root(data):
    return data.with_name(f".{data.name}.restore-tests")


def _test_root_exists(root):
    try:
        st = root.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.geteuid() or st.st_mode & 0o077:
        raise UpmsError("restore_incomplete", reason="test_restore_directory")
    return True


def _test_jobs(root):
    return sorted(path for path in root.iterdir()
                  if path.name.startswith("job-") and not path.is_symlink() and path.is_dir())


def restore_custody(data_dir):
    """Staging, scratch jobs and retained clusters are custody until removed."""
    data = Path(data_dir)
    try:
        paths = _staging_dirs(data)
        retired = _retired(data) if paths else None
    except (OSError, UpmsError):
        return [{"kind": "restore_staging", "state": "unknown_custody"}]
    custody = [{"kind": "retained_instance" if retired and path == retired[0] else "restore_staging",
                "state": "unknown_custody"} for path in paths]
    root = _test_root(data)
    try:
        jobs = _test_jobs(root) if _test_root_exists(root) else []
    except (OSError, UpmsError):
        return [*custody, {"kind": "test_restore", "state": "unknown_custody"}]
    custody.extend({"kind": "test_restore", "state": "unknown_custody"} for _ in jobs)
    return custody


@gateb_entry.guarded(lambda cfg, *args, **kwargs: cfg, gateb_entry.Transaction.LAUNCH,
                    paths=lambda cfg, old, **kwargs: (old, kwargs.get("cluster_dir")))
def _remove_stage(cfg, old, *, cluster_dir=None):
    from .daemon import pg_running, pg_stop

    data = old if cluster_dir is None else cluster_dir
    if old.is_symlink() or data.is_symlink() or (data / "pg").is_symlink():
        raise UpmsError("restore_incomplete", reason="restore_staging_unsafe")
    staging = replace(cfg, data_dir=str(data))
    with checked("cutover", "restore_staging_cleanup"):
        if (data / "pg").exists() and pg_running(staging, timeout=5):
            pg_stop(staging)
            if pg_running(staging, timeout=5):
                raise UpmsError("restore_incomplete", reason="restore_staging_running")
        shutil.rmtree(old)
        try:
            old.lstat()
        except FileNotFoundError:
            _sync_directory(old.parent)
        else:
            raise UpmsError("restore_incomplete", reason="restore_staging_cleanup")


@gateb_entry.guarded(lambda cfg: cfg, gateb_entry.Transaction.LAUNCH)
def cleanup_retired(cfg):
    """Only an archive-first exchange authorizes removing the replaced cluster."""
    data = Path(cfg.data_dir)
    retired = _retired(data)
    if retired is None:
        return
    old, kind = retired
    if old.is_symlink() or old.exists() and not old.is_dir():
        raise UpmsError("restore_incomplete", reason="replacement_marker")
    if old.is_dir():
        if kind == "retain":
            return
        _remove_stage(cfg, old)
    (data / ".restore-retired").unlink()
    _sync_directory(data)


@gateb_entry.guarded(lambda cfg: cfg, gateb_entry.Transaction.LAUNCH)
def sweep_staging(cfg):
    data = Path(cfg.data_dir)
    retired = _retired(data)
    for path in _staging_dirs(data):
        if retired is None or path != retired[0]:
            _remove_stage(cfg, path)
    cleanup_retired(cfg)


def _publish(stage, cfg, replacing, identity, *, archived=False):
    restore.require_no_source_stage(stage.data_dir)
    dest = Path(cfg.data_dir)
    if replacing:
        if dest.is_symlink() or _retired(dest) is not None:
            raise UpmsError("restore_incomplete", reason="retained_replacement")
        kind = "archived" if archived else "retain"
        archive._write_file(os.path.join(stage.data_dir, ".restore-retired"), f"{kind}:{identity}".encode())
        _sync_directory(stage.data_dir)
        # Atomic directory exchange on the bound Linux host; both clusters are stopped.
        libc = ctypes.CDLL(None, use_errno=True)
        exchange = libc.renameat2
        exchange.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
        if exchange(-100, os.fsencode(stage.data_dir), -100, os.fsencode(dest), 2):
            raise UpmsError("restore_incomplete", reason="replacement_exchange")
    else:
        os.rename(stage.data_dir, dest)
    _sync_directory(dest.parent)
    if replacing:
        cleanup_retired(cfg)


@gateb_entry.guarded(lambda cfg, staging: cfg, gateb_entry.Transaction.LAUNCH)
def _discard_stage(cfg, staging):
    if staging.is_dir():
        retired = _retired(Path(cfg.data_dir))
        if retired is None or staging != retired[0]:
            _remove_stage(cfg, staging)


def _live_proof(args):
    if not args.reason or not args.reason.strip() or len(args.reason) > 1024:
        raise UpmsError("plan_invalid", reason="reason_required")
    try:
        return getpass.getpass("Live owner credential: ").strip()
    except EOFError:
        raise UpmsError("forbidden", reason="reauthentication_required") from None


def _stop_live(cfg, validated, args):
    places = credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)
    proof = _live_proof(args)
    with Client.from_places(cfg.socket, places, "cli") as client:
        return client.call("restore_prepare_live", credential=proof, reason=args.reason, confirmed=True,
                           archive_id=validated.archive_id, cut=validated.manifest["cut"],
                           signing_public=validated.kit_signing_public_key)


def _guard_stopped(cfg, source, args, hook):
    from .daemon import Instance, pg_running, pg_start, pg_stop

    proof = _live_proof(args)
    started = False
    instance = None
    try:
        with checked("cutover", "live_instance_unreadable"):
            if not pg_running(cfg, timeout=5):
                started = True
                pg_start(cfg)
            try:
                instance = Instance(cfg)
            except (crypto.KmsUnavailable, UpmsError):
                raise UpmsError("restore_incomplete", reason="live_instance_unreadable") from None
            instance.authenticator.start(instance.places)
            try:
                owner = restore.owner_entry(instance.authenticator, bytes.fromhex(proof),
                                            conninfo=instance.core_conninfo, kms=instance.kms,
                                            tenant_id=cfg.tenant)
            except (ValueError, UpmsError):
                raise UpmsError("forbidden", reason="reauthentication_required") from None
            instance.start()
            if (instance.archives is None or instance.logged is None
                    or not instance.configuration_applied()):
                raise UpmsError("restore_incomplete", reason="live_instance_unreadable")
            with instance.committer.disk.monitoring():
                result = guard_archive(instance, source.kit_signing_public_key, owner)
            hook("restore.after_live_archive")
            return result
    finally:
        try:
            if instance is not None:
                instance.close()
                instance.store.close()
        finally:
            if started:
                pg_stop(cfg)


def _run_archive(cfg, args, work, hook):
    from .daemon import pg_running, pg_stop, runtime_lock

    started_at = datetime.now(timezone.utc)
    with checked("load", "archive_validation"):
        kit = _read_kit(cfg, args)
        source = _archive_source(cfg, args.archive, kit, work)
    if source.manifest["tenant_id"] != cfg.tenant:
        raise UpmsError("archive_identity_mismatch")
    offer = {k: source.manifest[k] for k in ("archive_id", "cut", "cut_at", "created_at")}
    for name in ("cut_at", "created_at"):
        offer[name] = restore.utc(datetime.fromisoformat(offer[name]))
    if not args.test:
        print(json.dumps(offer, sort_keys=True), flush=True)
        if not _approved("Restore the displayed cut?"):
            return {"state": "not_confirmed"}
    with tempfile.TemporaryDirectory(
            prefix="ur-", dir=work if args.test else gateb_entry.temporary_parent()) as socket:
        if args.test:
            stage = _scratch(str(Path(work) / "data"), socket, cfg)
            return _stage_archive(cfg, stage, source, work, args, hook, in_place=False, gap_end=None)
        with contextlib.ExitStack() as stack:
            if Path(cfg.data_dir).is_symlink() or _retired(Path(cfg.data_dir)) is not None:
                raise UpmsError("restore_incomplete", reason="retained_replacement")
            try:
                stack.enter_context(restore_lease(cfg))
                guard = None
            except UpmsError as error:
                if error.fields.get("reason") != "instance_running":
                    raise
                if not os.path.lexists(cfg.data_dir):
                    with gateb_entry.route(cfg, distinct=True) as (_, enrolled_host):
                        if enrolled_host:
                            raise gateb_entry.refusal("distinct_target_unproved")
                guard = _stop_live(cfg, source, args)
                stack.enter_context(runtime_lock(cfg, blocking=True))
            replacing = Path(cfg.data_dir).exists()
            if replacing and guard is None:
                guard = _guard_stopped(cfg, source, args, hook)
            if replacing and pg_running(cfg):
                pg_stop(cfg)
                if pg_running(cfg):
                    raise UpmsError("restore_incomplete", reason="live_database_running")

            identity = new_id()
            staging = _published_name(cfg, identity)
            stage = _scratch(str(staging), socket, cfg)
            try:
                result = _stage_archive(cfg, stage, source, work, args, hook, in_place=replacing,
                                        gap_end=(datetime.fromisoformat(guard["cut_at"]) if guard else started_at))
                hook("restore.before_exchange")
                with checked("cutover", "new_credentials"):
                    _provision_pending(stage, cfg, result["restore_id"])
                with checked("cutover", "replacement_exchange"):
                    _publish(stage, cfg, replacing, identity, archived=guard is not None)
                if guard is not None:
                    result["local_archive"] = guard
                return result
            finally:
                _discard_stage(cfg, staging)


def add_arguments(parser):
    parser.add_argument("--archive")
    parser.add_argument("--kit")
    parser.add_argument("--recovery-key")
    parser.add_argument("--reason")
    parser.add_argument("--replica-log")
    parser.add_argument("--fault-class", choices=sorted(restore.FAULT_CLASSES))
    parser.add_argument("--from", dest="source")
    parser.add_argument("--kms")
    parser.add_argument("--mirror")
    parser.add_argument("--credentials-from")
    parser.add_argument("--physical-id")
    parser.add_argument("--test", action="store_true")


@contextlib.contextmanager
def _test_lock(root, *, blocking):
    fd = os.open(root / "lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise UpmsError("restore_incomplete", reason="test_restore_directory")
        try:
            fcntl.flock(fd, fcntl.LOCK_EX if blocking else fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            if blocking:
                raise
            yield False
        else:
            yield True
    finally:
        os.close(fd)


def _sweep_test_jobs(cfg, root):
    """The caller holds the exclusive scratch lock."""
    for job in _test_jobs(root):
        _remove_stage(cfg, job, cluster_dir=job / "data")


@gateb_entry.guarded(lambda cfg: cfg, gateb_entry.Transaction.LAUNCH)
def sweep_test_jobs(cfg):
    root = _test_root(Path(cfg.data_dir))
    gateb_entry.require_off_scratch(root)
    with checked("prepare", "test_restore_directory"):
        if _test_root_exists(root):
            with _test_lock(root, blocking=False) as acquired:
                if acquired:
                    _sweep_test_jobs(cfg, root)


@contextlib.contextmanager
def _test_work(cfg):
    root = _test_root(Path(cfg.data_dir))
    root.mkdir(mode=0o700, exist_ok=True)
    _test_root_exists(root)
    with _test_lock(root, blocking=False) as acquired:
        if not acquired:
            raise UpmsError("restore_incomplete", reason="test_restore_running")
        _sweep_test_jobs(cfg, root)
        work = Path(tempfile.mkdtemp(prefix="job-", dir=root))
        try:
            yield str(work)
        finally:
            _remove_stage(cfg, work, cluster_dir=work / "data")


@contextlib.contextmanager
def restore_lease(cfg):
    from .daemon import runtime_lock

    acquisitions = gateb_entry.endpoint_locks_for(cfg)
    if acquisitions is None:
        with gateb_entry.endpoint_route(cfg), runtime_lock(cfg):
            yield
    else:
        try:
            for acquisition in acquisitions:
                acquisition.check()
        except (OSError, gateb_lock.LockUnavailable):
            raise UpmsError("forbidden", reason="runtime_directory") from None
        yield


@contextlib.contextmanager
def _restore_work(cfg, scratch, *, distinct=False, transaction=gateb_entry.Transaction.LAUNCH, extra=()):
    from .daemon import require_no_launch_record, runtime_lock

    if scratch:
        with contextlib.ExitStack() as job:
            job.enter_context(gateb_entry.admit_direct(cfg, transaction,
                                                       extra=(_test_root(Path(cfg.data_dir)), *extra)))
            with runtime_lock(cfg, suffix=".cutover"):
                require_no_launch_record(cfg, allow_missing_directory=True)
                work = job.enter_context(_test_work(cfg))
            # The legacy test-job lock now protects the isolated work directory.
            yield work
        return
    # Upgrade and daemon startup acquire this lock before the runtime lease.
    # A journal cannot appear between ordinary admission and replacement.
    data = Path(cfg.data_dir)
    distinct = distinct and not os.path.lexists(data)
    with contextlib.ExitStack() as held:
        held.enter_context(gateb_entry.admit_direct(cfg, transaction, distinct=distinct, extra=(data.parent, *extra)))
        if gateb_entry.endpoint_locks_for(cfg) is None:
            held.enter_context(runtime_lock(cfg, suffix=".cutover"))
        require_no_launch_record(cfg, allow_missing_directory=True)
        sweep_staging(cfg)
        with tempfile.TemporaryDirectory(prefix=f".{data.name}.restore-work-", dir=data.parent) as work:
            yield work


def configured_inputs(args):
    """Explicit filesystem inputs to restore, separate from the archive ID."""
    return tuple(Path(value).absolute() for value in (
        args.kit, args.replica_log, args.source, args.kms, args.mirror, args.credentials_from) if value is not None)


def require_inputs_off_scratch(name, *paths):
    """Refuse scratch inputs that are not operands of ``route``. An archive name may be no file."""
    if name and os.path.isfile(name):
        paths = (name, *paths)
    gateb_entry.require_off_scratch(*(Path(path).absolute() for path in paths if path))


def main(cfg, argv):
    parser = argparse.ArgumentParser(prog="upms restore")
    add_arguments(parser)
    args = parser.parse_args(argv)
    from .daemon import _log

    hook = delivery.Failpoints.parse(os.environ.get("UPMS_TEST_FAILPOINTS"),
                                    log=lambda name: _log("failpoint", name=name)).hit
    try:
        archive = (args.archive and args.kit and args.source is None
                   and args.fault_class in (None, "machine_loss", "corruption"))
        physical = args.fault_class in ("node_loss", "site_loss", "corruption") and not args.test
        transaction = (gateb_entry.Transaction.LAUNCH if archive or physical or args.test
                       else gateb_entry.Transaction.IN_PROCESS)
        distinct = bool(not args.test and (archive or physical))
        require_inputs_off_scratch(args.archive, args.recovery_key)
        with (checked("prepare", "working_directory"),
              _restore_work(cfg, args.test, distinct=distinct, transaction=transaction,
                            extra=configured_inputs(args)) as work):
            if archive:
                result = _run_archive(cfg, args, work, hook)
            elif physical:
                from .physical_restore import run

                result = run(cfg, args, work, hook)
            else:
                raise UpmsError("plan_invalid", reason="restore_source")
        print(json.dumps(result, sort_keys=True))
        return 0
    except UpmsError as error:
        from .physical_restore import VERIFICATION_PARTS

        part = error.fields.get("part")
        if error.code == "archive_failed" and isinstance(part, str) and part in VERIFICATION_PARTS:
            print(f"upms: {error.code} part={part}", file=os.sys.stderr)
        else:
            print(f"upms: {restore_diagnostic(error)}", file=os.sys.stderr)
    except (recovery_log.LogError, recovery_log.CopyUnavailable) as error:
        print(f"upms: {restore_diagnostic(recovery_log.refusal(error))}", file=os.sys.stderr)
    return 1
