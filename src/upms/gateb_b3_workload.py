"""The reviewed PostgreSQL executable and runtime tree used by E24."""

from contextlib import ExitStack
from hashlib import file_digest
import os
from pathlib import Path
import pwd
import re
import socket
import stat
import struct
from types import MappingProxyType

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo

from .gateb_b0d_launch import (LIVE_PG, SOURCE_SOCKETS, SOURCE_TMP, LivePgPin, Pin, ScratchMismatch,
                              check_scratch_pin, role_path, scratch_scope)
from .gateb_b0d_lock import Held, identity
from .gateb_lock import trusted_directory
from .gateb_scratch import COPY_STEM_PATTERN, SCOPES, VERIFY_UNSCOPED
from .gateb_project_quota import scope_view

PROGRAMS = frozenset(("postgres", "pg_controldata", "pg_dump", "pg_restore", "pg_config", "initdb"))
_READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK
_DIRECTORY = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
_VERIFY = "scratch:verify"
PREFLIGHT_UNPROVED = "b3_scratch_capacity_unproved"
BOUNDARY_MISMATCH = "b3_scratch_boundary_mismatch"
WRITER_QUOTA = "b3_scratch_writer_quota_exceeded"
WRITE_FAULT = "b3_scratch_write_fault"
_LOADER = "lib/ld-linux-x86-64.so.2"
_INIT_SHELL = Path("/bin/sh")
_INIT_LOADER = Path("/lib64/ld-linux-x86-64.so.2")
_INIT_LIBC = Path("/lib/x86_64-linux-gnu/libc.so.6")
ANCHOR_SCOPE = (_VERIFY, "scope-anchor")
VERIFIER_SCOPE = (_VERIFY, "scope-verifier")
SELECTION_SCOPE = (_VERIFY, "scope-selection")
ANCHOR_DATA = "anchor-data"
ARCHIVE_SELECTION = "archive-selection"
SOCKET_DIRECTORIES = MappingProxyType({"source": "source-socket", "verify": "verify-socket",
                                      "anchor": "anchor-socket"})
_SIGNAL_FILES = ("standby.signal", "recovery.signal", "backup_label", "tablespace_map")
SOURCE_SETTINGS = MappingProxyType({
    "temp_file_limit": "0", "temp_tablespaces": "", "work_mem": "4MB",
    "hash_mem_multiplier": "1", "max_parallel_workers": "0",
    "max_parallel_workers_per_gather": "0", "max_parallel_maintenance_workers": "0",
    "default_transaction_read_only": "on", "synchronous_commit": "local",
    "session_preload_libraries": "", "local_preload_libraries": "",
})
MAINTENANCE_SETTINGS = MappingProxyType({
    "archive_mode": "off", "archive_command": "", "archive_library": "", "restore_command": "",
    "primary_conninfo": "", "primary_slot_name": "", "archive_cleanup_command": "", "recovery_end_command": "", "shared_preload_libraries": "",
    "session_preload_libraries": "", "local_preload_libraries": "",
})
COMMON_CAPACITY_SETTINGS = MappingProxyType({
    "wal_log_hints": "off", "full_page_writes": "on", "wal_compression": "off",
    "wal_init_zero": "on", "min_wal_size": "32MB", "wal_keep_size": "0",
    "checkpoint_completion_target": "0.5", "max_wal_senders": "0", "max_replication_slots": "0",
    "old_snapshot_threshold": "-1", "shared_buffers": "128MB", "wal_buffers": "16MB",
    "max_connections": "8", "superuser_reserved_connections": "1", "maintenance_work_mem": "64MB",
    "autovacuum": "off", "temp_buffers": "8MB", "huge_pages": "off", "jit": "off",
    "max_worker_processes": "0", "max_logical_replication_workers": "0", "max_parallel_workers": "0",
    "max_parallel_workers_per_gather": "0", "max_parallel_maintenance_workers": "0",
    "max_locks_per_transaction": "640", "max_prepared_transactions": "0",
    "autovacuum_max_workers": "1", "temp_tablespaces": "", "work_mem": "4MB",
    "hash_mem_multiplier": "1", "fsync": "on", "synchronous_commit": "local",
    "synchronous_standby_names": "",
    "log_line_prefix": "%m [%p] %e ", "log_error_verbosity": "default",
    "log_timezone": "UTC", "lc_messages": "C",
})
_CLUSTER_SETTINGS = MappingProxyType({
    "source": MappingProxyType({"wal_level": "replica", "max_wal_size": "4GB",
                                "checkpoint_timeout": "1d", "wal_recycle": "off", "temp_file_limit": "0",
                                "statement_timeout": "5min"}),
    "anchor": MappingProxyType({"wal_level": "replica", "max_wal_size": "128MB",
                                "checkpoint_timeout": "5min", "wal_recycle": "on", "temp_file_limit": "640MB",
                                "restart_after_crash": "off"}),
    "verify": MappingProxyType({"wal_level": "minimal", "wal_skip_threshold": "0",
                                "max_wal_size": "4GB", "checkpoint_timeout": "1d",
                                "wal_recycle": "off", "temp_file_limit": "640MB", "restart_after_crash": "off"}),
})


