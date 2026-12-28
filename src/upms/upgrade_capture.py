"""Private capture of an encrypted logical image from a prepared attempt."""

from contextlib import ExitStack, closing, nullcontext
from dataclasses import asdict, dataclass
from hashlib import sha256
from io import BytesIO
import json
import os
import re
import stat
import subprocess
import time

import psycopg
from psycopg import sql

from . import archive, backup, canonical, crypto, gateb_entry, restore, upgrade, upgrade_custody, upgrade_image, upgrade_log
from .committer import Committer, derive_request_key
from .db import migrate
from .errors import UpmsError
from .gateb_b0d_lock import Held
from .gateb_b3_helper import VERIFIER_RESTORE_HELD, child_output, stream_timeout
from .gateb_b3_workload import admit_source_catalog, check_source_settings, dump_options, verifier_inventory_empty
from .ids import is_id, new_id
from .objectstore import ObjectStore, ObjectUnavailable
from .upgrade_roles import role_database_digest
from .upgrade_source import ordered_rows, require_c_collation, require_streaming, verify_starting_cut


ORACLE = "schema-44-logical-cut/v5"


@dataclass(frozen=True)
class Captured:
    binding: dict
    names: frozenset[str]
    seal: upgrade_image.Seal


def _refuse(check: str, **cause: str) -> UpmsError:
    return UpmsError("schema_unsupported", reason="recovery_profile_unavailable", check=check, **cause)


def installed_reader(entry, state):
    """Apply the installed E24 prelaunch boundary before accepting private inputs."""
    entry.reader_handoff(state)
    # A future successful handoff needs a producer-owned READER scope.
    # It cannot continue into the legacy prepared-image implementation.
    raise gateb_entry.refusal("protected_transaction_held_by_b0d")


def _cut_binding(cut) -> dict:
    return {**asdict(cut), "committed_at": cut.committed_at.isoformat(),
            "payloads": [asdict(item) for item in cut.payloads]}


def _selected_archive_target(anchor, tenant: str, selected: archive.FileBinding, name: str) -> str:
    # The ordinary writer uses the locator in canonical backup configuration.
    # The caller supplies the pre-launch locator. The source-cut proof matches
    # the target to the inventory and compares the source and anchor config rows.
    config = backup.current_config(anchor, tenant)
    configured = config["targets"] if config is not None and archive.NAME.fullmatch(name) else ()
    targets = [
        target["target_id"] for target in configured
        if target["class"] == "local" and selected.path == os.path.join(target["locator"]["path"], name)
    ]
    if len(targets) != 1:
        raise UpmsError("archive_failed", reason="verification_failed", part="selection")
    return targets[0]


def logical_digest(conn) -> str:
    """Digest the schema-44 logical rows and sequence state under one snapshot.

    Role rebinding and full catalog/protection qualification remain independent.
    """
    require_c_collation(conn)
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
        if kind == "S":
            query = sql.SQL("SELECT last_value, is_called FROM {}").format(sql.Identifier(schema, name))
            digest.update(canonical.dumps(conn.execute(query).fetchone()) + b"\n")
        else:
            rows, _ = ordered_rows(conn, schema, name)
            with rows:
                for row in rows:
                    digest.update(canonical.dumps(row) + b"\n")
    return digest.hexdigest()


def _snapshot_format(conn) -> None:
    conn.execute("SET LOCAL TIME ZONE 'UTC'")
    conn.execute("SET LOCAL extra_float_digits = 3")
    conn.execute("SET LOCAL IntervalStyle = 'postgres'")
    conn.execute("SET LOCAL DateStyle = 'ISO, MDY'")
    conn.execute("SET LOCAL bytea_output = 'hex'")


def _pg_environment() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not k.startswith("PG")}


