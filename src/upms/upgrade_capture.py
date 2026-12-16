"""Private capture of an encrypted logical image from a prepared attempt."""

from contextlib import ExitStack, closing
from dataclasses import asdict, dataclass
from hashlib import sha256
from io import BytesIO
import json
import os
import re
import select
import stat
import subprocess
import time

from psycopg import sql

from . import archive, backup, canonical, crypto, restore, upgrade, upgrade_custody, upgrade_image, upgrade_log
from .committer import Committer, derive_request_key
from .db import migrate
from .errors import UpmsError
from .ids import is_id, new_id
from .objectstore import ObjectStore, ObjectUnavailable
from .upgrade_source import verify_starting_cut


@dataclass(frozen=True)
class Captured:
    binding: dict
    names: frozenset[str]
    seal: upgrade_image.Seal


def _refuse(check: str) -> UpmsError:
    return UpmsError("schema_unsupported", reason="recovery_profile_unavailable", check=check)


def _cut_binding(cut) -> dict:
    return {**asdict(cut), "committed_at": cut.committed_at.isoformat(),
            "payloads": [asdict(item) for item in cut.payloads]}


def logical_digest(conn) -> str:
    """Digest the schema-44 logical rows and sequence state under one snapshot.

    Role rebinding and full catalog/protection qualification remain independent.
    """
    inventory = conn.execute(
        "SELECT nspname, relname, relkind FROM pg_catalog.pg_class"
        " JOIN pg_catalog.pg_namespace ON pg_namespace.oid = relnamespace"
        " WHERE nspname NOT IN ('pg_catalog','information_schema') AND left(nspname,3)<>'pg_'"
        " AND relkind IN ('r','p','m','f','S') ORDER BY nspname,relname"
    ).fetchall()
    if conn.execute("SELECT EXISTS (SELECT FROM pg_catalog.pg_largeobject_metadata)").fetchone()[0]:
        raise _refuse("image_catalog")
    digest = sha256()
    for schema, name, kind in inventory:
        if schema not in {"canonical", "serving", "upms_meta", "upms_migration"} or kind not in {"r", "S"}:
            raise _refuse("image_catalog")
        digest.update(canonical.dumps([schema, name, kind]) + b"\n")
        fields = sql.SQL("last_value, is_called") if kind == "S" else sql.SQL('to_jsonb(t)::text COLLATE "C"')
        query = sql.SQL("SELECT {} FROM {} t ORDER BY 1").format(fields, sql.Identifier(schema, name))
        with conn.cursor(name="image_oracle_rows") as rows:
            rows.execute(query)
            for row in rows:
                digest.update(canonical.dumps(row) + b"\n")
    return digest.hexdigest()


def _log(path: str, maximum: int) -> tuple[bytes, list[int]]:
    directory, name = os.path.split(path)
    parent = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(fd, "rb") as handle:
            info = os.fstat(handle.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                    or not 0 < info.st_size <= maximum):
                raise _refuse("original_log")
            data = handle.read(info.st_size + 1)
            if len(data) != info.st_size or not os.path.samestat(
                    info, os.stat(name, follow_symlinks=False, dir_fd=parent)):
                raise _refuse("original_log")
            parent_info = os.fstat(parent)
            return data, [parent_info.st_dev, parent_info.st_ino, info.st_dev, info.st_ino]
    finally:
        os.close(parent)


def _keys(kms: crypto.LocalKeyStore, refs: list[str], log_key: bytes) -> bytes:
    if not all(is_id(ref) for ref in refs):
        raise _refuse("image_key_scope")
    keys = kms.export_scope_keys(refs)
    if (set(keys) != set(refs) or any(re.fullmatch(r"[a-f0-9]{64}", key) is None for key in keys.values())
            or len(log_key) != crypto.KEY_BYTES):
        raise _refuse("image_key_scope")
    return canonical.dumps({"scope_keys": keys, "log_key": log_key.hex()})


