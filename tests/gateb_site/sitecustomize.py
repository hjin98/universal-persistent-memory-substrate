"""Fixture-only Gate B bindings, also loaded by children via PYTHONPATH."""

import functools
import os
from pathlib import Path
import runpy
import subprocess
import sys
from types import SimpleNamespace


_PROTECTED = ("/run/upms-luks", "/etc/upms-luks.d", "/mnt/upms")


def protected(path, dir_fd=None):
    if not isinstance(path, (str, bytes, os.PathLike)):
        return None
    path = os.fsdecode(path)
    if not os.path.isabs(path):
        try:
            base = os.getcwd() if dir_fd is None else os.readlink(f"/proc/self/fd/{dir_fd}")
        except OSError:
            return None
        path = os.path.join(base, path)
    path = "/" + os.path.normpath(path).lstrip("/")
    return next((root for root in _PROTECTED if path == root or path.startswith(root + "/")), None)


def install(root):
    root = Path(root)
    marker = root / "violations"

    def check(operation, path, dir_fd=None):
        if denied := protected(path, dir_fd):
            with marker.open("a") as log:
                log.write(f"{operation} {denied}\n")
            raise AssertionError(f"{operation} attempted to access real Gate B host root {denied}")

    def guarded(operation, call):
        @functools.wraps(call)
        def checked(path, *args, **kwargs):
            check(operation, path, kwargs.get("dir_fd"))
            return call(path, *args, **kwargs)
        return checked

    def audit(event, args):
        if event == "open":
            check(event, args[0])

    for operation in ("stat", "lstat", "open", "access", "readlink"):
        setattr(os, operation, guarded(operation, getattr(os, operation)))
    sys.addaudithook(audit)

    from upms import gateb_entry, hostcheck

    gateb_entry._paths = lambda: gateb_entry.host.HostPaths(
        run=root / "run", etc=root / "etc", mounts=root / "mnt/upms",
        proc=root / "proc", sys=root / "sys", dev=root / "dev")
    gateb_entry.pwd = SimpleNamespace(getpwuid=lambda _: SimpleNamespace(pw_dir=str(root / "home")))

    def spawn(checks):
        script = Path(hostcheck.checker.__file__).absolute()
        return subprocess.Popen([sys.executable, "-IB", str(script), "--data-dir", checks.data_dir,
                                 "--root", str(root), "--serve"],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    hostcheck.HostChecks._spawn = spawn


if __name__ in ("sitecustomize", "<run_path>"):
    try:
        # The backup transfer child deliberately forwards PYTHONPATH and strips other variables.
        install(Path(__file__).resolve().parent.parent / "host")
        if os.environ.get("UPMS_WRITE_TAP") == "1" and os.environ.get("UPMS_WRITE_TAP_SITE"):
            runpy.run_path(os.path.join(os.environ["UPMS_WRITE_TAP_SITE"], "sitecustomize.py"),
                           run_name="upms_write_tap")
    except BaseException as error:
        # Python normally continues after an error importing sitecustomize.
        sys.stderr.write(f"Gate B fixture binding failed: {error}\n")
        os._exit(125)
