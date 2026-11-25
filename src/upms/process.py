"""Process startup protection for unwrapped keys and decrypted contents (D4 §9.6)."""
import ctypes
import os
import resource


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
