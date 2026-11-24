"""Owner restore orchestration and the disposable cluster used to validate a cut."""
from __future__ import annotations

import argparse
import contextlib
import ctypes
import fcntl
from dataclasses import replace
from datetime import datetime, timezone
import getpass
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import psycopg

from . import archive, backup, backup_worker, credentials, crypto, delivery, recovery_log, restore
from .client import Client
from .errors import UpmsError
from .ids import is_id, new_id


def pg(cfg, command, *args):
    result = subprocess.run([os.path.join(cfg.pg_bin, command), *args],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    if result.returncode:
        raise UpmsError("restore_incomplete", reason=command)


def peer_configuration(cfg, user):
    pg_dir = Path(cfg.pg_data)
    (pg_dir / "pg_hba.conf").write_text("local all all peer map=upms\n")
    roles = (user, "upms_core", "upms_worker", "upms_backup")
    (pg_dir / "pg_ident.conf").write_text("".join(f"upms {user} {role}\n" for role in roles))


@contextlib.contextmanager
def cluster(cfg, *, fresh, extra_options=""):
    from .daemon import pg_start, pg_stop

    user = getpass.getuser()
    if fresh:
        pg(cfg, "initdb", "-D", cfg.pg_data, "--data-checksums", "-A", "peer", "-E", "UTF8",
           "--locale=C", "-U", user)
    peer_configuration(cfg, user)
    try:
        pg_start(cfg, extra_options=extra_options)
        if fresh:
            with psycopg.connect(cfg.super_conninfo(user, "postgres"), autocommit=True) as conn:
                conn.execute(psycopg.sql.SQL("CREATE DATABASE {}").format(psycopg.sql.Identifier(cfg.database)))
        yield cfg.super_conninfo(user)
    finally:
        pg_stop(cfg)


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


def _settings(log_key, revision_lists, *raw_logs):
    """Target history may reach beyond the cut in an authenticated log."""
    targets = {}
    revisions = list(revision_lists)
    for raw in raw_logs:
        if raw is None:
            continue
        chain = restore._chain(log_key, raw, torn_tail_allowed=True)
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
    with tempfile.TemporaryDirectory(prefix="upms-markers-") as work:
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
    # Backup's process owns provider credentials and the transport, as on the serving path.
    with open(os.path.join(work, "transfer.lock"), "a+b") as lock:
        with backup_worker.start(location, cfg.tenant, lock.fileno(), restore_reader=True) as session:
            yield session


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
            result = restore.begin(
                validated, admin_conninfo=admin, core_conninfo=stage.core_conninfo(), data_dir=stage.data_dir,
                pg_bin=stage.pg_bin, cfg=stage, confirm=lambda _: True,
                credentials=credentials.CredentialPlaces(stage.owner_dir, stage.service_dir),
                surviving_log=local, surviving_log_in_place=in_place, replica_log=replica,
                targets=marker_targets, fault_class="corruption" if in_place else (args.fault_class or "machine_loss"),
                gap_end=gap_end, hook=hook, stage_only=True, empty_cluster=True)
            if args.test:
                report = archive.check_test_restore(validated, admin)
                if not report["ok"]:
                    raise UpmsError("archive_failed", reason="verification_failed", part="test_restore")
                rid = result["restore_id"]
                with psycopg.connect(stage.core_conninfo(), autocommit=True) as conn:
                    conn.execute("UPDATE upms_meta.restore_state SET state = 'replaying' WHERE restore_id = %s", (rid,))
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


def cleanup_retired(cfg):
    """After exchange, the replacement owns the only marker authorizing this cleanup."""
    marker = Path(cfg.data_dir) / ".restore-retired"
    if not marker.is_file():
        return
    identity = marker.read_text().strip()
    if not is_id(identity):
        raise UpmsError("restore_incomplete", reason="replacement_marker")
    old = _published_name(cfg, identity)
    if old.is_symlink():
        raise UpmsError("restore_incomplete", reason="replacement_marker")
    if old.is_dir():
        shutil.rmtree(old)
        _sync_directory(old.parent)
    marker.unlink()
    _sync_directory(marker.parent)


def _publish(stage, cfg, replacing, identity):
    dest = Path(cfg.data_dir)
    if replacing:
        archive._write_file(os.path.join(stage.data_dir, ".restore-retired"), identity.encode())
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


def _stop_live(cfg, validated, args):
    if not args.reason or not args.reason.strip():
        raise UpmsError("plan_invalid", reason="reason_required")
    places = credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)
    try:
        proof = getpass.getpass("Live owner credential: ").strip()
    except EOFError:
        raise UpmsError("forbidden", reason="reauthentication_required") from None
    with Client.from_places(cfg.socket, places, "cli") as client:
        return client.call("restore_prepare_live", credential=proof, reason=args.reason, confirmed=True,
                           archive_id=validated.archive_id, cut=validated.manifest["cut"],
                           signing_public=validated.kit_signing_public_key)


