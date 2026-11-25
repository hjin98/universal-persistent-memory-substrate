"""Admission for nonessential work in the instance's data directory (D4 §16)."""
from __future__ import annotations

from contextlib import contextmanager
import threading

from . import archive
from .errors import UpmsError


class Disk:
    """Serialize the daemon's local capture staging checks with their writes.

    PostgreSQL, purge and external writers can grow independently. An observation
    bounds admission at its sampling point, and is not a filesystem reservation.
    """

    def __init__(self, data_dir, allocation_bytes):
        self.admission = archive.Admission(data_dir, allocation_bytes)
        self.lock = threading.Lock()

    def status(self):
        try:
            headroom = self.admission.headroom()
        except OSError:
            return {"state": "disk_reserve", "headroom_bytes": None, "reason": "measurement_unavailable"}
        return {"state": "disk_reserve" if headroom <= 0 else "available", "headroom_bytes": headroom}

    def require(self, need=1):
        status = self.status()
        room = status["headroom_bytes"]
        if room is None or room < need:
            fields = {"reason": status["reason"]} if "reason" in status else {}
            raise UpmsError("disk_reserve", **fields)

    @contextmanager
    def staging(self, need):
        with self.lock:
            self.require(need)
            yield


class Processing:
    """The daemon admits one ordinary index job and one oldest-first sweep.

    Captures run inline and do not wait on either worker. The ordinary lane
    defers at dispatch while capture is active. Purge's scope gate precedes
    both lanes in IndexJobs.begin.
    """

    def __init__(self):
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

    def enter(self, lane):
        with self.lock:
            if lane in self.lanes or (lane == "ordinary" and self.captures):
                raise UpmsError("processing_deferred", reason="capture_priority" if self.captures
                                and lane == "ordinary" else "worker_saturated")
            self.lanes.add(lane)

    def leave(self, lane, elapsed):
        with self.lock:
            self.lanes.remove(lane)
            self.index_seconds += elapsed
            if lane == "sweep":
                self.age_seconds += elapsed

    def status(self):
        with self.lock:
            return {"capture_in_flight": self.captures, "index_in_flight": len(self.lanes),
                    "index_worker_seconds": round(self.index_seconds, 3),
                    "sweep_worker_seconds": round(self.age_seconds, 3)}
