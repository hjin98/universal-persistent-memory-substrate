"""Size switches and phase records of the cases that a text asks for at a large size (F-W22-02).

``size`` reads one environment variable. The default is the suite's small size; the printed line says
whether the run is the full one. ``Phases`` prints, after each named part of such a case, its wall time,
the peak memory of this process with the test's PostgreSQL server, and the disk its files take. Memory is
the kernel's proportional share (PSS), so pages that server processes share count once. Phase records are
measurements, not assertions."""
from __future__ import annotations

import os
import threading
import time
from contextlib import contextmanager


def size(name, default, full):
    value = int(os.environ.get(name, default))
    if not 0 <= value <= full:
        raise ValueError(f"{name} must be between 0 and {full}")
    print(f"\n{name}={value}: {'the FULL size' if value == full else f'NOT the full size ({full})'}", flush=True)
    return value


def f_env_part(name, default):
    """How many F-ENV records a case takes, and from which ordinal on. F-ENV holds 10,000 records of 512
    bytes and then 90,000 of 119 KB, so a prefix alone says nothing about the large ones."""
    first = int(os.environ.get("UPMS_F_ENV_FIRST", 0))
    limit = size(name, default, 100_000)
    if first:
        print(f"UPMS_F_ENV_FIRST={first}: a part of F-ENV, NOT the full size", flush=True)
    return {"limit": limit, "first": first}


def _processes(roots):
    """These processes and all their descendants."""
    children = {}
    for name in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open(f"/proc/{name}/stat") as stat:
                parent = int(stat.read().rpartition(")")[2].split()[1])
        except (OSError, IndexError):
            continue
        children.setdefault(parent, []).append(int(name))
    found, waiting = set(), list(roots)
    while waiting:
        pid = waiting.pop()
        if pid not in found:
            found.add(pid)
            waiting.extend(children.get(pid, ()))
    return found


def memory(roots):
    total = 0
    for pid in _processes(roots):
        try:
            with open(f"/proc/{pid}/smaps_rollup") as rollup:
                total += next(int(line.split()[1]) for line in rollup if line.startswith("Pss:")) << 10
        except (OSError, StopIteration):
            continue
    return total


def disk(paths):
    total = 0
    for path in paths:
        for folder, _, names in os.walk(path):
            for name in names:
                try:
                    total += os.lstat(os.path.join(folder, name)).st_blocks * 512
                except OSError:
                    continue
    return total


class Phases:
    """``paths`` hold the case's files: its database cluster and its data directory."""

    def __init__(self, label, cluster, *paths):
        self.label, self.cluster = label, cluster
        self.paths = (cluster.root, *paths)
        self.began = time.monotonic()

    def _roots(self):
        with open(os.path.join(self.cluster.data, "postmaster.pid")) as f:
            return os.getpid(), int(f.readline())

    @contextmanager
    def __call__(self, name, **facts):
        peak, stop = [memory(self._roots())], threading.Event()

        def sample():
            while not stop.wait(1):
                peak[0] = max(peak[0], memory(self._roots()))

        thread = threading.Thread(target=sample, daemon=True)
        thread.start()
        cpu, started = time.process_time(), time.monotonic()
        try:
            yield facts
        finally:
            wall, cpu = time.monotonic() - started, time.process_time() - cpu
            stop.set()
            thread.join()
            more = "".join(f" {key}={value}" for key, value in facts.items())
            print(f"{self.label} phase {name}: {wall:.2f} s wall, {cpu:.2f} s cpu here,"
                  f" peak {max(peak[0], memory(self._roots())) / 2**20:.0f} MiB,"
                  f" disk {disk(self.paths) / 2**20:.0f} MiB, at {time.monotonic() - self.began:.0f} s{more}",
                  flush=True)
