"""Recover the promoted standby or a 15b base, WAL, payload and key cut."""
from __future__ import annotations

import contextlib
from datetime import datetime
import getpass
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import sys
import tarfile
import tempfile
from types import SimpleNamespace

import psycopg
from psycopg.types.range import Range
import pyrage
from pyrage import x25519
from cryptography.exceptions import InvalidTag

from . import (archive, archive_ops, credentials, crypto, gateb_entry, mirror, recovery_log, replica_backup, restore,
               restore_command as command)
from .capture import parse_payload_ref
from .db import migrate
from .errors import UpmsError
from .ids import is_id, new_id
from .objectstore import ObjectStore, ObjectUnavailable

_ISOLATE = "-c archive_mode=off -c synchronous_standby_names='' -c primary_conninfo='' -c primary_slot_name=''"


VERIFICATION_PARTS = frozenset({
    "physical_copy", "physical_layout", "recovery_cut", "wal_copy",
    "key_inventory", "payload_snapshot", "payload_mirror", "tenant", "log_key",
})


def bad(part):
    return UpmsError("archive_failed", reason="verification_failed", part=part)


def _decrypt(source, dest, key):
    try:
        with source.open("rb") as encrypted, dest.open("xb") as clear:
            pyrage.decrypt_io(encrypted, clear, [key])
    except (OSError, pyrage.DecryptError, ValueError):
        raise bad("physical_copy") from None


def _extract(source, dest):
    """The supported pg_basebackup layout has no external tablespace links."""
    try:
        with tarfile.open(source) as tar:
            for member in tar:
                if not (member.isfile() or member.isdir()):
                    raise bad("physical_layout")
                path = Path(member.name)
                if path.is_absolute() or ".." in path.parts:
                    raise bad("physical_layout")
                tar.extract(member, dest, filter="data")
    except (OSError, tarfile.TarError):
        raise bad("physical_layout") from None


def _read_cut(path, identity):
    try:
        cut = json.loads(path.read_bytes())
        fields = {"id", "cut", "cut_at", "lsn", "wal", "due"}
        if (not isinstance(cut, dict) or set(cut) not in (fields, fields | {"wal_end"})
                or cut["id"] != identity or type(cut["cut"]) is not int or cut["cut"] < 0
                or re.fullmatch(r"[0-9A-F]{1,8}/[0-9A-F]{1,8}", cut["lsn"]) is None or not isinstance(cut["wal"], list)
                or any(replica_backup.WAL_NAME.fullmatch(n) is None for n in cut["wal"])
                or cut["wal"] != sorted(set(cut["wal"]))):
            raise ValueError
        if "wal_end" in cut and (re.fullmatch(r"[0-9A-F]{1,8}/[0-9A-F]{1,8}", cut["wal_end"]) is None
                                 or replica_backup.lsn_bytes(cut["wal_end"]) <= replica_backup.lsn_bytes(cut["lsn"])):
            raise ValueError
        at, due = (datetime.fromisoformat(cut[k]) for k in ("cut_at", "due"))
        # The writer starts retention with custody, before it takes the matched cut.
        if at.utcoffset() is None or due.utcoffset() is None or not at < due <= at + replica_backup.RETENTION:
            raise ValueError
    except (KeyError, ValueError, TypeError):
        raise bad("recovery_cut") from None
    return cut