def _catalog_digest(conn, pg_bin: str, snapshot: str, *, source_dsn=None,
                    launcher=None, endpoint=None) -> str:
    # Compare the schema produced by the pinned pg_dump directly against
    # the independent archive anchor. The output is only read, never run.
    digest = sha256()
    with ExitStack() as opened:
        if launcher is None:
            upgrade.require_legacy_programs()
            cmd = [os.path.join(pg_bin, "pg_dump"), "--no-password", "--dbname",
                   conn.info.dsn if source_dsn is None else source_dsn,
                   *dump_options(snapshot, schema_only=True)]
            process = opened.enter_context(subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=_pg_environment()))
        else:
            process = opened.enter_context(launcher.start_dump(endpoint, snapshot, schema_only=True))
            process.stdin.close()
        timeout = stream_timeout(process.slot) if launcher is not None else None
        deadline = time.monotonic() + timeout if timeout is not None else None
        try:
            for chunk in child_output(process, timeout=timeout):
                digest.update(chunk)
            if deadline is not None and time.monotonic() >= deadline:
                raise _refuse("image_catalog")
            if process.wait(timeout=10 if deadline is None else deadline - time.monotonic()):
                raise _refuse("image_catalog")
        finally:
            if process.poll() is None:
                process.kill()
    extensions = conn.execute(
        "SELECT extname, extversion FROM pg_catalog.pg_extension ORDER BY extname COLLATE \"C\"").fetchall()
    digest.update(canonical.dumps(extensions))
    return digest.hexdigest()


def _data_dump(pg_bin, snapshot, *, source_dsn=None, launcher=None):
    if launcher is not None:
        return launcher.start_dump(launcher.source, snapshot)
    upgrade.require_legacy_programs()
    cmd = [os.path.join(pg_bin, "pg_dump"), "--no-password", "--no-tablespaces",
           "--dbname", source_dsn, *dump_options(snapshot, schema_only=False)]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=_pg_environment())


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


def _key_refs(conn, tenant: str) -> tuple[list[str], list[str]]:
    if conn.execute(
        "SELECT EXISTS (SELECT FROM canonical.scope_key_version WHERE tenant_id = %s AND state = 'pending')"
        " OR EXISTS (SELECT FROM canonical.key_inventory WHERE tenant_id = %s AND state = 'destroy_pending')"
        " OR EXISTS (SELECT FROM upms_meta.lifecycle_stage)",
        (tenant, tenant),
    ).fetchone()[0]:
        raise _refuse("image_key_transition")
    if conn.execute(
        "SELECT 1 FROM canonical.key_inventory WHERE tenant_id = %s AND state = 'destroyed'"
        " AND octet_length(wrapped_key) <> 0 LIMIT 1", (tenant,),
    ).fetchone():
        raise _refuse("image_destroyed_key")
    query = sql.SQL(
        "SELECT p.scope_key_ref, v.state, NOT p.is_current OR p.scope_id = v.scope_id, p.is_current"
        " FROM (SELECT scope_key_ref, scope_id, true AS is_current FROM canonical.scope WHERE tenant_id = %s"
        " UNION ALL SELECT scope_key_ref, NULL, false FROM canonical.key_inventory"
        " WHERE tenant_id = %s AND state <> 'destroyed') p LEFT JOIN LATERAL ("
        " SELECT state, scope_id FROM canonical.scope_key_version"
        " WHERE scope_key_ref = p.scope_key_ref AND tenant_id = %s OFFSET 0) v ON true"
    )
    require_streaming(conn, query, (tenant,) * 3)
    required = set()
    with conn.cursor(name="upms_cut_keys") as rows:
        rows.execute(query, (tenant,) * 3)
        for ref, state, same_scope, current in rows:
            if same_scope is not True or state not in {"live", "retired"} or (current and state != "live"):
                raise _refuse("image_key_scope")
            required.add(ref)
    query = sql.SQL("SELECT scope_key_ref FROM canonical.scope_key_version"
                    " WHERE tenant_id = %s AND state IN ('destroyed','abandoned')")
    require_streaming(conn, query, (tenant,))
    with conn.cursor(name="upms_cut_retired_keys") as rows:
        rows.execute(query, (tenant,))
        retired = sorted(ref for ref, in rows)
    return sorted(required), retired