def _check_settings(conn, settings, reason):
    actual = conn.execute(
        "SELECT " + ", ".join("pg_catalog.current_setting(%s)" for _ in settings), list(settings)
    ).fetchone()
    if actual != tuple(settings.values()):
        raise Held(reason)


def source_options():
    return " ".join(f"-c {name}={value}" for name, value in SOURCE_SETTINGS.items())


def postgres_conninfo(*, host, port, account, database, source):
    return make_conninfo(host=str(host), hostaddr="", port=port, user=account, dbname=database,
                         requirepeer=account, sslmode="disable", gssencmode="disable",
                         options=source_options() if source else "")


def dump_options(snapshot, *, schema_only):
    if not isinstance(snapshot, str) or not re.fullmatch(r"[0-9A-Fa-f]+-[0-9A-Fa-f]+-[0-9]+", snapshot):
        raise Held("b3_postgres_snapshot_unproved")
    mode = ("--schema-only", "--restrict-key=UPMSCatalogDigest1") if schema_only else ("--format=custom",)
    if not schema_only:
        mode += ("--compress=none",)
    return ("--snapshot", snapshot, *mode)


def check_source_settings(conn):
    _check_settings(conn, SOURCE_SETTINGS, "b3_source_settings_unproved")


def admit_source_catalog(conn, *, capacity=False):
    check_source_settings(conn)
    if capacity:
        _check_overrides(conn, capacity_settings("source"), "b3_source_catalog_settings_present")
        return
    _check_overrides(conn, SOURCE_SETTINGS, "b3_source_catalog_settings_present")


def _check_overrides(conn, settings, reason):
    # Function settings are local to the connected database. Checking all of its
    # routines covers calls made indirectly through views, functions and operators.
    present, = conn.execute(
        """SELECT EXISTS (
               SELECT FROM pg_catalog.pg_db_role_setting AS s,
                           pg_catalog.unnest(s.setconfig) AS v(entry)
               WHERE pg_catalog.lower(pg_catalog.split_part(entry, '=', 1)) = ANY(%s)
               UNION ALL
               SELECT FROM pg_catalog.pg_proc AS p,
                           pg_catalog.unnest(p.proconfig) AS v(entry)
               WHERE pg_catalog.lower(pg_catalog.split_part(entry, '=', 1)) = ANY(%s)
           )""", (list(settings), list(settings))
    ).fetchone()
    if present:
        raise Held(reason)


def capacity_settings(purpose):
    return {**MAINTENANCE_SETTINGS, **COMMON_CAPACITY_SETTINGS, **_CLUSTER_SETTINGS[purpose],
            **(SOURCE_SETTINGS if purpose == "source" else {})}


def check_capacity_settings(conn, purpose):
    checksums = "on" if purpose == "source" else "off"
    _check_settings(conn, {"data_checksums": checksums}, "b3_postgres_checksums_unproved")
    _check_settings(conn, {**capacity_settings(purpose), "archive_command": "(disabled)", "block_size": "8192",
                           "wal_segment_size": "16MB", "listen_addresses": "",
                           "unix_socket_permissions": "0700"}, "b3_postgres_settings_unproved")
    if conn.execute(
        "SELECT pg_catalog.pg_is_in_recovery()"
        " OR EXISTS (SELECT FROM pg_catalog.pg_replication_slots)"
        " OR EXISTS (SELECT FROM pg_catalog.pg_prepared_xacts)"
    ).fetchone() != (False,):
        raise Held("b3_postgres_state_unproved")
    if purpose == "source":
        admit_source_catalog(conn, capacity=True)
    else:
        _check_overrides(conn, capacity_settings(purpose), "b3_postgres_catalog_settings_present")
    return checksums


