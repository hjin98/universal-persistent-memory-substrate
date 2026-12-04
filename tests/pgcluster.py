"""A throwaway PostgreSQL 16 cluster for tests: real server, synthetic data only.

Initialized like the profile's cluster (data checksums, synchronous commit,
``wal_level=replica``). It listens on a Unix-domain socket in a short
directory by default; with ``UPMS_PG_TCP=1`` it listens on 127.0.0.1 at a free
port instead, for sandboxes that forbid creating Unix sockets. Authentication
is ``trust``: a test-only setting; deployment authentication is ``upms init``'s job.

Set ``UPMS_PG_BIN`` to the directory holding ``initdb`` and ``pg_ctl``
(the pinned conda-forge environment's ``bin``).
"""
from __future__ import annotations

import getpass
import os
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile

import psycopg
from psycopg.conninfo import make_conninfo

from upms import __file__ as upms_file
from upms.replica import STANDBY_NAME, STANDBY_SETTING


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Cluster:
    def __init__(self, *, primary_for_replica=False, archive_wal=False) -> None:
        self.bin = os.environ.get("UPMS_PG_BIN") or os.path.dirname(shutil.which("pg_ctl") or "")
        if not self.bin or not os.path.exists(os.path.join(self.bin, "initdb")):
            raise RuntimeError("set UPMS_PG_BIN to the PostgreSQL 16 bin directory")
        self.root = tempfile.mkdtemp(prefix="upmspg")
        self.data = os.path.join(self.root, "d")
        self.sock = os.path.join(self.root, "s")
        os.mkdir(self.sock, 0o700)
        self.superuser = getpass.getuser()
        self.tcp = os.environ.get("UPMS_PG_TCP") == "1"
        self.port = _free_port() if self.tcp else 5432
        self.primary_for_replica = primary_for_replica
        self.wal_spool = os.path.join(self.root, "wal-spool") if archive_wal else None
        if self.wal_spool is not None:
            os.mkdir(self.wal_spool, 0o700)

    def _run(self, *args: str) -> None:
        subprocess.run([os.path.join(self.bin, args[0]), *args[1:]], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    def start(self, *, upstream=None) -> "Cluster":
        try:
            if upstream is None:
                self._run("initdb", "-D", self.data, "--data-checksums", "-A", "trust",
                          "-E", "UTF8", "--locale=C", "-U", self.superuser)
            else:
                dsn = make_conninfo(upstream.conninfo(user="upms_backup"), application_name=STANDBY_NAME)
                self._run("pg_basebackup", "-D", self.data, "-d", dsn, "--wal-method=stream",
                          "--checkpoint=fast",
                          "--write-recovery-conf", "--no-password", "--slot=upms_fixture", "--create-slot")
            self.resume()
        except BaseException:
            self.stop()
            raise
        return self

    def resume(self):
        if self.tcp:
            listen = ["listen_addresses=127.0.0.1", f"port={self.port}", "unix_socket_directories="]
        else:
            listen = ["listen_addresses=", f"unix_socket_directories={self.sock}"]
        settings = [*listen, "wal_level=replica", "synchronous_commit=on", "fsync=on"]
        if self.primary_for_replica:
            # Only the committer's protected transactions opt into the sync
            # standby. Test setup and control writes need to run before it exists.
            settings.extend(("synchronous_commit=local", f"synchronous_standby_names={STANDBY_SETTING}"))
        if self.wal_spool is not None:
            # pg_ctl and archive_command each parse one shell command. Quote
            # the resource paths independently from PostgreSQL's substitutions.
            source = os.path.dirname(os.path.dirname(upms_file))
            command = (f"PYTHONPATH={shlex.quote(source)} {shlex.quote(sys.executable)} -B "
                       f"-m upms.replica_backup '%p' '%f' {shlex.quote(self.wal_spool)}")
            settings.extend(("archive_mode=on", "archive_timeout=60s", f"archive_command={command}"))
        opts = shlex.join([word for setting in settings for word in ("-c", setting)])
        try:
            self._run("pg_ctl", "-D", self.data, "-w", "-l", os.path.join(self.root, "log"),
                      "-o", opts, "start")
        except subprocess.CalledProcessError:
            path = os.path.join(self.root, "log")
            tail = ""
            if os.path.exists(path):
                with open(path) as log:
                    tail = log.read()[-2000:]
            raise RuntimeError(f"PostgreSQL did not start:\n{tail}") from None

    def halt(self):
        if not os.path.exists(os.path.join(self.data, "postmaster.pid")):
            return
        try:
            self._run("pg_ctl", "-D", self.data, "-w", "-m", "immediate", "stop")
        except subprocess.CalledProcessError:
            status = subprocess.run([os.path.join(self.bin, "pg_ctl"), "-D", self.data, "status"],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if status.returncode != 3:
                raise

    def stop(self) -> None:
        self.halt()
        if os.path.exists(self.root):
            shutil.rmtree(self.root)

    def conninfo(self, dbname: str = "postgres", user: str | None = None) -> str:
        host = "127.0.0.1" if self.tcp else self.sock
        return make_conninfo(host=host, port=self.port, dbname=dbname, user=user or self.superuser)

    def create_database(self, name: str) -> str:
        with psycopg.connect(self.conninfo(), autocommit=True) as c:
            c.execute(f'CREATE DATABASE "{name}"')
        return name