class _Dump:
    def __init__(self, stream, timeout: float):
        self.stream = stream
        self.deadline = time.monotonic() + timeout

    def read(self, limit: int) -> bytes:
        remaining = self.deadline - time.monotonic()
        if remaining <= 0 or not select.select([self.stream], [], [], remaining)[0]:
            raise _refuse("image_dump_timeout")
        # select reports kernel bytes, so read the unbuffered pipe directly.
        return os.read(self.stream.fileno(), limit)


def capture_prepared(server: upgrade.Server, record: dict, *, anchor, selected: archive.Validated,
                     archive_name: str, archive_digest: str, store: ObjectStore, reader: Committer,
                     kit: archive.Kit, source_build: str, maximum_bytes: int, hit) -> Captured:
    """Capture from the owned PostgreSQL child and stop it before sealing.

    The supervisor holds both leases, excludes external writers, and supplies
    the exact verified ordinary archive before replay. The caller qualifies
    persistent allocation and reserves the byte budget. The LocalKeyStore
    exporter is for this staged implementation, outside production qualification.
    The prepared pair remains installed on success or failure.
    """
    cfg = server.cfg
    attempt = record["attempt"]
    if (not is_id(attempt) or record["image"] != f"upgrade-{attempt}.upmsimg"
            or record["phase"] != "prepared" or record["cluster"] != server.cluster_identity()
            or record["tenant"] != cfg.tenant or reader.tenant_id != cfg.tenant
            or not all(re.fullmatch(r"[0-9a-f]{64}", value) for value in (source_build, archive_digest))
            or not os.path.samefile(store.root, cfg.objects)):
        raise _refuse("image_binding")
    upgrade._require_image_prepared(cfg, record)
    server.require_target(cfg.pg_data)
    if server._cluster_status() != "stopped":
        raise _refuse("image_source_running")
    kms = reader.kms
    try:
        original_log, log_identity = _log(cfg.local_log, maximum_bytes)
        log_key = kms.get_secret(restore.LOG_KEY_SECRET)
        signing_key = kms.get_secret(archive.SIGNING_SECRET)
        if log_key is None or signing_key is None:
            raise _refuse("image_keys")
        server.launch()
        server.await_ready()
        with ExitStack() as snapshot:
            source = snapshot.enter_context(server.connect(read_only=True))
            source.autocommit = False
            snapshot.enter_context(source.transaction())
            source.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            source.execute("SET LOCAL TIME ZONE 'UTC'")
            origin = backup.current_config(source, cfg.tenant)
            if (origin is None or origin["recovery_public_key"] != kit.recovery_recipient
                    or origin["signing_public_key"] != kit.signing_public_key
                    or selected.kit_signing_public_key != kit.signing_public_key):
                raise _refuse("image_recipient")
            cut = verify_starting_cut(source, anchor, selected=selected, archive_name=archive_name,
                                      original_log=original_log, log_key=log_key, instance=kit.instance,
                                      result_reader=reader, store=store)
            upgrade_log.verify_contents(source, cfg.tenant, log_key, original_log)
            if source.execute(
                "SELECT EXISTS (SELECT FROM canonical.scope_key_version WHERE tenant_id = %s AND state = 'pending')"
                " OR EXISTS (SELECT FROM canonical.key_inventory WHERE tenant_id = %s AND state = 'destroy_pending')",
                (cfg.tenant, cfg.tenant),
            ).fetchone()[0]:
                raise _refuse("image_key_transition")
            refs = [ref for ref, in source.execute(
                "SELECT scope_key_ref FROM canonical.scope WHERE tenant_id = %s UNION"
                " SELECT scope_key_ref FROM canonical.key_inventory WHERE tenant_id = %s AND state <> 'destroyed'"
                " UNION SELECT scope_key_ref FROM canonical.scope_key_version WHERE tenant_id = %s"
                " AND state IN ('live','retired') ORDER BY 1", (cfg.tenant,) * 3)]
            keys = _keys(kms, refs, log_key)
            snapshot_id, = source.execute("SELECT pg_export_snapshot()").fetchone()
            source_registry = restore._source_stage_registry()
            binding = {"instance": kit.instance, "tenant": cfg.tenant, "attempt": attempt,
                       "enrollment": record["enrollment"], "profile": record["profile"],
                       "source_cluster": record["cluster"], "source_build": source_build,
                       "source_registry": [[m.version, m.digest()] for m in source_registry],
                       "plan": [[m.version, m.digest()] for m in migrate.MIGRATIONS[len(source_registry):]],
                       "ordinary_archive_digest": archive_digest,
                       "original_log_identity": log_identity,
                       "cut": _cut_binding(cut),
                       "logical_digest": logical_digest(source)}
            cmd = [os.path.join(cfg.pg_bin, "pg_dump"), "--no-password", "-Fc", "--no-tablespaces",
                   "--snapshot", snapshot_id, "--dbname", source.info.dsn]
            with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  env={k: v for k, v in os.environ.items() if not k.startswith("PG")}) as pg:
                names = {"keys", "log", "database"} | {f"payload/{part.unit}" for part in cut.payloads}

                def components():
                    yield "keys", BytesIO(keys)
                    yield "log", BytesIO(original_log)
                    for part in cut.payloads:
                        yield f"payload/{part.unit}", BytesIO(store.get(part.unit, part.digest))
                    yield "database", _Dump(pg.stdout, timeout=120)

                def stopped():
                    if pg.wait(timeout=10):
                        raise _refuse("image_dump")
                    snapshot.close()
                    if not server.stop():
                        raise _refuse("image_stop")
                    server.require_target(cfg.pg_data)
                    upgrade._require_image_prepared(cfg, record)
                    if (_log(cfg.local_log, maximum_bytes) != (original_log, log_identity)
                            or kms.get_secret(restore.LOG_KEY_SECRET) != log_key
                            or kms.get_secret(archive.SIGNING_SECRET) != signing_key
                            or _keys(kms, refs, log_key) != keys
                            or store.recovery_inventory() != {part.unit for part in cut.payloads}):
                        raise _refuse("image_external_state")
                    for part in cut.payloads:
                        store.get(part.unit, part.digest)

                try:
                    with upgrade_custody._parent(cfg) as (directory, identity):
                        if identity != record["custody_parent"]:
                            raise _refuse("image_custody")
                        output = upgrade_image.seal(directory, record["image"], components(), binding=binding,
                                                    kit=kit, signing_private=signing_key, maximum_bytes=maximum_bytes,
                                                    before_publish=stopped, hit=hit)
                finally:
                    if pg.poll() is None:
                        pg.kill()
            return Captured(binding, frozenset(names), output)
    except (OSError, ObjectUnavailable, KeyError, TypeError, ValueError, crypto.KmsUnavailable,
            subprocess.SubprocessError):
        raise _refuse("image_capture") from None
    finally:
        server.stop()


