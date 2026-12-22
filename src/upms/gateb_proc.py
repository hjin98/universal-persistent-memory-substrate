"""Shared procfs observation and last-use references."""

import ctypes
from dataclasses import dataclass
import os
import stat
import struct

from .gateb_b0d_lock import Held, identity


@dataclass(frozen=True)
class Reference:
    """One reference in the complete sample supplied by the observation owner."""

    pid: int
    kind: str
    fd: int | None = None


class ProcView:
    """Read procfs links through the kernel. Unknown or changing samples hold."""

    def __init__(self, fixture, *, service_uid, devices, cgroup_root=None, actor="O",
                 match_root=False):
        self.fixture = fixture
        self.root = fixture.root / "proc"
        self.cgroup_root = cgroup_root if cgroup_root is not None else fixture.root
        self.service_uid = service_uid
        self.actor = actor
        self.match_root = match_root
        self.devices = frozenset(devices)
        if ((not self.devices and not match_root) or actor not in {"O", "S"}
                or (match_root and actor != "O")):
            raise Held("b0d_last_use_unproved")

    def _read(self, path, limit=1024 * 1024):
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise Held("b0d_last_use_unproved")
            data = stream.read(limit + 1)
        if len(data) > limit:
            raise Held("b0d_last_use_unproved")
        return data

    def _ids(self, path, *, descriptors=False):
        if path.name == "fd" and path.parent.parent.parent.name == str(os.getpid()):
            names = self._own_fds(path)
        else:
            names = os.listdir(path)
        result = frozenset(int(name) for name in names if name.isascii() and name.isdecimal())
        if descriptors and len(result) != len(names):
            raise Held("b0d_last_use_unproved")
        return result

    @staticmethod
    def _own_fds(path):
        # listdir opens and reports its own transient descriptor. Read through
        # one known descriptor and exclude exactly that observation handle.
        libc = ctypes.CDLL(None, use_errno=True)
        read = libc.getdents64
        read.argtypes = (ctypes.c_int, ctypes.c_void_p, ctypes.c_size_t)
        read.restype = ctypes.c_ssize_t
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        try:
            buffer = ctypes.create_string_buffer(8192)
            names = []
            while (count := read(fd, buffer, len(buffer))) > 0:
                data = buffer.raw[:count]
                offset = 0
                while offset < count:
                    length = struct.unpack_from("=H", data, offset + 16)[0]
                    if length < 20 or offset + length > count:
                        raise Held("b0d_last_use_unproved")
                    name, end, _ = data[offset + 19:offset + length].partition(b"\0")
                    if not end:
                        raise Held("b0d_last_use_unproved")
                    if name not in {b".", b"..", str(fd).encode()}:
                        names.append(name.decode("ascii"))
                    offset += length
            if count < 0:
                error = ctypes.get_errno()
                raise OSError(error, os.strerror(error))
            return names
        finally:
            os.close(fd)

    def _start(self, task, tid):
        before, _, after = self._read(task / "stat", 8192).rpartition(b") ")
        fields = after.split()
        if before.split(b" (", 1)[0] != str(tid).encode() or len(fields) < 20:
            raise Held("b0d_last_use_unproved")
        return int(fields[19])

    def _identity(self, path):
        # procfs magic links refer to objects, which need not have pathnames.
        return identity(path.stat())

    def _root_identity(self, path):
        fd = os.open(path, os.O_PATH | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            return identity(os.fstat(fd)), self.fixture.mount_id(fd)
        finally:
            os.close(fd)

    def child_matches(self, child, cwd, pins, executable, group):
        process = self.root / str(child)
        try:
            start = self._start(process, child)
            group.check()
            for pin in pins.values():
                pin.check()
            group_name = group.path.relative_to(self.cgroup_root).as_posix()
            return (self._read(process / "cgroup", 4096) == f"0::/{group_name}\n".encode()
                    and self._identity(process / "cwd") == identity(os.fstat(cwd.fd))
                    and self._identity(process / "exe") == executable
                    and self._start(process, child) == start)
        except (OSError, RuntimeError, ValueError):
            return False

    def _uids(self, task):
        uids = [line.split()[1:] for line in self._read(task / "status").splitlines()
                if line.startswith(b"Uid:")]
        if len(uids) != 1 or len(uids[0]) != 4:
            raise Held("b0d_last_use_unproved")
        return tuple(map(int, uids[0]))

    def _task_refs(self, task, tid):
        start = self._start(task, tid)
        uids = self._uids(task)
        found = set()
        in_scope = self.service_uid in uids or task.parent.parent.name == str(os.getpid())
        try:
            if in_scope:
                self._observe_refs(task, tid, found)
            after_start, after_uids = self._start(task, tid), self._uids(task)
            if (in_scope or self.service_uid in after_uids) and (after_start != start or after_uids != uids):
                raise Held("b0d_last_use_unproved")
        except (FileNotFoundError, ProcessLookupError) as error:
            if in_scope or task.exists():
                raise Held("b0d_last_use_unproved") from error
        return tid, start, uids, found, in_scope

    def _observe_refs(self, task, tid, found):
        if self.actor == "S" and task.parent.parent.name != str(os.getpid()):
            raise Held("b0d_last_use_unproved")
        mount_ns = self._identity(task / "ns/mnt")
        if mount_ns != self._identity(self.root / "self/ns/mnt"):
            raise Held("b0d_last_use_unproved")
        if self.match_root and self._root_identity(task / "root") != self._root_identity(self.root / "self/root"):
            raise Held("b0d_last_use_unproved")
        if not self.devices:
            return
        for kind in ("cwd", "root", "exe"):
            if self._identity(task / kind)[0] in self.devices:
                found.add(Reference(tid, kind))
        fds = self._ids(task / "fd", descriptors=True)
        for fd in fds:
            if self._identity(task / "fd" / str(fd))[0] in self.devices:
                found.add(Reference(tid, "fd", fd))
        if fds != self._ids(task / "fd", descriptors=True):
            raise Held("b0d_last_use_unproved")
        for line in self._read(task / "maps").splitlines():
            fields = line.split(None, 5)
            if len(fields) < 5:
                raise Held("b0d_last_use_unproved")
            major, minor = (int(value, 16) for value in fields[3].split(b":"))
            if os.makedev(major, minor) in self.devices:
                found.add(Reference(tid, "map"))

    def _scan(self):
        pids = self._ids(self.root)
        if os.getpid() not in pids:
            raise Held("b0d_last_use_unproved")
        sample = []
        for pid in sorted(pids):
            tasks = self.root / str(pid) / "task"
            try:
                tids = self._ids(tasks, descriptors=True)
            except (FileNotFoundError, ProcessLookupError):
                if pid == os.getpid() or tasks.parent.exists():
                    raise
                continue
            if pid not in tids and tasks.parent.exists():
                raise Held("b0d_last_use_unproved")
            for tid in sorted(tids):
                task = tasks / str(tid)
                try:
                    sample.append(self._task_refs(task, tid))
                except (FileNotFoundError, ProcessLookupError):
                    if pid == os.getpid() or task.exists():
                        raise
        if not any(task[0] == os.getpid() for task in sample):
            raise Held("b0d_last_use_unproved")
        return sample

    def references(self, _cleanup_fds):
        """Return references for the frozen guard to check against its exact exceptions."""
        try:
            first = self._scan()
            second = self._scan()
            scoped = [task for task in first if task[4]]
            if [task for task in second if task[4]] != scoped:
                raise Held("b0d_last_use_unproved")
            refs = set().union(*(task[3] for task in scoped))
            return tuple(sorted(refs, key=lambda ref: (ref.pid, ref.kind, ref.fd or -1)))
        except (OSError, RuntimeError, ValueError) as error:
            raise Held("b0d_last_use_unproved") from error
