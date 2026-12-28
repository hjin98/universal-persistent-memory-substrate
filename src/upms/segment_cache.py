"""Decrypted A bodies, owned by the serving process and tied to their unwrap."""
from collections import OrderedDict
from dataclasses import dataclass
import threading

from .crypto import EXPIRY_SECONDS, KeyCache
from .errors import UpmsError
from .process import elapsed

DEFAULT_BYTES = 4 << 30
REFRESH_LEAD_SECONDS = 20        # before a search asks for a copy anew itself (``crypto.SHORT_SECONDS``)
REFRESH_RECENT_SECONDS = 600


@dataclass(repr=False)
class Copy:
    scope: str
    stamp: tuple
    unwrapped_at: float
    size: int
    rows: tuple
    valid: bool = True
    last_used: float | None = None

    def ended(self, clock):
        return clock() >= KeyCache.expires_at(self.unwrapped_at)

    def check(self, clock):
        if not self.valid or self.ended(clock):
            raise UpmsError("payload_unavailable", reason="key")


class SegmentCache:
    def __init__(self, clock, limit=DEFAULT_BYTES):
        self.clock, self.limit = clock, limit
        self._lock = threading.Lock()
        self._entries = OrderedDict()
        self._bytes = 0
        self._expiry = None
        self._expiry_deadline = None
        self._epochs = {}
        self._closed = False

    def get(self, identity, stamp, epoch, scope):
        with self._lock:
            self._prune()
            entry = self._entries.get(identity)
            if entry is not None and entry.stamp == stamp and epoch >= self._epochs.get(scope, 0):
                entry.last_used = self.clock()
                self._entries.move_to_end(identity)
                return entry
            return None

    def put(self, identity, entry, epoch, *, replaces=None):
        with self._lock:
            self._prune()
            entry.check(self.clock)
            if self._closed or epoch < self._epochs.get(entry.scope, 0):
                raise UpmsError("payload_unavailable", reason="key")
            if entry.size > self.limit or not self.limit:
                return False
            if replaces is not None:
                previous = self._entries.get(identity)
                if (previous is None or (previous.stamp, previous.unwrapped_at) != replaces
                        or previous.size != entry.size):
                    return False
                entry.last_used = previous.last_used
            else:
                entry.last_used = self.clock()
                self._remove(identity)
                while self._bytes + entry.size > self.limit:
                    self._remove(next(iter(self._entries)))
                self._bytes += entry.size
            self._entries[identity] = entry
            self._schedule(KeyCache.expires_at(entry.unwrapped_at))
            return True

    def due(self):
        with self._lock:
            self._prune()
            now = self.clock()
            return [(identity, entry.scope, entry.stamp, entry.unwrapped_at)
                    for identity, entry in self._entries.items()
                    if entry.last_used is not None and now - entry.last_used < REFRESH_RECENT_SECONDS
                    and KeyCache.expires_at(entry.unwrapped_at) - now <= REFRESH_LEAD_SECONDS]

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

    def _schedule(self, deadline):
        if self.clock is not elapsed:
            return
        if self._expiry is not None:
            if deadline >= self._expiry_deadline:
                return
            self._expiry.cancel()
        timer = threading.Timer(min(max(0, deadline - self.clock()), EXPIRY_SECONDS), lambda: self._expire(timer))
        self._expiry, self._expiry_deadline = timer, deadline
        timer.daemon = True
        timer.start()

    def _expire(self, timer):
        with self._lock:
            if timer is not self._expiry:
                return
            self._expiry = self._expiry_deadline = None
            self._prune()
            if self._entries:
                self._schedule(min(KeyCache.expires_at(entry.unwrapped_at) for entry in self._entries.values()))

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
                self._expiry = self._expiry_deadline = None
            for identity in list(self._entries):
                self._remove(identity, invalidate=True)
