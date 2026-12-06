"""Decrypted A bodies, owned by the serving process and tied to their unwrap."""
from collections import OrderedDict
from dataclasses import dataclass
import threading
import time

from .crypto import KeyCache
from .errors import UpmsError

DEFAULT_BYTES = 4 << 30


@dataclass(repr=False)
class Copy:
    scope: str
    stamp: tuple
    unwrapped_at: float
    size: int
    rows: tuple
    valid: bool = True

    def check(self, clock):
        if not self.valid or clock() >= KeyCache.expires_at(self.unwrapped_at):
            raise UpmsError("payload_unavailable", reason="key")


class SegmentCache:
    def __init__(self, clock, limit=DEFAULT_BYTES):
        self.clock, self.limit = clock, limit
        self._lock = threading.Lock()
        self._entries = OrderedDict()
        self._bytes = 0
        self._expiry = None
        self._epochs = {}
        self._closed = False

    def get(self, identity, stamp, epoch, scope):
        with self._lock:
            self._prune()
            entry = self._entries.get(identity)
            if entry is not None and entry.stamp == stamp and epoch >= self._epochs.get(scope, 0):
                self._entries.move_to_end(identity)
                return entry
            return None

    def put(self, identity, entry, epoch):
        with self._lock:
            self._prune()
            entry.check(self.clock)
            if self._closed or epoch < self._epochs.get(entry.scope, 0):
                raise UpmsError("payload_unavailable", reason="key")
            if entry.size > self.limit or not self.limit:
                return
            self._remove(identity)
            while self._bytes + entry.size > self.limit:
                self._remove(next(iter(self._entries)))
            self._entries[identity] = entry
            self._bytes += entry.size
            if self._expiry is None:
                self._schedule()

    def _remove(self, identity, *, invalidate=False):
        old = self._entries.pop(identity, None)
        if old is not None:
            self._bytes -= old.size
            if invalidate:
                old.valid = False

    def _prune(self):
        now = self.clock()
        for identity, entry in list(self._entries.items()):
            if now >= KeyCache.expires_at(entry.unwrapped_at):
                self._remove(identity, invalidate=True)

    def _schedule(self):
        if not self._entries or self.clock is not time.monotonic:
            return
        deadline = min(KeyCache.expires_at(entry.unwrapped_at) for entry in self._entries.values())
        self._expiry = threading.Timer(max(0, deadline - self.clock()), self._expire)
        self._expiry.daemon = True
        self._expiry.start()

    def _expire(self):
        with self._lock:
            self._expiry = None
            self._prune()
            self._schedule()

    def barrier(self, scope, epoch, segments=None):
        with self._lock:
            self._epochs[scope] = max(epoch, self._epochs.get(scope, 0))
            for identity, entry in list(self._entries.items()):
                if entry.scope == scope and (segments is None or identity in segments):
                    self._remove(identity, invalidate=True)

    def reconcile(self, scope, tentative, committed):
        with self._lock:
            if self._epochs.get(scope) == tentative:
                self._epochs[scope] = committed

    def current(self, scope, epoch):
        return not self._closed and epoch >= self._epochs.get(scope, 0)

    def close(self):
        with self._lock:
            self._closed = True
            if self._expiry is not None:
                self._expiry.cancel()
                self._expiry = None
            for identity in list(self._entries):
                self._remove(identity, invalidate=True)