def _physical_cut(stage, repository, identity, kms, work):
    if not is_id(identity):
        raise UpmsError("plan_invalid", reason="physical_cut")
    secret = kms.get_secret(replica_backup.SECRET)
    if secret is None:
        raise UpmsError("payload_unavailable", reason="key")
    key = x25519.Identity.from_str(secret.decode("ascii"))
    root = Path(repository)
    source = root / identity
    work = Path(work)
    for filename in (*replica_backup.NAMES, "cut.age"):
        _decrypt(source / filename, work / filename.removesuffix(".age"), key)
    cut = _read_cut(work / "cut", identity)
    base = work / "base-files"
    base.mkdir()
    _extract(work / "base", base)
    required = {"base.tar.gz", "pg_wal.tar.gz", "backup_manifest"}
    if {p.name for p in base.iterdir()} != required:
        raise bad("physical_layout")
    # Bind the encrypted cut to the backup's own timeline and required WAL interval.
    metadata = json.loads((base / "backup_manifest").read_bytes())
    ranges = metadata["WAL-Ranges"]
    if len(ranges) != 1:
        raise bad("recovery_cut")
    wal_range = ranges[0]
    pg_data = Path(stage.pg_data)
    pg_data.mkdir(mode=0o700)
    _extract(base / "base.tar.gz", pg_data)
    wal = pg_data / "pg_wal"
    wal.mkdir(mode=0o700, exist_ok=True)
    _extract(base / "pg_wal.tar.gz", wal)
    shutil.copyfile(base / "backup_manifest", pg_data / "backup_manifest")
    command.pg(stage, "pg_verifybackup", "--no-parse-wal", stage.pg_data)
    embedded = next((p for p in wal.iterdir() if replica_backup.WAL_NAME.fullmatch(p.name)), None)
    if embedded is None:
        raise bad("wal_copy")
    segment_size = embedded.stat().st_size
    wal_end = cut.get("wal_end", cut["lsn"])
    if (segment_size < 1 << 20 or segment_size > 1 << 30 or segment_size & (segment_size - 1)
            or replica_backup.lsn_bytes(cut["lsn"]) < replica_backup.lsn_bytes(wal_range["End-LSN"])
            or replica_backup.wal_names(wal_range["Timeline"], wal_range["End-LSN"], wal_end, segment_size,
                                        end_exclusive="wal_end" in cut) != cut["wal"]):
        raise bad("wal_copy")
    spool = work / "wal"
    spool.mkdir(mode=0o700)
    for name in cut["wal"]:
        _decrypt(root / (name + ".age"), spool / name, key)
        if (spool / name).stat().st_size != segment_size:
            raise bad("wal_copy")
    return cut, work / "payloads", work / "keys", spool, wal_range["Timeline"]


def _physical_options(cfg, cut, spool, timeline):
    data = Path(cfg.pg_data)
    (data / "standby.signal").unlink(missing_ok=True)
    (data / "recovery.signal").touch(mode=0o600)
    # Only the job-owned directory can supply WAL. The archive command from the
    # original primary is never allowed to write during recovery.
    command_line = f"cp -- {shlex.quote(str(spool))}/%f %p"
    # New cuts provide a complete record at or beyond the frontier. Stop
    # before the first such record. Keep the older descriptor's replay mode.
    settings = {"restore_command": command_line, "recovery_target_lsn": cut["lsn"],
                "recovery_target_timeline": str(timeline),
                "recovery_target_inclusive": "off" if "wal_end" in cut else "on",
                "recovery_target_action": "promote", "archive_mode": "off",
                "synchronous_standby_names": "", "primary_conninfo": "", "primary_slot_name": ""}
    (data / "postgresql.auto.conf").write_text("".join(
        f"{k} = '{v.replace(chr(39), chr(39) * 2)}'\n" for k, v in settings.items()))
    return _ISOLATE + " -c hot_standby=off"


def _promote(stage, source):
    if (source / "postmaster.pid").exists() or not (source / "standby.signal").is_file():
        raise UpmsError("restore_incomplete", step="prepare", reason="halted_standby_required")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise bad("physical_layout")
    shutil.copytree(source, stage.pg_data)
    pg_data = Path(stage.pg_data)
    (pg_data / "postgresql.auto.conf").write_text(
        "archive_mode = 'off'\nsynchronous_standby_names = ''\nprimary_conninfo = ''\nprimary_slot_name = ''\n")


