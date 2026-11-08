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
import shutil
import socket
import subprocess
import tempfile

import psycopg


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Cluster:
    def __init__(self) -> None:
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

    def _run(self, *args: str) -> None:
        subprocess.run([os.path.join(self.bin, args[0]), *args[1:]], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    def start(self) -> "Cluster":
        self._run("initdb", "-D", self.data, "--data-checksums", "-A", "trust",
                  "-E", "UTF8", "--locale=C", "-U", self.superuser)
        if self.tcp:
            listen = f"-c listen_addresses=127.0.0.1 -c port={self.port} -c unix_socket_directories=''"
        else:
            listen = f"-c listen_addresses='' -c unix_socket_directories={self.sock}"
        opts = f"{listen} -c wal_level=replica -c synchronous_commit=on -c fsync=on"
        try:
            self._run("pg_ctl", "-D", self.data, "-w", "-l", os.path.join(self.root, "log"),
                      "-o", opts, "start")
        except subprocess.CalledProcessError:
            with open(os.path.join(self.root, "log")) as f:
                tail = f.read()[-2000:]
            shutil.rmtree(self.root, ignore_errors=True)
            raise RuntimeError(f"PostgreSQL did not start:\n{tail}") from None
        return self

    def stop(self) -> None:
        try:
            self._run("pg_ctl", "-D", self.data, "-w", "-m", "immediate", "stop")
        finally:
            shutil.rmtree(self.root, ignore_errors=True)

    def conninfo(self, dbname: str = "postgres", user: str | None = None) -> str:
        host = f"127.0.0.1 port={self.port}" if self.tcp else self.sock
        return f"host={host} dbname={dbname} user={user or self.superuser}"

    def create_database(self, name: str) -> str:
        with psycopg.connect(self.conninfo(), autocommit=True) as c:
            c.execute(f'CREATE DATABASE "{name}"')
        return name