class _HelperSource:
    """Capture's source interface when a fixture owns the helper and pins."""

    def __init__(self, cfg, launcher, system_identifier):
        self.cfg, self.launcher = cfg, launcher
        self.pin = launcher.source.data
        self.system_identifier = system_identifier
        self.child = None
        self.stop_confirmed = None

    def capture_cluster_identity(self):
        self.pin.check()
        return upgrade.capture_role_identity(self.pin.live.fd, self.pin.fd, self.system_identifier)

    def require_target(self, path):
        self.pin.check()
        if not os.path.samestat(os.fstat(self.pin.fd), os.stat(path)):
            raise _refuse("cluster_target_unverified")

    def require_clean_image_source(self, *, after=False):
        self.require_target(self.cfg.pg_data)
        try:
            identifier = self.launcher.read_stopped(self.launcher.source, after=after)
        except Held as error:
            raise _refuse(str(error)) from None
        if identifier != self.system_identifier:
            raise _refuse("maintenance_profile")

    def launch(self, *, source_capture):
        self.child = self.launcher.start_postmaster(self.launcher.source)

    def await_ready(self):
        deadline = time.monotonic() + upgrade.START_SECONDS
        name = self.pin.path / "postmaster.pid"
        while self.child.poll() is None and time.monotonic() < deadline:
            try:
                fd = os.open(name.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.pin.fd)
                with os.fdopen(fd, "rb") as file:
                    lines = file.read(4096).splitlines()
                if len(lines) > 7 and lines[0] == str(self.child.pid).encode() and lines[7].strip() == b"ready":
                    return
            except FileNotFoundError:
                pass
            time.sleep(0.025)
        raise _refuse("image_source_readiness")

    def connect(self, *, read_only, source_capture):
        return self.launcher.connect(self.launcher.source)

    def stop(self):
        if self.child is None:
            return self.stop_confirmed is not False
        self.stop_confirmed = False
        with self.child as child:
            self.child = None
            if child.poll() is None:
                child.stop()
            self.stop_confirmed = child.wait(upgrade.STOP_SECONDS) == 0
            return self.stop_confirmed


def _probe_output(child):
    data = bytearray()
    try:
        for chunk in child_output(child, timeout=20):
            data.extend(chunk)
            if len(data) > 65536:
                raise _refuse("image_probe_output")
        if child.wait(timeout=10):
            raise _refuse("image_probe_output")
        return bytes(data)
    finally:
        if child.poll() is None:
            child.kill()


def _role_database(conn, cfg, *, launcher=None, endpoint=None, data_fd=None, after=False):
    if launcher is None:
        return role_database_digest(conn, cfg, data_fd=data_fd)

    def parse():
        with launcher.start_parser(endpoint, after=after) as child:
            _probe_output(child)

    return role_database_digest(conn, cfg, parse=parse)