def _populate(conn, stage, tenant, source_keys, payload_root, snapshot):
    scope_refs = {ref for ref, in conn.execute(
        "SELECT scope_key_ref FROM canonical.scope WHERE tenant_id = %s UNION"
        " SELECT scope_key_ref FROM canonical.key_inventory WHERE tenant_id = %s AND state <> 'destroyed'",
        (tenant, tenant))}
    if snapshot is not None:
        inventory, = conn.execute(
            "SELECT coalesce(jsonb_agg(to_jsonb(k)), '[]') FROM canonical.key_inventory k"
            " WHERE tenant_id = %s AND state <> 'destroyed'", (tenant,)).fetchone()
        from psycopg.types.json import Jsonb

        expected, = conn.execute(
            "SELECT coalesce(jsonb_agg(to_jsonb(k)), '[]') FROM"
            " jsonb_populate_recordset(NULL::canonical.key_inventory, %s) k",
            (Jsonb(snapshot["inventory"]),)).fetchone()
        if (sorted(inventory, key=_key_id) != sorted(expected, key=_key_id)
                or not scope_refs <= snapshot["scope_keys"].keys()):
            raise bad("key_inventory")
        scope_keys = snapshot["scope_keys"]
    else:
        try:
            scope_keys = source_keys.export_scope_keys(sorted(scope_refs))
        except KeyError:
            raise bad("key_inventory") from None
    os.makedirs(os.path.dirname(stage.key_store), mode=0o700)
    kms = crypto.LocalKeyStore(stage.key_store)
    kms.import_scope_keys(scope_keys)
    for name in (restore.LOG_KEY_SECRET, archive.SIGNING_SECRET, credentials.SERVER_KEY_SECRET, replica_backup.SECRET):
        value = source_keys.get_secret(name)
        if value is not None:
            kms.put_secret(name, value)
    store, cache = ObjectStore(stage.objects), crypto.KeyCache()        # each unit is an attempt of its own (D4 §15)
    try:
        for _, ref in mirror.live_references(conn, tenant):
            unit, digest, run = parse_payload_ref(ref)
            if isinstance(payload_root, ObjectStore):
                mirror.copy(payload_root, store, unit, digest)
            else:
                data = (payload_root / unit).read_bytes()
                store.publish(store.stage(run, unit, data))
            store.make_durable(unit, digest)
            key_row = conn.execute(
                "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
                " WHERE tenant_id = %s AND subject_ref = %s AND key_kind = 'unit_data' AND state <> 'destroyed'"
                " ORDER BY key_version DESC LIMIT 1", (tenant, unit)).fetchone()
            if key_row is None:
                raise bad("key_inventory")
            key_id, version, wrapping, scope = key_row
            sealed = store.get(unit, digest)
            cache.timed(lambda: crypto.open_sealed(
                kms.unwrap(scope, bytes(wrapping), crypto.wrap_context(tenant, key_id, version, unit)),
                tenant, unit, "payload", sealed))
    except (ObjectUnavailable, OSError, ValueError, InvalidTag, crypto.KmsUnavailable, crypto.ScopeKeyAbsent):
        raise bad("payload_snapshot") from None
    finally:
        store.close()
    return kms


def _key_id(key):
    return key["key_id"], key["key_version"]


def _invalidate_serving(conn, tenant):
    # Snapshot restores can use compatible tiers. This implementation always rebuilds them.
    tables = conn.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'serving'").fetchall()
    if tables:
        conn.execute(psycopg.sql.SQL("TRUNCATE {}").format(psycopg.sql.SQL(", ").join(
            psycopg.sql.Identifier("serving", name) for name, in tables)))
    conn.execute("DELETE FROM upms_meta.consumer_watermark WHERE tenant_id = %s AND consumer = 'projection'", (tenant,))
    conn.execute("DELETE FROM upms_meta.outbox_done d USING canonical.outbox o"
                 " WHERE d.outbox_position = o.outbox_position AND o.tenant_id = %s AND d.consumer = 'projection'",
                 (tenant,))
    # A past process cannot complete a send in the recovered cluster. Open rights
    # are kept for the barrier owner to apply their normal process-bound rules.


def _inventory(cfg, cut, repository):
    from .secondary_custody import path_identity

    target = path_identity("repository", repository)
    committer, _, _, _ = restore.instance(cfg.core_conninfo(), cfg.data_dir, cfg.tenant, cfg=cfg, restoring=True)

    def record(txn):
        at = datetime.fromisoformat(cut["cut_at"])
        due = datetime.fromisoformat(cut["due"])
        for kind, name in zip(replica_backup.KINDS, replica_backup.NAMES):
            location = f"{cut['id']}/{name}"
            coverage = Range(0 if kind == "base" else cut["cut"], cut["cut"] + 1)
            found = txn.conn.execute(
                "UPDATE canonical.backup_inventory SET state = 'current', covered_positions = %s,"
                " current_at = coalesce(current_at, %s), state_at = %s, cut_at = %s"
                " WHERE tenant_id = %s AND location = %s AND target = 'secondary' AND state = 'staged'"
                " AND secondary_target = %s",
                (coverage, txn.committed_at, txn.committed_at, at, txn.tenant_id, location, target))
            if not found.rowcount and not txn.conn.execute(
                    "SELECT 1 FROM canonical.backup_inventory WHERE tenant_id = %s AND location = %s"
                    " AND target = 'secondary' AND state = 'current' AND secondary_target = %s",
                    (txn.tenant_id, location, target)).fetchone():
                replica_backup.Repository._inventory(txn, kind, location, coverage, at, due, secondary_target=target)
        for name in cut["wal"]:
            location = name + ".age"
            if txn.conn.execute("SELECT 1 FROM canonical.backup_inventory WHERE tenant_id = %s AND location = %s"
                                " AND target = 'secondary' AND state = 'current' AND exit_basis IS NULL AND secondary_target = %s",
                                (txn.tenant_id, location, target)).fetchone() is None:
                replica_backup.Repository._inventory(txn, "wal_segment", location, Range(0, cut["cut"] + 1), at, due,
                                                     secondary_target=target)

    try:
        committer.internal(record)
    finally:
        committer.close()


