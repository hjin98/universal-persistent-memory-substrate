"""Sparse files of a stopped PostgreSQL 16 cluster (layout rule SP-3), made by hand and by a real crash."""

from contextlib import contextmanager
import errno
import os
from pathlib import Path
import pwd
import shutil
import signal
import socket
import struct
import subprocess
import tempfile
import time
from unittest.mock import patch

import psycopg

from upms.gateb_first_write import _crc32c

PAGE = 8192
SEGMENT = "pg/pg_subtrans/0000"


def holed(path, size, written=()):
    """Write only the given (offset, length) parts of a file of this size."""
    with open(path, "wb") as stream:
        for offset, length in written:
            os.pwrite(stream.fileno(), b"\1" * length, offset)
        stream.truncate(size)
    os.chmod(path, 0o600)


def extents(path):
    found, at = [], 0
    with open(path, "rb") as stream:
        while True:
            try:
                start = os.lseek(stream.fileno(), at, os.SEEK_DATA)
            except OSError as error:
                if error.errno == errno.ENXIO:
                    return found
                raise
            at = os.lseek(stream.fileno(), start, os.SEEK_HOLE)
            found.append((start, at))


def sparse_files(live):
    return {str(path.relative_to(live)) for path in live.rglob("*")
            if path.is_file() and path.stat().st_blocks * 512 < path.stat().st_size}


@contextmanager
def at_walk(module, name, number, change):
    """Make a change right after the numbered call of a walk. Yield the list of calls."""
    walk, calls = getattr(module, name), []

    def walked(*observed):
        result = walk(*observed)
        calls.append(observed)
        if len(calls) == number:
            change()
        return result

    with patch.object(module, name, walked):
        yield calls


def running(control):
    """The same control file in the state of a running server."""
    raw = bytearray(control)
    struct.pack_into("<I", raw, 16, 6)
    struct.pack_into("<I", raw, 288, _crc32c(raw[:288]))
    return bytes(raw)


def allocated(live):
    return sum(path.lstat().st_blocks * 512 for path in live.rglob("*"))


@contextmanager
def residents(live, *names):
    """Set any named files aside, and remove what the case made in their place."""
    with tempfile.TemporaryDirectory() as aside:
        present = [(live / name, os.path.join(aside, str(i))) for i, name in enumerate(names) if (live / name).exists()]
        for path, saved in present:
            shutil.move(path, saved)
        try:
            yield
        finally:
            for name in names:
                (live / name).unlink(missing_ok=True)
            for path, saved in present:
                shutil.move(saved, path)


@contextmanager
def admitted(live):
    """Yield one lawful sparse segment at a time."""
    def cases():
        for label, size, written in (("hole before a page", 7 * PAGE, ((6 * PAGE, PAGE),)),
                                     ("hole between pages", 32 * PAGE, ((0, PAGE), (31 * PAGE, PAGE))),
                                     ("all hole", PAGE, ()), ("half a page", PAGE, ((4096, 4096),))):
            holed(live / SEGMENT, size, written)
            info = (live / SEGMENT).stat()
            assert info.st_blocks * 512 < info.st_size, label
            yield label
    with residents(live, SEGMENT):
        yield cases()


@contextmanager
def refused(live):
    """Yield one sparse file at a time that SP-3 does not admit, beside its own passing control."""
    status = "pg/pg_subtrans/"
    shapes = [(status + name, 2 * PAGE) for name in ("00000", "000a", "junk", "0001\n", "00_1")]
    shapes += [(status + "0001", 2 * PAGE + 512), (status + "0001", 2 * PAGE + 4096), (status + "0001", 33 * PAGE)]
    shapes += [(name, 2 * PAGE) for name in (
        "pg/pg_xact/0001", "pg/pg_commit_ts/0000", "pg/pg_multixact/offsets/0001", "pg/pg_serial/0000",
        "pg/pg_wal/0000000100000000000000FF", "pg/base/1/99999", "pg/global/99999", "log/local.log")]

    def cases():
        for name, size in shapes:
            with residents(live, name):
                holed(live / name, size)
                yield f"{name!r} {size}"
        shard = live / "objects/objects/aa"
        shard.mkdir(mode=0o700)
        try:
            with residents(live, "objects/objects/aa/" + "a" * 26):
                holed(shard / ("a" * 26), 2 * PAGE)
                yield "payload"
        finally:
            shard.rmdir()
        with residents(live, status + "0001", status + "0002"):
            holed(live / status / "0001", 2 * PAGE)
            os.link(live / status / "0001", live / status / "0002")
            yield "second link"
        with residents(live, status + "0001", "pg/pg_twophase/00000001"):
            holed(live / status / "0001", 2 * PAGE)
            (live / "pg/pg_twophase/00000001").write_bytes(b"prepared")
            yield "prepared transaction"
    yield cases()


def crash_and_recover(pg, bin_directory, *, commits=12000, account=None):
    """Commit past a checkpoint, kill the server, recover it and stop it cleanly."""
    account = account or pwd.getpwuid(os.geteuid()).pw_name

    def start():
        deadline = time.monotonic() + 30
        server = None
        while True:
            # A killed server's children outlive it for a moment, and a new server refuses beside them.
            if server is None or server.poll() is not None:
                with socket.socket() as chosen:
                    chosen.bind(("127.0.0.1", 0))
                    port = chosen.getsockname()[1]
                server = subprocess.Popen(
                    [str(bin_directory / "postgres"), "-D", str(pg), "-c", "listen_addresses=127.0.0.1",
                     "-c", f"port={port}", "-c", "unix_socket_directories=", "-c", "synchronous_commit=off",
                     "-c", "autovacuum=off", "-c", "hba_file=" + str(hba)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            try:
                return server, psycopg.connect(host="127.0.0.1", port=port, user=account, dbname="postgres",
                                               autocommit=True)
            except psycopg.OperationalError:
                if time.monotonic() > deadline:
                    kill(server)
                    raise
                time.sleep(0.05)

    def kill(server):
        try:
            os.killpg(server.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        server.wait(10)

    with tempfile.TemporaryDirectory() as aside:
        hba = Path(aside) / "hba"
        hba.write_text("host all all 127.0.0.1/32 trust\n")
        server, connection = start()
        try:
            connection.execute("CREATE TABLE burnt(i int)")
            connection.execute("CHECKPOINT")
            connection.execute("""CREATE PROCEDURE burn(n int) LANGUAGE plpgsql AS $$
                BEGIN FOR i IN 1..n LOOP INSERT INTO burnt VALUES (i); COMMIT; END LOOP; END $$""")
            connection.execute(f"CALL burn({commits})")
        finally:
            kill(server)
            connection.close()
        server, connection = start()
        try:
            connection.close()
            server.send_signal(signal.SIGINT)
            if server.wait(30) != 0:
                raise AssertionError("the recovered server did not stop cleanly")
        finally:
            kill(server)


@contextmanager
def recovered(live, bin_directory):
    """Give the live cluster a real crash and recovery, then put its files back under the same pg directory."""
    pg = live / "pg"
    with tempfile.TemporaryDirectory() as aside:
        saved = Path(aside) / "pg"
        shutil.copytree(pg, saved)
        try:
            crash_and_recover(pg, bin_directory)
            yield
        finally:
            for item in pg.iterdir():
                shutil.rmtree(item) if item.is_dir() else item.unlink()
            for item in saved.iterdir():
                shutil.move(item, pg / item.name)