def verifier_inventory_empty(conn, account):
    """Check the fresh PostgreSQL 16 fixture before any stage is created."""
    clean = conn.execute(
        """SELECT pg_catalog.current_database() = 'postgres'
            AND current_user = %s
            AND (SELECT array_agg(datname::text ORDER BY datname) FROM pg_catalog.pg_database)
                = ARRAY['postgres','template0','template1']
            AND NOT EXISTS (SELECT FROM pg_catalog.pg_database
                            WHERE (oid, datname, datistemplate, datallowconn) NOT IN
                                  ((1, 'template1', true, true), (4, 'template0', true, false),
                                   (5, 'postgres', false, true))
                                  OR datdba <> 10 OR dattablespace <> 1663 OR encoding <> 6
                                  OR datlocprovider <> 'c' OR datcollate <> 'C' OR datctype <> 'C')
            AND EXISTS (SELECT FROM pg_catalog.pg_authid WHERE oid = 10 AND rolname = %s AND rolsuper)
            AND NOT EXISTS (SELECT FROM pg_catalog.pg_db_role_setting)
            AND NOT EXISTS (SELECT FROM pg_catalog.pg_class WHERE oid >= 16384)
            AND (SELECT array_agg(extname::text) FROM pg_catalog.pg_extension) = ARRAY['plpgsql']
            AND NOT EXISTS (SELECT FROM pg_catalog.pg_depend WHERE objid >= 16384 OR refobjid >= 16384)
            AND NOT EXISTS (SELECT FROM pg_catalog.pg_shdepend WHERE objid >= 16384 OR refobjid >= 16384)
            AND NOT EXISTS (SELECT FROM pg_catalog.pg_largeobject_metadata)
            AND NOT EXISTS (SELECT FROM pg_catalog.pg_seclabel)
            AND NOT EXISTS (SELECT FROM pg_catalog.pg_shseclabel)""",
        (account, account),
    ).fetchone() == (True,)
    if not clean:
        return False

    # Some standalone objects have no recorded dependency on another user
    # object (for example an all-tables publication). Scan the OID column of
    # every stock object catalog, including the shared catalogs.
    catalogs = conn.execute(
        """SELECT c.relname FROM pg_catalog.pg_class c
           JOIN pg_catalog.pg_attribute a ON a.attrelid = c.oid
           WHERE c.relnamespace = 'pg_catalog'::regnamespace AND c.relkind = 'r'
             AND a.attname = 'oid' AND a.atttypid = 'oid'::regtype AND NOT a.attisdropped"""
    ).fetchall()
    if not catalogs:
        return False
    checks = [
        sql.SQL("NOT EXISTS (SELECT FROM {} WHERE oid >= 16384)").format(sql.Identifier("pg_catalog", name))
        for (name,) in catalogs
    ]
    return conn.execute(sql.SQL("SELECT ") + sql.SQL(" AND ").join(checks)).fetchone() == (True,)


def _interpreter(stream):
    """Read the interpreter of the installed x86-64 ELF program."""
    header = stream.read(64)
    if (len(header) != 64 or not header.startswith(b"\x7fELF\x02\x01\x01")
            or struct.unpack_from("<H", header, 18) != (62,)):
        raise Held("b3_workload_interpreter_unproved")
    offset, = struct.unpack_from("<Q", header, 32)
    size, count = struct.unpack_from("<HH", header, 54)
    if size != 56 or not 1 <= count <= 128:
        raise Held("b3_workload_interpreter_unproved")
    stream.seek(offset)
    table = stream.read(size * count)
    if len(table) != size * count:
        raise Held("b3_workload_interpreter_unproved")
    matches = [(file_offset, length)
               for kind, _, file_offset, _, _, length, _, _ in struct.iter_unpack("<IIQQQQQQ", table)
               if kind == 3]
    if len(matches) != 1 or not 1 <= matches[0][1] <= 4096:
        raise Held("b3_workload_interpreter_unproved")
    offset, length = matches[0]
    stream.seek(offset)
    return stream.read(length)