def _run_archive(cfg, args, work, hook):
    from .daemon import pg_running, pg_stop, runtime_lock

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
    identity = new_id()
    staging = Path(work) / "data" if args.test else _published_name(cfg, identity)
    with tempfile.TemporaryDirectory(prefix="ur-", dir=work if args.test else None) as socket:
        stage = _scratch(str(staging), socket, cfg)
        try:
            if args.test:
                return _stage_archive(cfg, stage, source, work, args, hook, in_place=False, gap_end=None)
            with runtime_lock(cfg, suffix=".cutover"), contextlib.ExitStack() as stack:
                try:
                    stack.enter_context(runtime_lock(cfg))
                    guard = None
                except UpmsError as error:
                    if error.fields.get("reason") != "instance_running":
                        raise
                    guard = _stop_live(cfg, source, args)
                    stack.enter_context(runtime_lock(cfg, blocking=True))
                replacing = Path(cfg.data_dir).exists()
                if replacing and guard is None and (args.fault_class != "corruption" or pg_running(cfg)):
                    raise UpmsError("restore_incomplete", reason="live_confirmation_required")
                if replacing and pg_running(cfg):
                    pg_stop(cfg)
                    if pg_running(cfg):
                        raise UpmsError("restore_incomplete", reason="live_database_running")
                result = _stage_archive(cfg, stage, source, work, args, hook, in_place=replacing,
                                        gap_end=(datetime.fromisoformat(guard["cut_at"]) if guard
                                                 else datetime.now(timezone.utc) if replacing else None))
                _provision_pending(stage, cfg, result["restore_id"])
                _publish(stage, cfg, replacing, identity)
                if guard is not None:
                    result["local_archive"] = guard
                return result
        finally:
            marker = Path(cfg.data_dir) / ".restore-retired"
            if staging.is_dir() and not (marker.is_file() and marker.read_text().strip() == identity):
                shutil.rmtree(staging)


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
def _test_work(cfg):
    from .daemon import pg_running, pg_stop

    data = Path(cfg.data_dir)
    root = data.with_name(f".{data.name}.restore-tests")
    root.mkdir(mode=0o700, exist_ok=True)
    st = root.lstat()
    if not root.is_dir() or root.is_symlink() or st.st_uid != os.geteuid() or st.st_mode & 0o077:
        raise UpmsError("restore_incomplete", reason="test_restore_directory")
    fd = os.open(root / "lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        for stale in root.iterdir():
            if not stale.name.startswith("job-") or stale.is_symlink() or not stale.is_dir():
                continue
            staging = replace(cfg, data_dir=str(stale / "data"))
            if pg_running(staging):
                pg_stop(staging)
                if pg_running(staging):
                    raise UpmsError("restore_incomplete", reason="test_restore_running")
            shutil.rmtree(stale)
        with tempfile.TemporaryDirectory(prefix="job-", dir=root) as work:
            yield work
    finally:
        os.close(fd)


def main(cfg, argv):
    parser = argparse.ArgumentParser(prog="upms restore")
    add_arguments(parser)
    args = parser.parse_args(argv)
    from .daemon import _log

    hook = delivery.Failpoints.parse(os.environ.get("UPMS_TEST_FAILPOINTS"),
                                    log=lambda name: _log("failpoint", name=name)).hit
    try:
        working = _test_work(cfg) if args.test else tempfile.TemporaryDirectory(prefix="upms-restore-")
        with working as work:
            if args.archive and args.kit and args.source is None and args.fault_class in (None, "machine_loss", "corruption"):
                result = _run_archive(cfg, args, work, hook)
            elif args.fault_class in ("node_loss", "site_loss", "corruption") and not args.test:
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
            print(f"upms: {error.code}", file=os.sys.stderr)
    except recovery_log.LogError:
        print("upms: recovery_log_unavailable", file=os.sys.stderr)
    except (OSError, ValueError, psycopg.Error, subprocess.SubprocessError, delivery._Injected):
        print("upms: restore_incomplete", file=os.sys.stderr)
    return 1
