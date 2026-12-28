"""Process startup protection for unwrapped keys and decrypted contents (D4 §9.6), and the
identity by which a barrier knows a send owner or a worker (D4 §13.2). Also the clock for keys and contents."""
import ctypes
import os
import resource
import signal
import time


def elapsed() -> float:
    """The seconds by which keys and opened contents end (core §14.2). They count sleep and are the same for every
    process of the host. A clock that cannot be read says that every limit has passed."""
    try:
        return time.clock_gettime(time.CLOCK_BOOTTIME)
    except OSError:
        return float("inf")


def disable_dumps() -> None:
    """Set and verify both Linux crash-dump protections before loading secrets."""
    os.environ["ORT_DISABLE_TELEMETRY"] = "1"
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    libc = ctypes.CDLL(None, use_errno=True)
    libc.prctl.argtypes = (ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong)
    libc.prctl.restype = ctypes.c_int
    if (resource.getrlimit(resource.RLIMIT_CORE) != (0, 0)
            or libc.prctl(4, 0, 0, 0, 0) != 0 or libc.prctl(3, 0, 0, 0, 0) != 0):
        raise RuntimeError("crash dump protection unavailable")


def end_with(parent: int) -> None:
    """Have the kernel end this process as soon as ``parent``, which has just forked it, is gone."""
    if ctypes.CDLL(None, use_errno=True).prctl(1, signal.SIGKILL, 0, 0, 0) != 0 or os.getppid() != parent:
        os._exit(1)


def boot() -> str:
    with open("/proc/sys/kernel/random/boot_id") as source:
        return source.read().strip()


def _stat(pid: int) -> tuple[str, int, int]:
    """The process's state, number of threads and start time in clock ticks since the boot."""
    with open(f"/proc/{pid}/stat") as source:
        # The command name, in parentheses, may itself hold spaces and parentheses.
        fields = source.read().rpartition(")")[2].split()
    return fields[0], int(fields[17]), int(fields[19])


def identity(pid: int) -> str:
    """A name of this process that no later process bears: its ID, start time and boot."""
    try:
        return f"{pid}:{_stat(pid)[2]}:{boot()}"
    except (OSError, ValueError, IndexError):
        return str(pid)


def exited(name: str) -> bool:
    """Whether the process ``identity`` named is shown to have exited. What cannot be read is not
    shown. A bare process ID, or a name of another form, is shown by nothing but the ID's absence."""
    pid, *bound = name.split(":")
    if not pid.isascii() or not pid.isdigit() or len(bound) not in (0, 2):
        return False
    try:
        if bound and bound[1] != boot():
            return True
        state, threads, started = _stat(int(pid))
    except (FileNotFoundError, ProcessLookupError):
        return os.path.exists("/proc/self/stat")
    except (OSError, ValueError, IndexError):
        return False
    # A zombie leader with other threads still runs.
    return bool(bound) and str(started) != bound[0] or state in "ZX" and threads <= 1
