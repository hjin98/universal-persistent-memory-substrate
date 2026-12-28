"""Bound a caller's wait for a secondary filesystem. Kernel work may outlive that wait."""
from contextlib import contextmanager
from contextvars import ContextVar, copy_context
from threading import Condition, Event, Thread
from time import monotonic


WAIT = 0.5
STEP_WAIT = 15  # Allow a 10 s spin-up or a 1–3 s sync without holding a service lock.
STAGE_WAIT = 8  # Two 3 s syncs and room for the directory lookup and verification.
_working = ContextVar("secondary_mount_work", default=None)


class Unavailable(TimeoutError):
    pass


class Busy(Unavailable):
    """The critical-section budget ran out. The target's availability is unknown."""


class _Work:
    def __init__(self, changed, cutoff, staging):
        self.changed = changed
        self.deadline = monotonic() + STEP_WAIT
        self.cutoff = cutoff
        self.staging = staging
        self.began = monotonic()
        self.cancelled = Event()
        self.done = False
        self.result = self.error = self.guard = None

    def remaining(self):
        return min(self.deadline, self.cutoff or self.deadline) - monotonic()

    def timeout(self):
        return ((Busy if self.cutoff is not None else Unavailable)
                ("secondary filesystem operation did not finish in time"))


class _Guard:
    ready = released = False
    error = None


def checkpoint():
    """Fence the next side effect and allow a progressing bulk transfer another interval."""
    work = _working.get()
    if work is not None:
        now = monotonic()
        if work.cancelled.is_set() or work.remaining() <= 0:
            work.cancelled.set()
            raise work.timeout()
        work.deadline = now + STEP_WAIT


@contextmanager
def admission():
    """Have the caller hold the canonical admission only across the naming step."""
    work = _working.get()
    ticket = _Guard()
    with work.changed:
        checkpoint()
        work.guard = ticket
        work.changed.notify_all()
        while not ticket.ready and not work.cancelled.is_set():
            work.changed.wait()
        if ticket.error is not None:
            raise ticket.error
        checkpoint()
    try:
        yield
    finally:
        with work.changed:
            ticket.released = True
            work.changed.notify_all()
            while work.guard is ticket and not work.cancelled.is_set():
                work.changed.wait()


def _perform(work, operation, args, kwargs, discard):
    token = _working.set(work)
    try:
        checkpoint()
        work.result = operation(*args, **kwargs)
        checkpoint()
    except BaseException as error:
        work.error = error
    finally:
        _working.reset(token)
        with work.changed:
            expired = work.cancelled.is_set() or work.remaining() <= 0
            if expired:
                work.error = work.timeout()
            work.done = True
            work.changed.notify_all()
        if expired and discard is not None and work.result is not None:
            discard(work.result)


class Mount:
    def __init__(self):
        self._changed = Condition()
        self._work = None
        self._closed = False
        self._cleanup = None
        self._stage_wait = None

    def call(self, operation, /, *args, discard=None, guard=None, short=False, staging=None, **kwargs):
        """Run one disk operation. Leave a timed-out worker in charge until it exits."""
        until = monotonic() + WAIT
        with self._changed:
            while (previous := self._work) is not None and not self._closed:
                if short:
                    remaining = until - monotonic()
                else:
                    remaining = previous.deadline - monotonic()
                if short and (remaining <= 0 or staging and previous.cancelled.is_set()):
                    raise Busy("another secondary filesystem operation is in progress")
                if remaining <= 0:
                    if previous.guard is not None and not previous.guard.ready:
                        raise Busy("secondary publication is waiting for admission")
                    raise Unavailable("previous secondary filesystem operation is unresolved")
                self._changed.wait(remaining)
            if self._closed:
                raise Unavailable("secondary filesystem is closed")
            if staging is not None:
                # A learned allowance pays for one admitted stage, never for the queue.
                if self._stage_wait is not None and self._stage_wait[0] is staging:
                    until += self._stage_wait[1] - WAIT
                self._stage_wait = None
            work = self._work = _Work(self._changed, until if short else None, staging)
            try:
                Thread(target=copy_context().run, args=(self._run, work, operation, args, kwargs, discard),
                       name="secondary-filesystem", daemon=True).start()
            except Exception:
                self._work = None
                self._changed.notify_all()
                raise
        while True:
            with self._changed:
                while not work.done and work.guard is None:
                    self._wait(work)
                if work.done:
                    if work.error is not None:
                        raise work.error
                    return work.result
                ticket = work.guard
            self._grant(work, ticket, guard)

    def _wait(self, work):
        remaining = work.remaining()
        if work.cancelled.is_set() or remaining <= 0:
            work.cancelled.set()
            self._changed.notify_all()
            raise work.timeout()
        self._changed.wait(remaining)

    def _grant(self, work, ticket, guard):
        entered = False
        cutoff = work.cutoff
        try:
            with guard():
                entered = True
                with self._changed:
                    work.cutoff = min(cutoff or float("inf"), monotonic() + WAIT)
                    if work.cancelled.is_set():
                        raise Unavailable("secondary filesystem is closed")
                    work.deadline = monotonic() + STEP_WAIT
                    ticket.ready = True
                    self._changed.notify_all()
                    while not ticket.released:
                        self._wait(work)
        except BaseException as error:
            if entered:
                work.cancelled.set()
                raise
            ticket.error = error
        finally:
            with self._changed:
                ticket.ready = True
                work.guard = None
                if not work.cancelled.is_set():
                    work.cutoff = cutoff
                    work.deadline = monotonic() + STEP_WAIT
                self._changed.notify_all()

    def _run(self, work, operation, args, kwargs, discard):
        try:
            _perform(work, operation, args, kwargs, discard)
        finally:
            with self._changed:
                cleanup = self._cleanup
                self._cleanup = None
                took = monotonic() - work.began     # it has ended, late or not: a hang has not
                if not self._closed and work.staging and took < STAGE_WAIT:
                    self._stage_wait = work.staging, min(STAGE_WAIT, WAIT + 4 * took)
                self._work = None
                self._changed.notify_all()
            if cleanup is not None:
                cleanup()

    def close(self, cleanup=None):
        """Retire the target without closing descriptors that a worker is still using."""
        with self._changed:
            if self._closed:
                return
            self._closed = True
            self._stage_wait = None
            if self._work is not None:
                self._cleanup = cleanup
                if not self._work.done:
                    self._work.cancelled.set()
                self._changed.notify_all()
            elif cleanup is not None:
                Thread(target=cleanup, name="secondary-filesystem-close", daemon=True).start()

    def stalled(self):
        with self._changed:
            work = self._work
            return work is not None and work.guard is None and monotonic() >= work.deadline

    def reopen(self):
        """Allow reuse without displacing a worker that has yet to return."""
        with self._changed:
            self._closed = False