def _present_protection(cfg):
    """The protection statement of the stopped instance that a cut replaces. Only its database runs, and only for the
    reading: a start of the instance would settle its log, about which the restore asks the owner. The database sends
    no WAL to the archive meanwhile, and keeps what waits there. Nothing that is damaged here stops the restore."""
    from .daemon import Instance, pg_start, pg_stop

    try:
        with contextlib.ExitStack() as stack:
            os.stat(cfg.local_log)                      # opening a missing log would make an empty one
            stack.callback(pg_stop, cfg)                # also after a start that did not end in time
            pg_start(cfg, extra_options="-c archive_command=''")
            instance = Instance(cfg)
            stack.callback(instance.store.close)
            stack.callback(instance.close)
            instance.hold_serving(instance._own)
            # Without its log no archive counts as proved, and the statement would say that there is none.
            log = recovery_log.RecoveryLog(instance._log_key, recovery_log.FileLogCopy(cfg.local_log), None,
                                           known=recovery_log.floor(instance.committer._connection(), cfg.tenant))
            instance.logged = SimpleNamespace(committer=instance.committer, log=log)
            instance.archives = archive_ops.ArchiveOperations(instance, None, log=None)
            return command._stopped_protection(instance)
    except Exception:
        raise UpmsError("restore_incomplete", step="prepare", reason="live_instance_unreadable") from None


@gateb_entry.guarded(lambda cfg, *args, **kwargs: cfg, gateb_entry.Transaction.LAUNCH,
                    paths=lambda cfg, args, *rest, **kwargs: command.configured_inputs(args) if args is not None else ())
def run(cfg, args, work, hook):
    from .daemon import pg_running

    fault = args.fault_class
    cut_source = args.physical_id is not None
    if not args.source or not args.kms or cut_source != (fault == "corruption"):
        raise UpmsError("plan_invalid", reason="physical_source")
    if not cut_source and not (args.mirror and args.replica_log):
        raise UpmsError("plan_invalid", reason="replica_recovery_inputs")
    identity = new_id()
    staging = command._published_name(cfg, identity)
    with (command.restore_lease(cfg),
          tempfile.TemporaryDirectory(prefix="ur-", dir=gateb_entry.temporary_parent()) as socket):
        if command._retired(Path(cfg.data_dir)) is not None:
            raise UpmsError("restore_incomplete", reason="retained_replacement")
        replacing = Path(cfg.data_dir).exists()
        if replacing and (fault != "corruption" or pg_running(cfg)):
            raise UpmsError("restore_incomplete", step="prepare", reason="physical_destination")
        if replacing:
            command._show_protection(lambda: _present_protection(cfg))
            if pg_running(cfg):                         # it did not stop: its files cannot be replaced
                raise UpmsError("restore_incomplete", step="prepare", reason="physical_destination")
        source_keys = crypto.LocalKeyStore(args.kms, create=False)
        stage = command._scratch(str(staging), socket, cfg)
        try:
            cut = snapshot = None
            if cut_source:
                with command.checked("prepare", "physical_bundle"):
                    cut, payload_tar, key_file, spool, timeline = _physical_cut(
                        stage, args.source, args.physical_id, source_keys, work)
                with command.checked("load", "payloads_and_keys"):
                    payload_root = Path(work) / "objects"
                    payload_root.mkdir(mode=0o700)
                    _extract(payload_tar, payload_root)
                    snapshot = json.loads(key_file.read_bytes())
                with command.checked("load", "postgresql_recovery_settings"):
                    options = _physical_options(stage, cut, spool, timeline)
            else:
                with command.checked("prepare", "standby_copy"):
                    _promote(stage, Path(args.source))
                if not all(Path(args.mirror, part).is_dir() for part in ("staging", "objects")):
                    raise bad("payload_mirror")
                payload_root = ObjectStore(args.mirror)
                options = _ISOLATE
            try:
                result = _finish(stage, cfg, args, source_keys, payload_root, snapshot, cut, work, options, hook)
            finally:
                if isinstance(payload_root, ObjectStore):
                    payload_root.close()
            hook("restore.before_exchange")
            with command.checked("cutover", "new_credentials"):
                if result["credentials_replaced"]:
                    command._provision_pending(stage, cfg, result["restore_id"])
                else:
                    command._preserve_service_files(stage, cfg, args.credentials_from)
            with command.checked("cutover", "replacement_exchange"):
                command._publish(stage, cfg, replacing, identity)
            return result
        finally:
            command._discard_stage(cfg, staging)