@gateb_entry.guarded(lambda server, *args, **kwargs: server.cfg, gateb_entry.Transaction.LAUNCH)
def capture_prepared(server: upgrade.Server, record: dict, *, anchor, selected: archive.Validated,
                     archive_name: str, store: ObjectStore, reader: Committer, kit: archive.Kit,
                     attested_source_build: str, maximum_bytes: int, hit, launcher=None) -> Captured:
    """Capture from the owned PostgreSQL child and stop it before sealing.

    The supervisor holds both leases, excludes external writers, and supplies
    the exact verified ordinary archive before replay. The anchor is an
    empty isolated database built by the known migrations in an independent
    cluster, then loaded through archive.test_restore's data-only path. The
    caller supplies its DDL, global roles, server configuration files and
    pre-launch archive locator, and qualifies the source build, persistent
    allocation and byte budget. The anchor uses its own command-line network,
    authentication and path settings. With a restart-pending assignment its
    data directory and configuration files must be local and readable by the
    supervisor. The LocalKeyStore exporter is for staged implementation.
    The prepared pair remains installed on success or failure.
    """
    cfg = server.cfg
    if launcher is not None:
        launcher.require_session(launcher.anchor, anchor)
        if getattr(selected, "_selection_launcher", None) is not launcher:
            raise _refuse("image_selection")
        server = _HelperSource(cfg, launcher, record["cluster"]["system_identifier"])
    attempt = record["attempt"]
    selected_file = selected.file_binding
    if (not is_id(attempt) or record["image"] != f"upgrade-{attempt}.upmsimg"
            or record["phase"] != "prepared" or record["cluster"] != server.capture_cluster_identity()
            or record["tenant"] != cfg.tenant or reader.tenant_id != cfg.tenant
            or selected_file is None
            or re.fullmatch(r"[0-9a-f]{64}", attested_source_build) is None
            or not os.path.samefile(store.root, cfg.objects)):
        raise _refuse("image_binding")
    upgrade._require_image_prepared(cfg, record)
    server.require_clean_image_source()
    kms = reader.kms
    try:
        anchor_system_id, = anchor.execute(
            "SELECT system_identifier FROM pg_catalog.pg_control_system()").fetchone()
        if str(anchor_system_id % (1 << 64)) == record["cluster"]["system_identifier"]:
            raise _refuse("image_anchor_cluster")
        archive_target = _selected_archive_target(anchor, cfg.tenant, selected_file, archive_name)
        selected_file.require_current(archive_name)
        original_log, log_identity = _log(cfg.local_log, maximum_bytes)
        server.launch(source_capture=True)
        server.await_ready()
        hit("image.after_source_launch")
        with ExitStack() as snapshot:
            source = snapshot.enter_context(server.connect(read_only=True, source_capture=True))
            admit_source_catalog(source)
            source.autocommit = False
            snapshot.enter_context(source.transaction())
            source.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            _snapshot_format(source)
            check_source_settings(source)
            recovery, directory, pg_version = source.execute(
                "SELECT pg_catalog.pg_is_in_recovery(), current_setting('data_directory'),"
                " current_setting('server_version_num')").fetchone()
            if recovery:
                raise _refuse("image_source_recovery")
            server.require_target(directory)
            origin = backup.current_config(source, cfg.tenant)
            if (origin is None or origin["recovery_public_key"] != kit.recovery_recipient
                    or origin["signing_public_key"] != kit.signing_public_key
                    or selected.kit_signing_public_key != kit.signing_public_key):
                raise _refuse("image_recipient")
            log_key = kms.get_secret(restore.LOG_KEY_SECRET)
            signing_key = kms.get_secret(archive.SIGNING_SECRET)
            if log_key is None or signing_key is None:
                raise _refuse("image_keys")
            cut = verify_starting_cut(source, anchor, selected=selected, archive_name=archive_name,
                                      original_log=original_log, log_key=log_key, instance=kit.instance,
                                      result_reader=reader, store=store, archive_target=archive_target)
            upgrade_log.verify_contents(source, cfg.tenant, log_key, original_log)
            refs, destroyed = _key_refs(source, cfg.tenant)
            if any(kms.has_scope_key(ref) for ref in destroyed):
                raise _refuse("image_destroyed_key")
            keys = _keys(kms, refs, log_key)
            snapshot_id, = source.execute("SELECT pg_export_snapshot()").fetchone()
            anchor_id, = anchor.execute("SELECT pg_export_snapshot()").fetchone()
            check_source_settings(source)
            source_dsn = server.capture_conninfo() if launcher is None else None
            source_endpoint = launcher.source if launcher is not None else None
            anchor_endpoint = launcher.anchor if launcher is not None else None
            catalog = _catalog_digest(source, cfg.pg_bin, snapshot_id, source_dsn=source_dsn,
                                      launcher=launcher, endpoint=source_endpoint)
            if catalog != _catalog_digest(anchor, cfg.pg_bin, anchor_id, launcher=launcher, endpoint=anchor_endpoint):
                raise _refuse("image_catalog")
            role_database = _role_database(source, cfg, data_fd=None if launcher is not None else server._data,
                                           launcher=launcher, endpoint=source_endpoint)
            if role_database != _role_database(anchor, cfg, launcher=launcher, endpoint=anchor_endpoint):
                raise _refuse("image_role_database")
            source_registry = restore._source_stage_registry()
            binding = {"instance": kit.instance, "tenant": cfg.tenant, "attempt": attempt,
                       "enrollment": record["enrollment"], "profile": record["profile"],
                       "source_cluster": record["cluster"], "attested_source_build": attested_source_build,
                       "pg_version": pg_version, "oracle": ORACLE, "catalog_digest": catalog,
                       "role_database_digest": role_database,
                       "source_registry": [[m.version, m.digest()] for m in source_registry],
                       "plan": [[m.version, m.digest()] for m in migrate.MIGRATIONS[len(source_registry):]],
                       "ordinary_archive_digest": selected_file.digest,
                       "ordinary_archive_name": archive_name,
                       "ordinary_archive_target": archive_target,
                       "original_log_identity": log_identity,
                       "cut": _cut_binding(cut),
                       "logical_digest": logical_digest(source)}
            check_source_settings(source)
            with _data_dump(cfg.pg_bin, snapshot_id, source_dsn=source_dsn, launcher=launcher) as pg:
                deadline = None if launcher is None else time.monotonic() + stream_timeout(pg.slot)
                names = {"keys", "log", "database"} | {f"payload/{part.unit}" for part in cut.payloads}

                def components():
                    yield "keys", BytesIO(keys)
                    yield "log", BytesIO(original_log)
                    for part in cut.payloads:
                        yield f"payload/{part.unit}", BytesIO(store.get(part.unit, part.digest))
                    timeout = None if deadline is None else deadline - time.monotonic()
                    yield "database", archive._OutputReader(child_output(pg, timeout=timeout))

                def stopped():
                    if deadline is not None and time.monotonic() >= deadline:
                        raise _refuse("image_dump")
                    if pg.wait(timeout=10 if deadline is None else deadline - time.monotonic()):
                        raise _refuse("image_dump")
                    snapshot.close()
                    if not server.stop():
                        raise _refuse("image_stop")
                    if launcher is None:
                        server.require_clean_image_source()
                    else:
                        server.require_clean_image_source(after=True)
                        launcher.require_healthy()
                    upgrade._require_image_prepared(cfg, record)
                    selected_file.require_current(archive_name)
                    if (_log(cfg.local_log, maximum_bytes) != (original_log, log_identity)
                            or kms.get_secret(restore.LOG_KEY_SECRET) != log_key
                            or kms.get_secret(archive.SIGNING_SECRET) != signing_key
                            or _keys(kms, refs, log_key) != keys
                            or any(kms.has_scope_key(ref) for ref in destroyed)
                            or store.recovery_inventory() != {part.unit for part in cut.payloads}):
                        raise _refuse("image_external_state")
                    for part in cut.payloads:
                        store.get(part.unit, part.digest)

                try:
                    with (launcher.write_phase("custody") if launcher is not None else nullcontext()), \
                            upgrade_custody._parent(cfg) as (directory, identity):
                        if identity != record["custody_parent"]:
                            raise _refuse("image_custody")
                        output = upgrade_image.seal(directory, record["image"], components(), binding=binding,
                                                    kit=kit, signing_private=signing_key, maximum_bytes=maximum_bytes,
                                                    before_publish=stopped, hit=hit)
                finally:
                    if pg.poll() is None:
                        pg.kill()
            return Captured(binding, frozenset(names), output)
    except Held as error:
        raise _refuse(str(error)) from None
    except (OSError, ObjectUnavailable, KeyError, TypeError, ValueError, crypto.KmsUnavailable, psycopg.Error,
            subprocess.SubprocessError) as error:
        raise _refuse("image_capture", **crypto.outage(error)) from None
    finally:
        server.stop()


