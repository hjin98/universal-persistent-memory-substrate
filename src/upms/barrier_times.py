"""How long a barrier takes (D4 §13.2): from its request to its answer, and in that the waiting for its turn, the writing
up to the commit, and the time from the commit to the cleared fence. One line of ``upmsd``'s log says it, with no identity."""
from __future__ import annotations

from contextlib import contextmanager, suppress
from contextvars import ContextVar
import time

from .errors import UpmsError

_current = ContextVar("barrier_times", default=None)


class Times:
    def __init__(self, kind, log, late=0.0):
        """``late`` is what has passed since a scheduled barrier was due."""
        self.kind, self.log, self.began = kind, log, time.monotonic() - late
        self.waited = self.committed = self.cleared = self.refused = self.said = None

    @contextmanager
    def measured(self):
        token = _current.set(self)
        try:
            yield
        except Exception as error:
            self.report(error.code if isinstance(error, UpmsError) else "internal_error")
            raise
        finally:
            _current.reset(token)

    def report(self, outcome):
        """Seconds, and ``null`` for a phase that was not reached. A repeated outcome is said once."""
        if outcome == self.said:
            return
        self.said = outcome
        spans = {"total": time.monotonic() - self.began, "waiting": self.waited, "writing": None, "fence": None}
        if self.committed is not None:
            spans["writing"] = self.committed - self.began - self.waited
            if self.cleared is not None:
                spans["fence"] = self.cleared - self.committed
        with suppress(OSError):                 # a log that is gone takes no answer away
            self.log("barrier", kind=self.kind, outcome=outcome,
                     **{name: "null" if span is None else f"{span:.3f}" for name, span in spans.items()})


def mark(name, value=None):
    """Note once, for the barrier whose request runs here, when it committed or its fence was clear, or its refusal."""
    times = _current.get()
    if times is not None and getattr(times, name) is None:
        setattr(times, name, time.monotonic() if value is None else value)


@contextmanager
def waiting():
    """Up to its commit this counts as waiting. What commits in here is another request's."""
    times, since = _current.get(), time.monotonic()
    token = _current.set(None)
    try:
        yield
    finally:
        _current.reset(token)
        if times is not None and times.committed is None:
            times.waited = (times.waited or 0.0) + time.monotonic() - since


@contextmanager
def turn(lock):
    with waiting():
        lock.__enter__()
    try:
        yield
    finally:
        lock.__exit__(None, None, None)
