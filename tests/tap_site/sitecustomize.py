"""Loaded only in processes the S-9 write tap traces (``tests/write_tap.py`` puts this directory first on
PYTHONPATH, sets UPMS_WRITE_TAP=1, and ``ProcessFixture`` forwards both to the daemons it starts).

The product's crash-dump protection (``upms.process.disable_dumps``) makes a process non-dumpable. An
unprivileged tracer then cannot read that process's write buffers or resolve its descriptors, so its writes
reach the tap undecorated and the tap fails closed on them. Under the tap only, the protection keeps a zero
core limit but leaves the process dumpable, so every write is decoded and scanned. This is a changed
configuration, not the protected one: with dumpability on, a core-generating signal hands the process's memory
to a piped core handler despite the zero limit. The tap therefore records the host's handler and fails any
run in which a traced process dies by such a signal (F-S16CM3-04). The protection itself is tested without
the tap (``test_increment16c8d``, ``test_index``).
"""
import os
import resource

if os.environ.get("UPMS_WRITE_TAP") == "1":
    import upms.process as _process

    def disable_dumps() -> None:
        os.environ["ORT_DISABLE_TELEMETRY"] = "1"
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        if resource.getrlimit(resource.RLIMIT_CORE) != (0, 0):
            raise RuntimeError("crash dump protection unavailable")

    _process.disable_dumps = disable_dumps