class PostgresEndpoint:
    """Private pathname socket and fixed E24 launch options from held pins."""

    def __init__(self, *, role, data, scratch, port, database, verification_data=None, anchor=False,
                 scopes):
        if (role not in {"live", _VERIFY} or data.fixture is not scratch.fixture
                or data.path != role_path(data.fixture.root, LIVE_PG if role == "live" else role)
                or role == "live" and not isinstance(data, LivePgPin)
                or scratch.path != role_path(data.fixture.root, _VERIFY)
                or type(port) is not int or not 1 <= port <= 65535
                or not database or "\0" in database):
            raise Held("b3_postgres_endpoint_unproved")
        if (anchor and (role != _VERIFY or verification_data is not None)
                or role == "live" and verification_data is not None
                or role == _VERIFY and not anchor and verification_data is not None and (
                    verification_data.fixture is not scratch.fixture
                    or verification_data.path.parent != scratch.path / VERIFIER_SCOPE[-1]
                    or not re.fullmatch(COPY_STEM_PATTERN + r"\.verify",
                                        verification_data.path.name))):
            raise Held("b3_postgres_endpoint_unproved")
        self.role = role
        self.purpose = "anchor" if anchor else "source" if role == "live" else "verify"
        self.data = data
        self.scratch = scratch
        self.scopes = MappingProxyType(dict(scopes))
        self.source_tmp = self.scopes.get(SOURCE_TMP)
        self.socket_parent = self.scopes.get(SOURCE_SOCKETS)
        self.socket_pin = None
        self.verification_data = verification_data
        self.port = port
        self.database = database
        self._hba_identity = None
        self.account = pwd.getpwuid(data.fixture.uid).pw_name
        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", self.account):
            raise Held("b3_postgres_account_unproved")

    @property
    def data_scope(self):
        return ANCHOR_SCOPE if self.purpose == "anchor" else VERIFIER_SCOPE

    @property
    def data_role(self):
        if self.role == "live":
            return LIVE_PG
        if self.verification_data is None:
            raise Held("b3_postgres_endpoint_unproved")
        return (*self.data_scope, self.verification_data.path.name)

    @property
    def socket_role(self):
        return (*SOURCE_SOCKETS, self.socket_name)

    def scope_pin(self, role):
        pin = self.scopes.get(role)
        if pin is None or pin.path != role_path(self.scratch.fixture.root, role):
            raise Held("b3_postgres_endpoint_unproved")
        self.scratch.check()
        check_scratch_pin(role, pin, self.scratch)
        return pin

    def _check_tmp(self):
        if os.listdir(self.scope_pin(SOURCE_TMP).fd):
            raise Held("b3_scratch_in_use")

    def create_child(self, role):
        if scratch_scope(role) is None:
            raise Held("b3_postgres_endpoint_unproved")
        self._check_tmp()
        parent = self.scope_pin(role[:-1])
        os.mkdir(role[-1], mode=0o700, dir_fd=parent.fd)
        pin = Pin.from_parent(parent, role[-1])
        try:
            check_scratch_pin(role, pin, parent)
        except BaseException:
            pin.close()
            raise
        return pin

    def launch_pins(self, program, *, setting=None, restore=None, selection=None):
        cwd = SOURCE_TMP
        pins = {_VERIFY: self.scratch, SOURCE_TMP: self.source_tmp}
        if program in {"postgres", "pg_controldata", "initdb"}:
            cwd = self.data_role
            if self.role == "live":
                pins.update({LIVE_PG: self.data, "live": self.data.live})
            else:
                pins.update({self.data_scope: self.scopes.get(self.data_scope), cwd: self.verification_data})
        if self._uses_socket(program, setting, restore):
            pins.update({SOURCE_SOCKETS: self.socket_parent, self.socket_role: self.socket_pin})
        if selection is not None:
            pins.update({SELECTION_SCOPE: self.scopes.get(SELECTION_SCOPE),
                         (*SELECTION_SCOPE, ARCHIVE_SELECTION): selection})
        return cwd, pins

    @staticmethod
    def _uses_socket(program, setting, restore):
        return (program == "postgres" and setting is None or program == "pg_dump"
                or program == "pg_restore" and restore not in {"event", "tombstone"})

    def _operand(self, birth, pins, cwd_role, target, leaf=None):
        """Walk from the birth descriptor and check every reachable held directory."""
        fixture = self.scratch.fixture
        cwd = pins[cwd_role]
        anchors = {pin.path: pin for pin in pins.values()}
        current = cwd.path
        directory = birth.cwd_fd
        if (not os.path.samestat(os.fstat(directory), os.fstat(cwd.fd))
                or fixture.mount_id(directory) != fixture.mount_id(cwd.fd)):
            raise Held("b3_postgres_endpoint_unproved")
        with ExitStack() as held:
            for step in Path(birth.paths[target]).parts:
                try:
                    directory = os.open(step, _DIRECTORY, dir_fd=directory)
                except OSError as error:
                    raise Held("b3_postgres_endpoint_unproved") from error
                held.callback(os.close, directory)
                current = current.parent if step == ".." else current / step
                if current in anchors:
                    pinned = anchors[current].fd
                    if (not os.path.samestat(os.fstat(directory), os.fstat(pinned))
                            or fixture.mount_id(directory) != fixture.mount_id(pinned)):
                        raise Held("b3_postgres_endpoint_unproved")
            pinned = pins[target].fd
            parent = os.fstat(directory)
            if (not os.path.samestat(parent, os.fstat(pinned))
                    or fixture.mount_id(directory) != fixture.mount_id(pinned)):
                raise Held("b3_postgres_endpoint_unproved")
            if leaf is not None:
                self._leaf(pins[target], leaf)

    def _leaf(self, pin, name):
        parent = os.fstat(pin.fd)
        try:
            info = os.stat(name, dir_fd=pin.fd, follow_symlinks=False)
            if (info.st_mode != stat.S_IFREG | 0o600 or info.st_nlink != 1
                    or (info.st_uid, info.st_dev) != (pin.fixture.uid, parent.st_dev)):
                raise Held("b3_postgres_endpoint_unproved")
            fd = os.open(name, _READ, dir_fd=pin.fd)
            try:
                opened = os.fstat(fd)
                if (not os.path.samestat(info, opened)
                        or (opened.st_uid, opened.st_mode, opened.st_nlink)
                        != (info.st_uid, info.st_mode, info.st_nlink)
                        or pin.fixture.mount_id(fd) != pin.fixture.mount_id(pin.fd)):
                    raise Held("b3_postgres_endpoint_unproved")
                if name == "pg_hba.conf":
                    self._check_hba(fd, parent.st_dev)
            finally:
                os.close(fd)
        except OSError as error:
            raise Held("b3_postgres_endpoint_unproved") from error

    @property
    def socket_name(self):
        return SOCKET_DIRECTORIES[self.purpose]

    def _create_socket(self):
        self._checked_socket_address()
        contents = self._hba_content()
        if len(contents) > 4096:
            raise Held("b3_postgres_endpoint_unproved")
        pin = self.create_child(self.socket_role)
        try:
            config = os.open("pg_hba.conf", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                             0o600, dir_fd=pin.fd)
            with os.fdopen(config, "wb") as stream:
                stream.write(contents)
                stream.flush()
                self._hba_identity = identity(os.fstat(stream.fileno()))
        except BaseException:
            pin.close()
            raise
        self.socket_pin = pin

    def require_scope_fit(self, role=None, *, payload=0, directories=0, inodes=None, empty_child=None):
        from . import gateb_host as host

        scope_role = role
        target = None
        try:
            if role is not None and (len(role) != 2 or scratch_scope(role) is None or role[0] != _VERIFY):
                raise Held(PREFLIGHT_UNPROVED)
            self.scratch.check()
            quota = host._scope_quota(self.scratch.fd)
            # The per-scope pin joins also check the mount-root tag before
            # quota state can conflate a verified change with an unreadable view.
            pins = {}
            for scope in SCOPES["verify"]:
                scope_role = (_VERIFY, scope.name)
                pins[scope_role] = self.scope_pin(scope_role)
            scope_role = role
            quota.check_scratch_mount()
            root = host._scope_statvfs(quota, self.scratch.fd)
            physical = root.f_blocks, root.f_files, root.f_frsize
            if empty_child is not None:
                pin = pins[role]
                child_role, child = empty_child
                check_scratch_pin(child_role, child, pin)
                if set(os.listdir(pin.fd)) != {child_role[-1]} or os.listdir(child.fd):
                    raise Held("b3_scratch_in_use")
            physical_bytes = sum(kib * 1024 for kib, _ in VERIFY_UNSCOPED)
            physical_inodes = sum(count for _, count in VERIFY_UNSCOPED)
            for scope in SCOPES["verify"]:
                scope_role = (_VERIFY, scope.name)
                pin = pins[scope_role]
                info = host._scope_statvfs(quota, pin.fd)
                hard_kib, byte_remainder = divmod(info.f_blocks * info.f_frsize, 1024)
                if byte_remainder:
                    raise ValueError(PREFLIGHT_UNPROVED)
                used_bytes, used_inodes = scope_view(
                    info, physical, {"hard_kib": hard_kib, "hard_inodes": info.f_files})
                if (hard_kib, info.f_files) != (scope.hard_kib, scope.hard_inodes):
                    raise ScratchMismatch("b0d_pin_unproved", scope_role)
                remaining_bytes = scope.hard_kib * 1024 - used_bytes
                remaining_inodes = scope.hard_inodes - used_inodes
                physical_bytes += remaining_bytes
                physical_inodes += remaining_inodes
                if role is None or role == scope_role:
                    unit = info.f_frsize
                    available = host.Availability(info.f_bavail, info.f_favail, unit)
                    if inodes is None:
                        demand = host.CapacityDemand((remaining_bytes + unit - 1) // unit, remaining_inodes, unit)
                    else:
                        demand = host.CapacityDemand((payload + unit - 1) // unit + directories, inodes, unit)
                    host.require_capacity(available, demand)
                    if scope_role == role:
                        target = available
            scope_role = None
            root_free = host.physical_availability(self.scratch.fd,
                                                  geometry=host.MountedGeometry(*physical))
            host.require_capacity(root_free, host.CapacityDemand(
                (physical_bytes + root_free.block_size - 1) // root_free.block_size,
                physical_inodes, root_free.block_size))
            return target
        except ScratchMismatch:
            raise
        except (Held, OSError, ValueError, host.HostUnknown, host.CapacityBoundExceeded) as error:
            if isinstance(error, Held) and str(error) == "b3_scratch_in_use":
                raise
            fault = Held(PREFLIGHT_UNPROVED)
            fault.scratch_scope = scope_role
            raise fault from error

    def _hba_content(self):
        return f'local all "{self.account}" peer\n'.encode("ascii")

    def _check_hba(self, fd, device):
        contents = self._hba_content()
        info = os.fstat(fd)
        if (len(contents) > 4096 or identity(info) != self._hba_identity or info.st_dev != device
                or info.st_mode != stat.S_IFREG | 0o600 or info.st_uid != self.data.fixture.uid
                or info.st_nlink != 1 or os.read(fd, min(4096, len(contents) + 1)) != contents
                or info.st_size != len(contents)):
            raise Held("b3_postgres_endpoint_unproved")

    def _checked_socket_address(self):
        address = self._socket_address(self.scratch.path / SOURCE_SOCKETS[-1] / self.socket_name)
        name = f".s.PGSQL.{self.port}"
        if (not re.fullmatch(r"/[a-zA-Z0-9_./-]+", str(address))
                or len(os.fsencode(address / name)) > 107
                or len(os.fsencode(address / (name + ".lock"))) > 1023):
            raise Held("b3_postgres_endpoint_unproved")
        return address

    def _socket(self):
        parent = self.scope_pin(SOURCE_SOCKETS)
        if self.socket_pin is None:
            raise Held("b3_postgres_endpoint_unproved")
        check_scratch_pin(self.socket_role, self.socket_pin, parent)
        if self._hba_identity is not None:
            self._leaf(self.socket_pin, "pg_hba.conf")
        return self._checked_socket_address()

    def _socket_address(self, verified_path):
        return verified_path

    def conninfo(self):
        return self._conninfo(self._socket())

    def _conninfo(self, address):
        return postgres_conninfo(host=address, port=self.port, account=self.account,
                                 database=self.database, source=self.role == "live")

    def connect(self, pid):
        self._check_tmp()
        address = self.check_peer(pid)
        conn = psycopg.connect(self._conninfo(address), connect_timeout=10, autocommit=True)
        try:
            self.require_session(conn, pid)
        except BaseException:
            conn.close()
            raise
        return conn

    def require_session(self, conn, pid):
        try:
            with socket.socket(fileno=os.dup(conn.pgconn.socket)) as peer:
                credentials = peer.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
        except OSError as error:
            raise Held("b3_postgres_peer_unproved") from error
        peer_pid, uid, _ = struct.unpack("3i", credentials)
        if peer_pid != pid or uid != self.data.fixture.uid:
            raise Held("b3_postgres_peer_unproved")

    def check_peer(self, pid):
        """Check the listener immediately before a generated libpq program starts."""
        if type(pid) is not int or pid <= 0:
            raise Held("b3_postgres_peer_unproved")
        address = self._socket()
        path = address / f".s.PGSQL.{self.port}"
        try:
            before = path.lstat()
            if not stat.S_ISSOCK(before.st_mode) or before.st_uid != self.data.fixture.uid:
                raise Held("b3_postgres_peer_unproved")
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as peer:
                peer.settimeout(2)
                peer.connect(str(path))
                credentials = peer.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
            peer_pid, uid, _ = struct.unpack("3i", credentials)
            if (peer_pid != pid or uid != self.data.fixture.uid
                    or identity(before) != identity(path.lstat())):
                raise Held("b3_postgres_peer_unproved")
        except OSError as error:
            raise Held("b3_postgres_peer_unproved") from error
        return address

    def launch_inputs(self, program, executable, birth, pins, cwd_role, *, snapshot=None,
                      setting=None, schema_only=False, restore=None):
        expected_cwd, required = self.launch_pins(program, setting=setting, restore=restore)
        if cwd_role != expected_cwd or any(pin is None or pins.get(role) is not pin
                                          for role, pin in required.items()):
            raise Held("b3_postgres_endpoint_unproved")
        postmaster = program == "postgres" and setting is None
        if ((snapshot is not None or schema_only) and program != "pg_dump"
                or setting is not None and program != "postgres"
                or restore is not None and program != "pg_restore"):
            raise Held("b3_workload_inputs_unproved")
        args = [str(executable)]
        self._check_tmp()
        self._operand(birth, pins, cwd_role, SOURCE_TMP)
        data_path = "."
        config_file = "postgresql.conf"
        if program == "postgres":
            self._operand(birth, pins, cwd_role, cwd_role, config_file)
        if postmaster:
            self._operand(birth, pins, cwd_role, self.socket_role, "pg_hba.conf")
        if program == "postgres" and setting is not None:
            if setting != "data_directory":
                raise Held("b3_postgres_setting_unproved")
            args.extend(("-D", data_path, "-C", setting, "-c", f"config_file={config_file}",
                         "-c", f"data_directory={data_path}", "-c", "shared_preload_libraries="))
        elif program == "postgres":
            socket = self._socket()
            self._require_no_recovery(stopped=True)
            settings = {
                "listen_addresses": "", "unix_socket_directories": str(socket),
                "unix_socket_permissions": "0700", "port": self.port,
                "temp_tablespaces": "", "logging_collector": "off", "log_destination": "stderr",
                "external_pid_file": "", "ssl": "off", **capacity_settings(self.purpose),
                "data_directory": data_path,
                "config_file": config_file,
                "hba_file": f"{birth.paths[self.socket_role]}/pg_hba.conf",
            }
            args.extend(("-D", data_path))
            for name, value in settings.items():
                args.extend(("-c", f"{name}={value}"))
        elif program == "pg_controldata":
            self._require_no_recovery(stopped=True)
            args.append(data_path)
        elif program == "initdb" and self.purpose in {"anchor", "verify"}:
            self._require_empty_verification_data()
            args.extend(("-D", data_path, "-U", self.account, "--no-locale", "--encoding=UTF8", "--auth=peer"))
        elif program == "pg_restore" and restore in {"event", "tombstone"} and self.purpose == "anchor":
            args.extend(("-f", "-", "--data-only", "-n", "canonical", "-t", restore))
        elif program in {"pg_dump", "pg_restore"}:
            if program == "pg_restore" and (self.role != _VERIFY or restore not in (None, "anchor")):
                raise Held("b3_postgres_endpoint_unproved")
            args.extend(("--no-password", "--no-tablespaces", "--dbname", self.conninfo()))
            if program == "pg_dump":
                args.extend(dump_options(snapshot, schema_only=schema_only))
            else:
                args.extend(("--exit-on-error", "--single-transaction"))
                if restore == "anchor":
                    args.extend(("--data-only", "--disable-triggers"))
        elif program == "pg_config":
            args.append("--sharedir")
        else:
            raise Held("b3_workload_inputs_unproved")
        return tuple(args), ("LC_ALL=C", "TZ=UTC", f"TMPDIR={birth.paths[SOURCE_TMP]}")

    def _require_empty_verification_data(self):
        self._check_verification_data()
        if os.listdir(self.verification_data.fd):
            raise Held("b3_scratch_in_use")

    def recheck(self, program, *, setting=None, restore=None):
        self._check_tmp()
        if program in {"postgres", "pg_controldata", "initdb"}:
            if self.role == "live":
                self.data.check()
            else:
                self._check_verification_data()
        if self._uses_socket(program, setting, restore):
            self._socket()

    def _require_no_recovery(self, *, stopped=False):
        pin = self.verification_data or self.data
        pin.check()
        names = (*_SIGNAL_FILES, "postmaster.pid") if stopped else _SIGNAL_FILES
        for name in names:
            try:
                os.stat(name, dir_fd=pin.fd, follow_symlinks=False)
            except FileNotFoundError:
                continue
            raise Held("b3_postgres_recovery_file_present")

    def _check_verification_data(self):
        role = self.data_role
        parent = self.scope_pin(role[:-1])
        check_scratch_pin(role, self.verification_data, parent)
        if self.purpose == "verify" and set(os.listdir(parent.fd)) != {role[-1]}:
            raise Held("b3_scratch_in_use")


class Workload:
    """A fixed package inventory on paths that the service cannot replace."""

    def __init__(self, namespace, prefix, files, *, initializer_fingerprints=None):
        self.namespace = namespace
        self.prefix = Path(prefix)
        self.files = MappingProxyType(dict(files))
        self.initializer_fingerprints = MappingProxyType(dict(initializer_fingerprints or {}))
        if (not self.prefix.is_absolute() or not self.prefix.is_relative_to(namespace.root)
                or ".." in self.prefix.parts
                or not {f"bin/{name}" for name in PROGRAMS} <= self.files.keys()
                or _LOADER not in self.files
                or "share/postgresql/postgres.bki" not in self.files):
            raise Held("b3_workload_inventory_unproved")

    def initializer_path(self):
        # The fixture profile binds the system shell ELF and its host runtime.
        # initdb's backend looks up locale by name in this empty search path.
        fingerprints = self.initializer_fingerprints
        for name, path in (("shell", _INIT_SHELL), ("loader", _INIT_LOADER), ("libc", _INIT_LIBC)):
            self._verify_initializer_file(name, path, fingerprints.get(name))
        empty = self.prefix / "empty-path"
        try:
            with trusted_directory(self.namespace.root, empty, self.namespace.owner_uid) as directory:
                if os.listdir(directory):
                    raise Held("b3_initializer_path_unproved")
        except (OSError, ValueError) as error:
            raise Held("b3_initializer_path_unproved") from error
        return empty

    @staticmethod
    def _verify_initializer_file(name, path, expected):
        reason = f"b3_initializer_{name}_unproved"
        if expected is None:
            raise Held(reason)
        try:
            resolved = path.resolve(strict=True)
            with trusted_directory(Path("/"), resolved.parent, 0) as parent:
                fd = os.open(resolved.name, _READ, dir_fd=parent)
                with os.fdopen(fd, "rb") as stream:
                    info = os.fstat(fd)
                    if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o7022
                            or file_digest(stream, "sha256").hexdigest() != expected):
                        raise Held(reason)
                    current = path.stat()
                    if not os.path.samestat(info, current) or info.st_ctime_ns != current.st_ctime_ns:
                        raise Held(reason)
                    if name == "shell":
                        stream.seek(0)
                        if _interpreter(stream) != os.fsencode(_INIT_LOADER) + b"\0":
                            raise Held(reason)
        except (OSError, ValueError, RuntimeError) as error:
            raise Held(reason) from error

    def _file(self, path, digest, mode=None, interpreter=None):
        with trusted_directory(self.namespace.root, path.parent, self.namespace.owner_uid) as parent:
            fd = os.open(path.name, _READ, dir_fd=parent)
            with os.fdopen(fd, "rb") as stream:
                info = os.fstat(stream.fileno())
                if (not stat.S_ISREG(info.st_mode) or info.st_uid != self.namespace.owner_uid
                        or info.st_nlink != 1 or info.st_mode & 0o7022
                        or (mode is not None and stat.S_IMODE(info.st_mode) != mode)):
                    raise Held("b3_workload_inventory_unproved")
                if interpreter is not None:
                    if _interpreter(stream) != os.fsencode(interpreter) + b"\0":
                        raise Held("b3_workload_interpreter_unproved")
                    stream.seek(0)
                actual = file_digest(stream, "sha256").hexdigest()
                current = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
                if (actual != digest or identity(info) != identity(current)
                        or info.st_ctime_ns != current.st_ctime_ns):
                    raise Held("b3_workload_inventory_unproved")

    def verify(self, program):
        if program not in PROGRAMS:
            raise Held("b3_workload_inventory_unproved")
        files = set()

        def failed(error):
            raise error

        for name in ("bin", "lib", "share"):
            for directory, subdirs, names in os.walk(self.prefix / name, onerror=failed):
                path = Path(directory)
                with trusted_directory(self.namespace.root, path, self.namespace.owner_uid):
                    if any((path / child).is_symlink() for child in subdirs):
                        raise Held("b3_workload_inventory_unproved")
                    files.update((path / child).relative_to(self.prefix).as_posix() for child in names)
        if files != self.files.keys():
            raise Held("b3_workload_inventory_unproved")
        for name, digest in self.files.items():
            executable = name.startswith("bin/")
            mode = 0o555 if executable or name == _LOADER else None
            self._file(self.prefix / name, digest, mode, self.prefix / _LOADER if executable else None)
        name = f"bin/{program}"
        return self.prefix / name, self.files[name]