def _restore_database(stage, pg_bin: str, image: archive._Range) -> None:
    cmd = [os.path.join(pg_bin, "pg_restore"), "--no-password", "--exit-on-error",
           "--single-transaction", "--dbname", stage.info.dsn]
    deadline = time.monotonic() + 120
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          env={k: v for k, v in os.environ.items() if not k.startswith("PG")}) as pg:
        try:
            fd = pg.stdin.fileno()
            os.set_blocking(fd, False)
            for chunk in iter(lambda: image.read(1 << 16), b""):
                pending = memoryview(chunk)
                while pending:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0 or not select.select([], [fd], [], remaining)[1]:
                        raise _refuse("image_load_timeout")
                    try:
                        written = os.write(fd, pending)
                    except BlockingIOError:
                        continue
                    pending = pending[written:]
            pg.stdin.close()
            if image.left or pg.wait(timeout=max(0, deadline - time.monotonic())) != 0:
                raise _refuse("image_load")
        finally:
            if pg.poll() is None:
                pg.kill()


def verify_prepared(cfg, record: dict, captured: Captured, *, kit: archive.Kit, scratch,
                    stage, anchor, selected: archive.Validated, archive_name: str,
                    stage_keys: str, stage_store: ObjectStore, maximum_bytes: int) -> None:
    """Reload the authenticated image into a fresh, protected verification allocation.

    The caller pins and owns the isolated destination, its encryption, and
    each registered scratch allocation. The prepared fence stays installed.
    """
    upgrade._require_image_prepared(cfg, record)
    binding = captured.binding
    if (binding["attempt"] != record["attempt"] or binding["enrollment"] != record["enrollment"]
            or binding["profile"] != record["profile"] or binding["source_cluster"] != record["cluster"]
            or binding["tenant"] != cfg.tenant or binding["instance"] != kit.instance
            or binding["cut"]["archive_id"] != selected.archive_id
            or not stage.autocommit or stage_store.recovery_inventory()):
        raise _refuse("image_verification_binding")
    system_id, populated = stage.execute(
        "SELECT system_identifier, EXISTS (SELECT FROM pg_namespace WHERE nspname IN"
        " ('canonical','upms_meta','upms_migration','serving')) FROM pg_control_system()").fetchone()
    if populated or str(system_id % (1 << 64)) == record["cluster"]["system_identifier"]:
        raise _refuse("image_verification_target")
    try:
        with upgrade_custody._parent(cfg) as (directory, identity):
            if identity != record["custody_parent"]:
                raise _refuse("image_custody")
            parts = upgrade_image.open_verified(directory, record["image"], scratch, binding=binding, kit=kit,
                                                seal=captured.seal, maximum_bytes=maximum_bytes,
                                                expected_names=captured.names)

        def part(name):
            return archive._Range(scratch, *parts[name])

        keys = json.loads(part("keys").read())
        if (set(keys) != {"scope_keys", "log_key"} or not isinstance(keys["scope_keys"], dict)
                or not all(is_id(ref) and re.fullmatch(r"[a-f0-9]{64}", key)
                           for ref, key in keys["scope_keys"].items())
                or re.fullmatch(r"[a-f0-9]{64}", keys["log_key"]) is None):
            raise _refuse("image_key_scope")
        log_key = bytes.fromhex(keys["log_key"])
        original_log = part("log").read()
        if sha256(original_log).hexdigest() != binding["cut"]["log_digest"]:
            raise _refuse("image_log")
        kms = crypto.LocalKeyStore.create_new(stage_keys)
        kms.import_scope_keys(keys["scope_keys"])
        for item in binding["cut"]["payloads"]:
            unit = item["unit"]
            payload = part(f"payload/{unit}").read()
            if sha256(payload).hexdigest() != item["digest"]:
                raise _refuse("image_payload")
            stage_store.publish(stage_store.stage(new_id(), unit, payload))
        _restore_database(stage, cfg.pg_bin, part("database"))
        with stage.transaction():
            stage.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            stage.execute("SET LOCAL TIME ZONE 'UTC'")
            with closing(Committer(stage.info.dsn, cfg.tenant, kms, derive_request_key(log_key))) as reader:
                observed = verify_starting_cut(stage, anchor, selected=selected, archive_name=archive_name,
                                               original_log=original_log, log_key=log_key, instance=kit.instance,
                                               result_reader=reader, store=stage_store)
            upgrade_log.verify_contents(stage, cfg.tenant, log_key, original_log)
            if (_cut_binding(observed) != binding["cut"] or logical_digest(stage) != binding["logical_digest"]):
                raise _refuse("image_oracle")
        upgrade._require_image_prepared(cfg, record)
    except (OSError, ObjectUnavailable, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        raise _refuse("image_verify_load") from None
