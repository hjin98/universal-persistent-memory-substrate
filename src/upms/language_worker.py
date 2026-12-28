"""The language identifier's own process, one for each text or group of small spans (D4 §8.3; F-CT2-02).

Identification holds the interpreter lock for seconds at a time. Inside ``upmsd`` it stopped every other
thread, the disk monitor included. ``call`` runs in ``upmsd``: it starts this module, writes the text to its
standard input and reads the spans from its standard output. The text is in no argument, variable, file or
log. The process disables crash dumps before it reads the text and exits after its answer, so no text
outlives the request. It takes no key, configuration or credential.

The answer is whole or it is a typed, retryable refusal; a text is never tagged by a guess instead:

* a process that dies, cannot start, or is refused memory (``MEMORY`` is its own limit): ``failed``;
* one that has not answered after its time: it is killed and reaped, ``timeout``;
* when ``upmsd`` ends, the kernel ends the process with it.

Large captures reserve their turn before recording the attempt. The kernel
enforces the deadline in the child, independently of progress in the parent.

A client that leaves does not stop its capture, as before: the retry with the same request finds the result.
"""
from __future__ import annotations

import math
import ctypes
import json
import os
import resource
import select
import signal
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from dataclasses import astuple
from typing import Callable

from . import lang
from .errors import UpmsError
from .process import disable_dumps, elapsed

SECONDS, SECONDS_PER_MIB = 60, 60       # one MiB of prose takes about two minutes of processor time
MEMORY = 4 << 30
LARGE, TURNS = 64 << 10, 2
_turns = threading.BoundedSemaphore(TURNS)      # of captures; the deferred lane runs one process at a time beside them
_PR_SET_PDEATHSIG = 1


@contextmanager
def admission(size: int):
    """Bound capture backlog before the first durable processing attempt."""
    if size <= LARGE:
        yield
        return
    if not _turns.acquire(blocking=False):
        raise UpmsError("payload_unavailable", reason="worker_saturated")
    try:
        yield
    finally:
        _turns.release()


def _remaining(deadline: float) -> float:
    left = deadline - elapsed()
    if left <= 0:
        raise UpmsError("processing_deferred", reason="language_identifier_timeout")
    return left


def call(text: str, seconds: float | None = None, until_mixed: bool = False) -> list[lang.TaggedSpan]:
    """``lang.identify`` in a new process, within ``seconds`` when the caller has less time."""
    until = float("inf") if seconds is None else elapsed() + seconds
    raw = text.encode("utf-8")
    _remaining(until)
    limit = SECONDS + SECONDS_PER_MIB * len(raw) / (1 << 20)
    return _call(lambda: raw, min(until, elapsed() + limit), until_mixed)


def call_each(texts: Callable[[], list[str]], *, deadline: float) -> list[list[lang.TaggedSpan]]:
    """``call`` with ``until_mixed`` for several texts, one after another in one process.

    ``texts`` opens them once the process is ready, and this process keeps none while it waits for the
    answers. Returned are those finished by ``deadline``, in order and possibly fewer than the texts.
    Refused like ``call`` when not even the first one was finished."""
    return _call(lambda: json.dumps(texts()).encode("utf-8"), deadline, True, each=True)


def call_parts(texts: list[str]) -> list[list[lang.TaggedSpan]]:
    """Identify separate capture parts in one process, with no partial result."""
    raw = json.dumps(texts, ensure_ascii=False).encode("utf-8")
    deadline = elapsed() + SECONDS + SECONDS_PER_MIB * len(raw) / (1 << 20)
    found = _call(lambda: raw, deadline, False, each=True)
    _remaining(deadline)
    if len(found) != len(texts):
        raise UpmsError("processing_deferred", reason="language_identifier_failed")
    return found


def _write(pipe, text: bytes, deadline: float) -> None:
    """All of ``text``, or a refusal at the deadline when the process does not read it."""
    os.set_blocking(pipe.fileno(), False)
    left = memoryview(text)
    while left:
        if select.select([], [pipe], [], _remaining(deadline))[1]:
            _remaining(deadline)
            left = left[os.write(pipe.fileno(), left):]


def _whole_lines(output: bytes | None) -> list[list[lang.TaggedSpan]]:
    lines = (output or b"").split(b"\n")[:-1]           # a killed process can leave half a line
    return [[lang.TaggedSpan(*span) for span in json.loads(line)] for line in lines]