def _connect_recovered(stage, admin):
    with command.checked("load", "connection_refused", recovering=stage):
        return psycopg.connect(admin, autocommit=True)


def _migrate_recovered(stage, conn):
    with command.checked("load", "database_connection", recovering=stage):
        recovering, read_only = conn.execute(
            "SELECT pg_is_in_recovery(), current_setting('transaction_read_only') = 'on'"
        ).fetchone()
        if recovering or read_only:
            raise UpmsError("restore_incomplete", step="load", reason="read_only_after_recovery")
    with command.checked("load", "migration_error", recovering=stage):
        migrate.migrate_connection(conn)


def _finish(stage, cfg, args, source_keys, payload_root, snapshot, cut, work, options, hook):
    rid = new_id()
    with command.cluster(stage, fresh=False, extra_options=options) as admin:
        if cut is None:
            command.pg(stage, "pg_ctl", "-D", stage.pg_data, "-w", "promote")
        else:
            command.wait_for_recovery(stage, admin)
        with _connect_recovered(stage, admin) as conn:
            _migrate_recovered(stage, conn)
            with command.checked("load", "canonical_cut"):
                if conn.execute("SELECT count(*) FROM upms_meta.tenant").fetchone() != (1,):
                    raise bad("tenant")
                state = conn.execute("SELECT pg_is_in_recovery(), last_position, last_committed_at"
                                     " FROM upms_meta.tenant WHERE tenant_id = %s", (cfg.tenant,)).fetchone()
                if state is None or state[0] or cut is not None and state[1] != cut["cut"]:
                    raise bad("recovery_cut")
                position, at = state[1:]
                if cut is not None:
                    at = datetime.fromisoformat(cut["cut_at"])
            with command.checked("load", "invalidate_serving"):
                _invalidate_serving(conn, cfg.tenant)
            with command.checked("load", "record_loading"):
                conn.execute(
                    "INSERT INTO upms_meta.restore_state (restore_id, tenant_id, cut, cut_at, state, fault_class,"
                    " replica_log_socket) VALUES (%s, %s, %s, %s, 'loading', %s, %s)",
                    (rid, cfg.tenant, position, at, args.fault_class, args.replica_log))
            with command.checked("load", "payloads_and_keys"):
                kms = _populate(conn, stage, cfg.tenant, source_keys, payload_root, snapshot)
            corrupted = args.fault_class == "corruption"
            with command.checked("replay", "source_discovery"):
                key = kms.get_secret(restore.LOG_KEY_SECRET)
                if key is None:
                    raise bad("log_key")
                local = restore.surviving_log(cfg.local_log) if corrupted else None
                replica = command._replica_log(args.replica_log)
                if local is None and replica is None:
                    if not corrupted:
                        copy, reason = "offsite", "unreachable"
                    elif args.replica_log is None:
                        copy, reason = "local", "source_missing"
                    else:
                        copy, reason = "local_and_offsite", "source_missing"
                    raise UpmsError("recovery_log_unavailable", copy=copy, reason=reason)
                revisions = [{"targets": value} for value, in conn.execute(
                    "SELECT targets FROM canonical.backup_config WHERE tenant_id = %s ORDER BY revision_no",
                    (cfg.tenant,))]
                settings = command._settings(key, revisions, local and local[0], replica)
                sign = kms.get_secret(archive.SIGNING_SECRET)
                public = archive.signing_public_hex(sign) if sign is not None else None
                # Before the kit's new credentials replace the ones that the cut holds.
                owner = _live_owner(conn, cfg, kms) if local is not None else None
                with command._transfer(cfg, work, any(t["class"] == "remote" for t in settings)
                                       and replica is not None) as transfer:
                    decision = restore._decide(
                        rid, key, tenant=cfg.tenant, surviving=cfg.local_log if local is not None else None, owner=owner,
                        replica_log=replica, instance=cfg.tenant, signing_public=public,
                        targets=[command._MarkerTarget(target, transfer) for target in settings])
            with command.checked("load", "credentials"):
                replaced = _recovery_credentials(conn, stage, cfg, args, kms, rid)
        with command.checked("load", "load_interrupted"):
            hook("restore.mid_load")
        gap = Range(at, None, "[)") if args.fault_class != "node_loss" else None
        with command.checked("replay", "stage_log"):
            result = restore._stage_loaded(stage.core_conninfo(), restore.Places(stage.data_dir, stage.key_store),
                                          rid, restore.utc(at), decision, fault_class=args.fault_class,
                                          gap=gap, hook=hook, stage_only=True)
        if cut is not None:
            with command.checked("replay", "backup_inventory"):
                _inventory(stage, cut, args.source)
        result["credentials_replaced"] = replaced
        if cut is not None:
            result["physical_cut"] = cut["id"]
    pg_data = Path(stage.pg_data)
    # No path into the job's temporary WAL directory survives the completed cut.
    with command.checked("load", "postgresql_recovery_settings"):
        (pg_data / "postgresql.auto.conf").write_text("archive_mode = 'off'\nsynchronous_standby_names = ''\n")
        (pg_data / "recovery.signal").unlink(missing_ok=True)
    return result