def _restore_database(stage, pg_bin: str, image: archive._Range, *, launcher=None) -> None:
    if launcher is not None:
        raise _refuse(VERIFIER_RESTORE_HELD)
    upgrade.require_legacy_programs()
    cmd = [os.path.join(pg_bin, "pg_restore"), "--no-password", "--exit-on-error",
           "--single-transaction", "--dbname", stage.info.dsn]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          env=_pg_environment()) as pg:
        try:
            timeout = 120
            deadline = time.monotonic() + timeout
            for _ in child_output(pg, image, timeout=timeout):
                pass
            if pg.wait(timeout=max(0, deadline - time.monotonic())) != 0 or image.left or pg.input_closed_early:
                raise _refuse("image_load")
        finally:
            if pg.poll() is None:
                pg.kill()


@gateb_entry.guarded(lambda cfg, *args, **kwargs: cfg, gateb_entry.Transaction.LAUNCH,
                    paths=lambda *args, **kwargs: (kwargs.get("stage_keys"),
                                                   getattr(kwargs.get("stage_store"), "root", None)))
def verify_prepared(cfg, record: dict, captured: Captured, *, kit: archive.Kit, scratch,
                    stage, anchor, selected: archive.Validated, archive_name: str,
                    stage_keys: str, stage_store: ObjectStore, maximum_bytes: int, launcher=None) -> None:
    """Reload the authenticated image into a fresh, protected verification allocation.

    The caller pins and owns the isolated destination, its encryption, and
    each registered scratch allocation. The stage uses its own command-line
    network, authentication and path settings, with TCP disabled. With a
    restart-pending assignment its data directory and configuration files must
    be local and readable by the supervisor. The prepared fence stays installed.
    """
    upgrade._require_image_prepared(cfg, record)
    stage_endpoint = launcher.verification if launcher is not None else None
    if launcher is not None:
        launcher.require_session(launcher.anchor, anchor)
        launcher.require_session(stage_endpoint, stage)
        if getattr(selected, "_selection_launcher", None) is not launcher:
            raise _refuse("image_selection")
    binding = captured.binding
    selected_file = selected.file_binding
    if (binding["oracle"] != ORACLE
            or binding["attempt"] != record["attempt"] or binding["enrollment"] != record["enrollment"]
            or binding["profile"] != record["profile"] or binding["source_cluster"] != record["cluster"]
            or binding["tenant"] != cfg.tenant or binding["instance"] != kit.instance
            or binding["cut"]["archive_id"] != selected.archive_id
            or binding["ordinary_archive_name"] != archive_name
            or selected_file is None or binding["ordinary_archive_digest"] != selected_file.digest
            or not stage.autocommit):
        raise _refuse("image_verification_binding")
    try:
        anchor_id, = anchor.execute("SELECT system_identifier FROM pg_catalog.pg_control_system()").fetchone()
        if str(anchor_id % (1 << 64)) == record["cluster"]["system_identifier"]:
            raise _refuse("image_anchor_cluster")
        archive_target = _selected_archive_target(anchor, cfg.tenant, selected_file, archive_name)
        if archive_target != binding["ordinary_archive_target"]:
            raise _refuse("image_verification_binding")
        selected_file.require_current(archive_name)
        if stage_store.recovery_inventory():
            raise _refuse("image_verification_binding")
        system_id, populated, recovery, version = stage.execute(
            "SELECT system_identifier, EXISTS (SELECT FROM pg_catalog.pg_namespace WHERE nspname IN"
            " ('canonical','upms_meta','upms_migration','serving')), pg_catalog.pg_is_in_recovery(),"
            " current_setting('server_version_num') FROM pg_catalog.pg_control_system()").fetchone()
        if (populated or recovery or version != binding["pg_version"] or system_id == anchor_id
                or str(system_id % (1 << 64)) == record["cluster"]["system_identifier"]):
            raise _refuse("image_verification_target")
        if launcher is not None and not verifier_inventory_empty(stage, stage_endpoint.account):
            raise _refuse("image_verification_target")
        listen_addresses, = stage.execute("SHOW listen_addresses").fetchone()
        if listen_addresses != "":
            raise _refuse("image_verification_target")
        if launcher is not None:
            raise _refuse(VERIFIER_RESTORE_HELD)
        with stage.transaction():
            stage.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            _snapshot_format(stage)
            if _role_database(stage, cfg, launcher=launcher, endpoint=stage_endpoint) != binding["role_database_digest"]:
                raise _refuse("image_role_database")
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
            _snapshot_format(stage)
            stage_snapshot, = stage.execute("SELECT pg_export_snapshot()").fetchone()
            refs, _ = _key_refs(stage, cfg.tenant)
            if set(refs) != keys["scope_keys"].keys():
                raise _refuse("image_key_scope")
            with closing(Committer(stage.info.dsn, cfg.tenant, kms, derive_request_key(log_key))) as reader:
                observed = verify_starting_cut(stage, anchor, selected=selected, archive_name=archive_name,
                                               original_log=original_log, log_key=log_key, instance=kit.instance,
                                               result_reader=reader, store=stage_store, archive_target=archive_target)
            upgrade_log.verify_contents(stage, cfg.tenant, log_key, original_log)
            if (_cut_binding(observed) != binding["cut"] or logical_digest(stage) != binding["logical_digest"]
                    or _catalog_digest(stage, cfg.pg_bin, stage_snapshot, launcher=launcher,
                                       endpoint=stage_endpoint) != binding["catalog_digest"]
                    or _role_database(stage, cfg, launcher=launcher, endpoint=stage_endpoint,
                                      after=True) != binding["role_database_digest"]):
                raise _refuse("image_oracle")
        upgrade._require_image_prepared(cfg, record)
    except (OSError, ObjectUnavailable, ValueError, TypeError, KeyError, crypto.KmsUnavailable, psycopg.Error,
            subprocess.SubprocessError) as error:
        raise _refuse("image_verify_load", **crypto.outage(error)) from None