def _call(given: Callable[[], bytes], deadline: float, until_mixed: bool, each: bool = False) -> list:
    environment = {name: os.environ[name] for name in ("PYTHONPATH",) if name in os.environ}
    # Half the processors: a large text must leave room for everything else.
    environment["RAYON_NUM_THREADS"] = str(max(1, len(os.sched_getaffinity(0)) // 2))
    try:
        _remaining(deadline)
        with subprocess.Popen(
                [sys.executable, "-B", "-P", "-m", "upms.language_worker", "--parent", str(os.getpid()),
                 "--deadline", str(deadline), *(["--until-mixed"] if until_mixed else []), *(["--each"] if each else [])],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=environment,
                start_new_session=True) as child:
            try:
                # No plaintext in the pipe until the child confirms the timer
                # and dump protection. A stalled launch consumes the same budget.
                if not select.select([child.stdout], [], [], _remaining(deadline))[0]:
                    raise subprocess.TimeoutExpired(child.args, 0)
                if child.stdout.read(1) != b"+":
                    _remaining(deadline)
                    raise ValueError("identifier did not arm")
                _remaining(deadline)
                try:
                    with child.stdin as pipe:
                        _write(pipe, given(), deadline)
                except BrokenPipeError:
                    _remaining(deadline)
                    raise
                child.stdin = None
                try:
                    output, _ = child.communicate(timeout=_remaining(deadline))
                except subprocess.TimeoutExpired as late:
                    if not each or not (done := _whole_lines(late.output)):
                        raise
                    return done
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait()
            if each and (done := _whole_lines(output)):
                return done
            _remaining(deadline)
            if child.returncode == 0:
                spans = [lang.TaggedSpan(*span) for span in json.loads(output)]
                _remaining(deadline)
                return spans
    except subprocess.TimeoutExpired:
        raise UpmsError("processing_deferred", reason="language_identifier_timeout") from None
    except (OSError, ValueError, TypeError):
        pass
    raise UpmsError("processing_deferred", reason="language_identifier_failed") from None


def _arm(deadline: float) -> bool:
    """Linux POSIX one-shot timer. SIGKILL also ends a stopped native call.
    Use CLOCK_BOOTTIME, which ``elapsed`` reads, with TIMER_ABSTIME so setup consumes the lease.
    """
    class Timespec(ctypes.Structure):
        _fields_ = [("sec", ctypes.c_long), ("nsec", ctypes.c_long)]

    class Timer(ctypes.Structure):
        _fields_ = [("interval", Timespec), ("expiry", Timespec)]

    class Event(ctypes.Structure):
        # Linux sigevent: sigval, signo, SIGEV_SIGNAL (zero), reserved union.
        _fields_ = [("value", ctypes.c_void_p), ("signo", ctypes.c_int),
                    ("notify", ctypes.c_int), ("reserved", ctypes.c_byte * 48)]

    libc = ctypes.CDLL(None)
    handle = ctypes.c_void_p()
    event = Event(None, signal.SIGKILL, 0)
    if libc.timer_create(time.CLOCK_BOOTTIME, ctypes.byref(event), ctypes.byref(handle)):
        return False
    sec = math.floor(deadline)
    timer = Timer(Timespec(), Timespec(sec, int((deadline - sec) * 1_000_000_000)))
    return libc.timer_settime(handle, 1, ctypes.byref(timer), None) == 0 and elapsed() < deadline


def main(argv: list[str] | None = None) -> int:
    from .terminal import ArgumentParser

    parser = ArgumentParser(prog="upms-language")
    parser.add_argument("--parent", type=int, required=True)
    parser.add_argument("--until-mixed", action="store_true")
    parser.add_argument("--each", action="store_true")
    parser.add_argument("--deadline", type=float)
    args = parser.parse_args(argv)
    # The signal follows the thread that started this process: it waits in ``call`` for the answer.
    # A parent that ended before this took effect is noticed here.
    if ctypes.CDLL(None).prctl(_PR_SET_PDEATHSIG, signal.SIGKILL, 0, 0, 0) != 0 or os.getppid() != args.parent:
        return 1
    _, most = resource.getrlimit(resource.RLIMIT_DATA)
    memory = MEMORY if most == resource.RLIM_INFINITY else min(MEMORY, most)
    resource.setrlimit(resource.RLIMIT_DATA, (memory, memory))
    disable_dumps()
    if args.deadline is not None:
        if not _arm(args.deadline):
            return 1
        sys.stdout.buffer.write(b"+")
        sys.stdout.buffer.flush()
    given = sys.stdin.buffer.read().decode("utf-8")
    if args.each:
        for text in json.loads(given):
            print(json.dumps([astuple(span) for span in lang.identify(text, args.until_mixed)]), flush=True)
        return 0
    spans = lang.identify(given, args.until_mixed)
    sys.stdout.write(json.dumps([astuple(span) for span in spans]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