def _live_owner(conn, cfg, kms):
    """The owner of the replaced instance, for the restore to verify against the credentials that the cut
    holds and the server key of the restored or the replaced key store. Without that key or a credential it
    is nobody: no question is asked, and the surviving log is no witness."""
    server = kms.get_secret(credentials.SERVER_KEY_SECRET)
    if server is None:
        try:
            server = crypto.LocalKeyStore(cfg.key_store, create=False).get_secret(credentials.SERVER_KEY_SECRET)
        except UpmsError as error:
            print(f"upms: live_owner_not_asked{''.join(f' {k}={v}' for k, v in crypto.outage(error).items())}",
                  file=sys.stderr, flush=True)
            return None
    if server is None:
        print("upms: live_owner_not_asked cause=key", file=sys.stderr, flush=True)
        return None
    try:
        proof = getpass.getpass("Live owner credential: ").strip()
    except EOFError:
        return None
    if not proof:
        return None
    try:
        credential = bytes.fromhex(proof)
    except ValueError:
        raise UpmsError("forbidden", reason="reauthentication_required") from None
    return restore.LiveOwner(credential, cfg.tenant, lambda: contextlib.nullcontext((conn, server)))


def _recovery_credentials(conn, stage, cfg, args, kms, rid):
    if kms.get_secret(credentials.SERVER_KEY_SECRET) is not None:
        return False
    if not args.kit:
        raise UpmsError("recovery_key_mismatch")
    kit = command._read_kit(cfg, args)
    signing = kms.get_secret(archive.SIGNING_SECRET)
    public = kit.recovery_recipient
    from . import backup

    config = backup.current_config(conn, cfg.tenant)
    if (signing is None or archive.signing_public_hex(signing) != kit.signing_public_key
            or config is None or config["recovery_public_key"] != public):
        raise UpmsError("recovery_key_mismatch")
    replaced = credentials.replace_on_load(conn, kms, credentials.CredentialPlaces(stage.owner_dir, stage.service_dir),
                                          cfg.tenant, rid)
    from psycopg.types.json import Jsonb

    conn.execute("UPDATE upms_meta.restore_state SET credentials_replaced = %s WHERE restore_id = %s",
                 (Jsonb(replaced), rid))
    return True
