"""Admission for nonessential work in the instance's data directory (D4 §16)."""
from __future__ import annotations

from collections import deque
from contextlib import contextmanager
import threading
import time

from . import archive
from .errors import UpmsError


DISK_INTERVAL = 1
DISK_MAX_AGE = 3 * DISK_INTERVAL


class Disk:
    """Cache allocation usage and charge known admissions between samples."""

    def __init__(self, data_dir, allocation_bytes, *, clock=time.monotonic):
        self.admission = archive.Admission(data_dir, allocation_bytes)
        self.lock = threading.Lock()
        self.clock = clock
        self.sample = None
        self.walk_seconds = None
        self.in_flight = self.completed = 0
        self.volume_in_flight = 0

    def refresh(self):
        started = self.clock()
        with self.lock:
            completed = self.completed
        # Writes still active at the start of the walk may fall behind its
        # cursor. Only retire charges that were complete before that point.
        try:
            size = archive.tree_size(self.admission.data_dir)
        except OSError:
            size = None
        finished = self.clock()
        with self.lock:
            self.sample = None if size is None else (finished, size, completed)
            self.walk_seconds = round(finished - started, 3)

    @contextmanager
    def monitoring(self):
        """Sample for a standalone snapshot writer without the daemon monitor."""
        stop = threading.Event()

        def refresh_until_done():
            while not stop.wait(DISK_INTERVAL):
                self.refresh()

        self.refresh()
        thread = threading.Thread(target=refresh_until_done, daemon=True)
        thread.start()
        try:
            yield
        finally:
            stop.set()

    def require_startup(self):
        with self.lock:
            try:
                size = self._measured_size()
                free = self.admission.free_bytes()
            except OSError:
                raise UpmsError("disk_reserve", reason="measurement_unavailable") from None
            allocation = self.admission.allocation_bytes
            if free < max(0, allocation - size) + archive.reserve_for(allocation):
                raise UpmsError("disk_reserve", reason="startup_margin")

    def _measured_size(self):
        if self.sample is None or self.clock() - self.sample[0] > DISK_MAX_AGE:
            raise OSError("allocation measurement unavailable")
        _, size, completed = self.sample
        return size + self.in_flight + self.completed - completed

    def status(self):
        with self.lock:
            return {**self._status(), "walk_seconds": self.walk_seconds}

    def _status(self):
        try:
            size = self._measured_size()
            allocation = self.admission.allocation_bytes
            headroom = min(self.admission.volume_headroom() - self.volume_in_flight,
                           allocation - size - archive.reserve_for(allocation))
        except OSError:
            return {"state": "disk_reserve", "headroom_bytes": None, "reason": "measurement_unavailable"}
        return {"state": "disk_reserve" if headroom <= 0 else "available", "headroom_bytes": headroom}

    def require(self, need=1):
        with self.lock:
            self._require(need)

    def _require(self, need):
        status = self._status()
        room = status["headroom_bytes"]
        if room is None or room < need:
            fields = {"reason": status["reason"]} if "reason" in status else {}
            raise UpmsError("disk_reserve", **fields)

    @contextmanager
    def staging(self, need, *, inside=True):
        written = need

        def account(actual):
            nonlocal written
            written = actual

        with self.lock:
            self._require(need)
            self.volume_in_flight += need
            if inside:
                self.in_flight += need
        try:
            yield account
        finally:
            with self.lock:
                self.volume_in_flight -= need
                if inside:
                    self.in_flight -= need
                    self.completed += written


class Processing:
    """The daemon admits one ordinary index job and one oldest-first sweep.

    Captures run inline and do not wait on either worker. The ordinary lane
    defers at dispatch while capture is active. Purge's scope gate precedes
    both lanes in IndexJobs.begin.
    """

    WINDOW_SECONDS = 600
    RETRY_SECONDS = 0.5
    PHASES = ("sweep", "ordinary", "idle", "purge_refused", "lock_wait")

    def __init__(self, *, clock=time.monotonic):
        self.clock = clock
        self.started = clock()
        self.active = {lane: ("idle", self.started) for lane in ("ordinary", "sweep")}
        self.history = {lane: deque() for lane in self.active}
        self.lock = threading.Lock()
        self.captures = 0
        self.lanes = set()
        self.age_seconds = 0.0
        self.index_seconds = 0.0

    @contextmanager
    def capture(self):
        with self.lock:
            self.captures += 1
        try:
            yield
        finally:
            with self.lock:
                self.captures -= 1

    def enter(self, lane, *, phase=None):
        with self.lock:
            if lane in self.lanes or (lane == "ordinary" and self.captures):
                raise UpmsError("processing_deferred", reason="capture_priority" if self.captures
                                and lane == "ordinary" else "worker_saturated")
            self.lanes.add(lane)
            self._transition(lane, phase or lane)

    def leave(self, lane, elapsed, *, next_phase="idle"):
        with self.lock:
            self.lanes.remove(lane)
            self._transition(lane, next_phase)
            self.index_seconds += elapsed
            if lane == "sweep":
                self.age_seconds += elapsed

    def transition(self, lane, phase):
        with self.lock:
            if lane in self.lanes:
                self._transition(lane, phase)

    def idle_if_unassigned(self, lane):
        with self.lock:
            if lane not in self.lanes:
                self._transition(lane, "idle")

    def expire_refusals(self):
        with self.lock:
            now = self.clock()
            for lane, (phase, since) in self.active.items():
                expires = since + self.RETRY_SECONDS
                if lane not in self.lanes and phase in ("purge_refused", "lock_wait") and now >= expires:
                    self._transition(lane, "idle", at=expires)

    def _transition(self, lane, phase, *, at=None):
        now = self.clock() if at is None else at
        previous, start = self.active[lane]
        if phase != previous:
            history = self.history[lane]
            if now > start:
                history.append((previous, start, now))
            self.active[lane] = phase, now
            cutoff = now - 2 * self.WINDOW_SECONDS
            while history and history[0][2] <= cutoff:
                history.popleft()

    def window(self, *, end=None):
        """A rolling ten-minute record, including open intervals on both lanes."""
        with self.lock:
            now = self.clock()
            end = now if end is None else end
            if not max(self.started, now - self.WINDOW_SECONDS) <= end <= now:
                raise ValueError("end outside retained processing history")
            start = max(self.started, end - self.WINDOW_SECONDS)
            lanes = {}
            for lane, history in self.history.items():
                seconds = dict.fromkeys(self.PHASES, 0.0)
                phase, since = self.active[lane]
                for category, left, right in (*history, (phase, since, now)):
                    seconds[category] += max(0.0, min(end, right) - max(start, left))
                lanes[lane] = seconds
            return {"start": start, "end": end, "lanes": lanes,
                    **{phase: sum(v[phase] for v in lanes.values()) for phase in self.PHASES}}

    def status(self):
        with self.lock:
            return {"capture_in_flight": self.captures, "index_in_flight": len(self.lanes),
                    "index_worker_seconds": round(self.index_seconds, 3),
                    "sweep_worker_seconds": round(self.age_seconds, 3)}
