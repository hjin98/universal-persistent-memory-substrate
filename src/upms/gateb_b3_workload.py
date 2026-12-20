"""The reviewed PostgreSQL executable and runtime tree used by E24."""

from hashlib import file_digest
import os
from pathlib import Path
import pwd
import re
import stat
import struct
from types import MappingProxyType

from psycopg.conninfo import make_conninfo

from .gateb_b0d_launch import role_path
from .gateb_b0d_lock import Held, identity
from .gateb_lock import trusted_directory

PROGRAMS = frozenset(("postgres", "pg_controldata", "pg_dump", "pg_restore", "pg_config"))
_READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK
_VERIFY = "scratch:verify"
_LOADER = "lib/ld-linux-x86-64.so.2"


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

    def __init__(self, *, role, data, scratch, port, database):
        if (role not in {"live", _VERIFY} or data.fixture is not scratch.fixture
                or data.path != role_path(data.fixture.root, role)
                or scratch.path != role_path(data.fixture.root, _VERIFY)
                or type(port) is not int or not 1 <= port <= 65535
                or not database or "\0" in database):
            raise Held("b3_postgres_endpoint_unproved")
        self.role = role
        self.data = data
        self.scratch = scratch
        self.port = port
        self.database = database
        self.account = pwd.getpwuid(data.fixture.uid).pw_name
        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", self.account):
            raise Held("b3_postgres_account_unproved")

    @property
    def socket_name(self):
        return "source-socket" if self.role == "live" else "verify-socket"

    def _socket(self):
        self.scratch.check()
        path = self.scratch.path / self.socket_name
        if (not re.fullmatch(r"/[a-zA-Z0-9_./-]+", str(path))
                or len(os.fsencode(path / f".s.PGSQL.{self.port}")) > 107):
            raise Held("b3_postgres_endpoint_unproved")
        fixture = self.scratch.fixture
        with trusted_directory(fixture.root, path, (fixture.owner_uid, fixture.uid)) as fd:
            pinned = os.stat(self.socket_name, dir_fd=self.scratch.fd, follow_symlinks=False)
            if (identity(os.fstat(fd)) != identity(pinned)
                    or pinned.st_uid != fixture.uid or stat.S_IMODE(pinned.st_mode) != 0o700
                    or fixture.mount_id(fd) != fixture.mount_id(self.scratch.fd)):
                raise Held("b3_postgres_endpoint_unproved")
        return path

    def conninfo(self):
        options = "-c temp_file_limit=0 -c temp_tablespaces= -c default_transaction_read_only=on"
        return make_conninfo(host=str(self._socket()), hostaddr="", port=self.port, user=self.account,
                             dbname=self.database, requirepeer=self.account, sslmode="disable",
                             gssencmode="disable", options=options if self.role == "live" else "")

    def launch_inputs(self, program, executable, birth, pins, cwd_role, *, snapshot=None,
                      setting=None, schema_only=False):
        if pins.get(self.role) is not self.data or pins.get(_VERIFY) is not self.scratch:
            raise Held("b3_postgres_endpoint_unproved")
        if cwd_role != (self.role if program == "postgres" else _VERIFY):
            raise Held("b3_postgres_endpoint_unproved")
        if ((snapshot is not None or schema_only) and program != "pg_dump"
                or setting is not None and program != "postgres"):
            raise Held("b3_workload_inputs_unproved")
        args = [str(executable)]
        if program == "postgres":
            socket = self._socket()
            settings = {
                "listen_addresses": "", "unix_socket_directories": str(socket),
                "unix_socket_permissions": "0700", "port": self.port,
                "temp_tablespaces": "", "logging_collector": "off", "log_destination": "stderr",
                "external_pid_file": "", "ssl": "off", "archive_mode": "off",
                "data_directory": ".",
                "config_file": f"{birth.paths[cwd_role]}/postgresql.conf",
                "hba_file": f"{birth.paths[_VERIFY]}/{self.socket_name}/pg_hba.conf",
            }
            if self.role == "live":
                settings.update(temp_file_limit=0, default_transaction_read_only="on",
                                shared_preload_libraries="", session_preload_libraries="",
                                local_preload_libraries="", max_logical_replication_workers=0,
                                fsync="on", synchronous_commit="local", synchronous_standby_names="",
                                wal_level="replica")
            args.extend(("-D", birth.paths[self.role]))
            for name, value in settings.items():
                args.extend(("-c", f"{name}={value}"))
            if setting is not None:
                if setting not in {"data_directory", "port", "shared_preload_libraries",
                                   "session_preload_libraries", "local_preload_libraries",
                                   "synchronous_standby_names", "wal_level", "temp_file_limit",
                                   "temp_tablespaces", "listen_addresses"}:
                    raise Held("b3_postgres_setting_unproved")
                args.extend(("-C", setting))
        elif program == "pg_controldata":
            args.append(birth.paths[self.role])
        elif program in {"pg_dump", "pg_restore"}:
            if program == "pg_restore" and self.role != _VERIFY:
                raise Held("b3_postgres_endpoint_unproved")
            args.extend(("--no-password", "--no-tablespaces", "--dbname", self.conninfo()))
            if program == "pg_dump":
                if not isinstance(snapshot, str) or not re.fullmatch(r"[0-9A-Fa-f]+-[0-9A-Fa-f]+-[0-9]+", snapshot):
                    raise Held("b3_postgres_snapshot_unproved")
                args.extend(("--snapshot", snapshot))
                if schema_only:
                    args.append("--schema-only")
                else:
                    args.extend(("--format=custom", "--compress=none"))
            else:
                args.append("--exit-on-error")
        elif program == "pg_config":
            args.append("--sharedir")
        else:
            raise Held("b3_workload_inputs_unproved")
        return tuple(args), ("LC_ALL=C", "TZ=UTC", f"TMPDIR={birth.paths[_VERIFY]}")

    def recheck(self, program):
        self.data.check()
        self.scratch.check()
        if program in {"postgres", "pg_dump", "pg_restore"}:
            self._socket()


class Workload:
    """A fixed package inventory on paths that the service cannot replace."""

    def __init__(self, namespace, prefix, files):
        self.namespace = namespace
        self.prefix = Path(prefix)
        self.files = MappingProxyType(dict(files))
        if (not self.prefix.is_absolute() or not self.prefix.is_relative_to(namespace.root)
                or ".." in self.prefix.parts
                or not {f"bin/{name}" for name in PROGRAMS} <= self.files.keys()
                or _LOADER not in self.files
                or "share/postgresql/postgres.bki" not in self.files):
            raise Held("b3_workload_inventory_unproved")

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
