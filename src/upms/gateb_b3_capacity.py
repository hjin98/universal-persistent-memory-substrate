"""Fixture mechanisms for the proposed Gate B PostgreSQL capacity pins."""

import os
from pathlib import Path
import re
import stat
import threading
import time
from concurrent.futures import Future

import psycopg

from .gateb_b0d_launch import Pin, ScratchMismatch, check_scratch_pin
from .gateb_b0d_lock import Held
from .gateb_b3_workload import ANCHOR_DATA, ANCHOR_SCOPE

MIB = 1024 * 1024
ORDINARY_DUMP_CEILING = 192 * MIB
ANCHOR_SLICE = 8 * MIB
CHECKPOINT_SECONDS = 30
ANCHOR_ADMITTED_WAL = (288 * MIB, 384)
ANCHOR_STOP_WAL = (384 * MIB, 512)
VERIFIER_WAL_TERMS = (128 * MIB, 256 * MIB, 64 * MIB, 64 * MIB)
VERIFIER_WAL_LIMIT = (512 * MIB, 2048)
_FD_EXIT_GRACE = 1.0
_FD_EXIT_POLL = 0.01
_DIR = os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY | os.O_CLOEXEC


def stopped_control(raw, purpose):
    fields = {}
    try:
        lines = raw.decode("ascii").splitlines()
    except UnicodeDecodeError as error:
        raise Held("b3_postgres_stopped_state_unproved") from error
    for line in lines:
        name, separator, value = line.partition(":")
        if not separator or name in fields:
            raise Held("b3_postgres_stopped_state_unproved")
        fields[name] = value.strip()
    if (fields.get("Database cluster state") != "shut down"
            or fields.get("Database block size") != "8192"
            or fields.get("Bytes per WAL segment") != str(16 * MIB)):
        raise Held("b3_postgres_stopped_state_unproved")
    if fields.get("Data page checksum version") != ("1" if purpose == "source" else "0"):
        raise Held("b3_postgres_checksums_unproved")
    identifier = fields.get("Database system identifier", "")
    if (not identifier.isascii() or not identifier.isdecimal() or len(identifier) > 20
            or not 0 < int(identifier) < 1 << 64):
        raise Held("b3_postgres_stopped_state_unproved")
    return identifier


def cancel_query(conn, endpoint, pid):
    try:
        endpoint.check_peer(pid)
        conn.cancel_safe(timeout=2)
    except (Held, OSError, psycopg.Error):
        # The original hold and the armed statement timeout remain in force.
        pass


def _unlinked_wal(postmaster, wal_path):
    if type(postmaster) is not int or postmaster <= 0:
        raise Held("b3_anchor_wal_inventory_unproved")
    proc = Path("/proc")
    # PostgreSQL's postmaster forks its backends and auxiliary processes
    # directly. Start with the supervisor's PID for this cluster.
    children = (proc / str(postmaster) / "task" / str(postmaster) / "children").read_text().split()
    wal_dirs = {wal_path, wal_path / "archive_status", wal_path / "summaries"}
    for pid in (str(postmaster), *children):
        directory = None
        deadline = None
        while directory is None:
            try:
                directory = os.open(proc / pid / "fd", _DIR)
            except PermissionError:
                # Linux can revoke access while an exited child awaits collection.
                now = time.monotonic()
                if deadline is None:
                    deadline = now + _FD_EXIT_GRACE
                if now >= deadline:
                    raise
                time.sleep(min(_FD_EXIT_POLL, deadline - now))
            except (FileNotFoundError, ProcessLookupError):
                try:
                    os.kill(int(pid), 0)
                except ProcessLookupError:
                    break
                raise
        if directory is None:
            continue
        try:
            try:
                names = os.listdir(directory)
            except ProcessLookupError:
                continue
            except FileNotFoundError:
                try:
                    os.kill(int(pid), 0)
                except ProcessLookupError:
                    continue
                raise
            for name in names:
                try:
                    fd = os.open(name, os.O_PATH | os.O_CLOEXEC, dir_fd=directory)
                except (FileNotFoundError, ProcessLookupError):
                    # The descriptor closed or its process exited.
                    continue
                try:
                    info = os.fstat(fd)
                    if stat.S_ISREG(info.st_mode) and info.st_nlink == 0:
                        path = os.readlink(f"/proc/self/fd/{fd}")
                        if Path(path.removesuffix(" (deleted)")).parent in wal_dirs:
                            yield info
                finally:
                    os.close(fd)
        finally:
            os.close(directory)


class AnchorPace:
    """Gate the next pipe write on a completed and measured anchor checkpoint."""

    def __init__(self, conn, endpoint, *, slice_bytes=ANCHOR_SLICE, trigger=64 * MIB,
                 seconds=CHECKPOINT_SECONDS, postmaster_pid=None):
        self.conn, self.endpoint = conn, endpoint
        self.postmaster_pid = postmaster_pid
        self.slice_bytes, self.trigger, self.seconds = slice_bytes, trigger, seconds
        self.remaining = slice_bytes
        self.sample_remaining = MIB
        self.pending = None
        self.peak = 0
        self.peak_inodes = 0
        self.stop_tail = False
        self.pauses = 0

    def __enter__(self):
        try:
            self.conn.execute("SELECT pg_catalog.set_config('statement_timeout', %s, false)",
                              (f"{int(self.seconds * 1000)}ms",))
            if self.conn.execute(
                "SELECT rolsuper OR pg_catalog.pg_has_role(current_user, 'pg_checkpoint', 'USAGE')"
                " FROM pg_catalog.pg_roles WHERE rolname = current_user"
            ).fetchone() != (True,):
                raise Held("b3_anchor_checkpoint_privilege_unproved")
            self.boundary()
        except psycopg.Error as error:
            raise Held("b3_anchor_checkpoint_unproved") from error
        except BaseException:
            # A failed __enter__ has no matching __exit__.
            self._join_checkpoint()
            raise
        return self

    def __exit__(self, *_):
        self._join_checkpoint()

    def _join_checkpoint(self):
        if self.pending is None:
            return
        try:
            if not self.pending.done():
                cancel_query(self.conn, self.endpoint, self.postmaster_pid)
        finally:
            self.worker.join()

    def _sample(self, required=(), *, stopped=False):
        charged = {}

        def count(info):
            if info.st_dev != device:
                raise Held("b3_anchor_wal_inventory_unproved")
            key = info.st_dev, info.st_ino
            charged[key] = max(charged.get(key, 0), info.st_blocks * 512)

        try:
            parent = self.endpoint.scope_pin(ANCHOR_SCOPE)
            anchor = Pin.from_parent(parent, ANCHOR_DATA)
            try:
                check_scratch_pin((*ANCHOR_SCOPE, ANCHOR_DATA), anchor, parent)
                device = os.fstat(anchor.fd).st_dev
                mount = anchor.fixture.mount_id(anchor.fd)
                wal = os.open("pg_wal", _DIR, dir_fd=anchor.fd)
                try:
                    if anchor.fixture.mount_id(wal) != mount:
                        raise Held("b3_anchor_wal_inventory_unproved")
                    count(os.fstat(wal))
                    segments = set()
                    for name in os.listdir(wal):
                        info = os.stat(name, dir_fd=wal, follow_symlinks=False)
                        if stat.S_ISREG(info.st_mode):
                            count(info)
                            if re.fullmatch(r"[0-9A-F]{24}", name) and info.st_size == 16 * MIB:
                                segments.add(name)
                        elif name in {"archive_status", "summaries"} and stat.S_ISDIR(info.st_mode):
                            directory = os.open(name, _DIR, dir_fd=wal)
                            try:
                                opened = os.fstat(directory)
                                if (not os.path.samestat(info, opened)
                                        or anchor.fixture.mount_id(directory) != mount):
                                    raise Held("b3_anchor_wal_inventory_unproved")
                                count(opened)
                                for entry in os.listdir(directory):
                                    leaf = os.stat(entry, dir_fd=directory, follow_symlinks=False)
                                    if not stat.S_ISREG(leaf.st_mode):
                                        raise Held("b3_anchor_wal_inventory_unproved")
                                    count(leaf)
                            finally:
                                os.close(directory)
                        else:
                            raise Held("b3_anchor_wal_inventory_unproved")
                    if not set(required) <= segments:
                        raise Held("b3_anchor_wal_inventory_unproved")
                    if not stopped:
                        for info in _unlinked_wal(self.postmaster_pid, anchor.path / "pg_wal"):
                            count(info)
                finally:
                    os.close(wal)
            finally:
                anchor.close()
        except ScratchMismatch as error:
            raise ScratchMismatch("b3_anchor_wal_inventory_unproved", error.scratch_scope) from error
        except (OSError, ValueError) as error:
            raise Held("b3_anchor_wal_inventory_unproved") from error
        self.check_wal_charge(sum(charged.values()), len(charged))

    def check_wal_charge(self, allocated, inodes):
        self.peak = max(self.peak, allocated)
        self.peak_inodes = max(self.peak_inodes, inodes)
        block_limit, inode_limit = ANCHOR_STOP_WAL if self.stop_tail else ANCHOR_ADMITTED_WAL
        if allocated > block_limit or inodes > inode_limit:
            if self.stop_tail:
                raise Held("b3_anchor_wal_stop_exceeded")
            self.stop_tail = True
            raise Held("b3_anchor_wal_peak_exceeded")

    def begin_stop(self):
        self.stop_tail = True

    def stop_boundary(self):
        self.begin_stop()
        self._join_checkpoint()
        self._sample()

    def stopped_boundary(self):
        self._sample(stopped=True)

    def quota_wal_line(self):
        if self.peak > ANCHOR_STOP_WAL[0] or self.peak_inodes > ANCHOR_STOP_WAL[1]:
            return 107
        return None

    def _positions(self):
        redo, inserted, checkpoint = self.conn.execute(
            "SELECT redo_lsn - '0/0'::pg_lsn, pg_catalog.pg_current_wal_insert_lsn() - '0/0'::pg_lsn,"
            " checkpoint_lsn - '0/0'::pg_lsn FROM pg_catalog.pg_control_checkpoint()"
        ).fetchone()
        if not 0 < redo <= checkpoint <= inserted:
            raise Held("b3_anchor_checkpoint_unproved")
        return redo, inserted, checkpoint

    def _checkpoint(self):
        self._sample()
        _, _, before = self._positions()
        self.conn.execute("CHECKPOINT")
        redo, _, after = self._positions()
        if after <= before:
            raise Held("b3_anchor_checkpoint_unproved")
        names = self.conn.execute(
            "SELECT pg_catalog.pg_walfile_name(redo_lsn + 1),"
            " pg_catalog.pg_walfile_name(pg_catalog.pg_current_wal_insert_lsn())"
            " FROM pg_catalog.pg_control_checkpoint()"
        ).fetchone()
        self._sample(names)
        return redo

    def _pause(self):
        self.pending = Future()
        self.deadline = time.monotonic() + self.seconds

        def checkpoint():
            try:
                redo = self._checkpoint()
            except Exception as error:
                self.pending.set_exception(error)
            else:
                self.pending.set_result(redo)

        self.worker = threading.Thread(target=checkpoint)
        self.worker.start()

    def boundary(self):
        self._pause()
        self.worker.join(self.seconds)
        if not self.resume():
            raise Held("b3_anchor_checkpoint_timeout")

    def delivered(self, count):
        self.remaining -= count
        self.sample_remaining -= count
        if self.remaining and self.sample_remaining > 0:
            return False
        self.sample_remaining = MIB
        try:
            self._sample()
            redo, inserted, _ = self._positions()
        except (OSError, psycopg.Error) as error:
            raise Held("b3_anchor_checkpoint_unproved") from error
        # Never grant extra runway because an automatic checkpoint advanced
        # the observable redo position while the supervisor was feeding input.
        if self.remaining and inserted - min(self.redo, redo) < self.trigger:
            return False
        self._pause()
        return True

    def resume(self):
        if time.monotonic() > self.deadline:
            raise Held("b3_anchor_checkpoint_timeout")
        if not self.pending.done():
            return False
        self.worker.join()
        try:
            self.redo = self.pending.result()
        except Held:
            raise
        except Exception as error:
            raise Held("b3_anchor_checkpoint_unproved") from error
        self.pending = None
        self.remaining = self.slice_bytes
        self.sample_remaining = MIB
        self.pauses += 1
        return True


def check_verifier_wal(terms, allocated, inodes):
    """Compare a fixture charge with its independently bounded structural terms."""
    byte_limit, inode_limit = VERIFIER_WAL_LIMIT
    if (len(terms) != len(VERIFIER_WAL_TERMS)
            or any(not 0 <= blocks <= ceiling or count < 0
                   for (blocks, count), ceiling in zip(terms, VERIFIER_WAL_TERMS))):
        raise Held("b3_verifier_wal_term_exceeded")
    envelope_bytes = sum(blocks for blocks, _ in terms)
    envelope_inodes = sum(count for _, count in terms)
    if (not 0 <= allocated <= envelope_bytes <= byte_limit
            or not 0 <= inodes <= envelope_inodes <= inode_limit):
        raise Held("b3_verifier_wal_envelope_exceeded")
