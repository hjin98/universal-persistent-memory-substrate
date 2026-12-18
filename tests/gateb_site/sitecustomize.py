"""Fixture-only Gate B bindings, also loaded by children via PYTHONPATH."""

import functools
import importlib.util
import os
from pathlib import Path
import runpy
import subprocess
import sys
from types import SimpleNamespace


_PROTECTED = ("/run/upms-luks", "/etc/upms-luks.d", "/mnt/upms")
_READLINK = os.readlink
_AUDITED_PATHS = {
    "open": ((0, None),),
    "os.listdir": ((0, None),),
    "os.scandir": ((0, None),),
    "os.chdir": ((0, None),),
    "os.mkdir": ((0, 2),),
    "os.rmdir": ((0, 1),),
    "os.remove": ((0, 1),),
    "os.rename": ((0, 2), (1, 3)),
    "os.symlink": ((0, None), (1, 2)),
    "os.link": ((0, 2), (1, 3)),
    "os.chmod": ((0, 2),),
    "os.chown": ((0, 3),),
    "os.utime": ((0, 3),),
    "os.truncate": ((0, None),),
}


def protected(path, dir_fd=None):
    if not isinstance(path, (str, bytes, os.PathLike)):
        return None
    path = os.fsdecode(path)
    if not os.path.isabs(path):
        try:
            base = os.getcwd() if dir_fd in (None, -1) else _READLINK(f"/proc/self/fd/{dir_fd}")
        except OSError:
            return None
        path = os.path.join(base, path)
    path = "/" + os.path.normpath(path).lstrip("/")
    return next((root for root in _PROTECTED if path == root or path.startswith(root + "/")), None)


def install_guards(root):
    root = Path(root).absolute()
    previous = getattr(sys, "_upms_fixture_host", None)
    if previous == root:
        return
    if previous is not None:
        raise RuntimeError("Gate B fixture host is already bound")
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
        for path, descriptor in _AUDITED_PATHS.get(event, ()):
            check(event, args[path], None if descriptor is None else args[descriptor])

    support = (os.supports_dir_fd, os.supports_fd, os.supports_follow_symlinks,
               os.supports_effective_ids)
    for operation in ("stat", "lstat", "open", "access", "readlink", "statvfs"):
        original = getattr(os, operation)
        wrapper = guarded(operation, original)
        for functions in support:
            if original in functions:
                functions.add(wrapper)
        setattr(os, operation, wrapper)
    sys.addaudithook(audit)
    sys._upms_fixture_host = root


def bind_upms(root):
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
    sys._upms_fixture_bound = root


def install(root):
    root = Path(root).absolute()
    install_guards(root)
    if getattr(sys, "_upms_fixture_bound", None) != root:
        bind_upms(root)


if __name__ in ("sitecustomize", "<run_path>"):
    # The backup transfer child forwards PYTHONPATH but strips other variables.
    root = Path(__file__).resolve().parent.parent / "host"
    install_guards(root)
    os.environ["UPMS_FIXTURE_SITE"] = str(root.with_name("site"))
    try:
        if importlib.util.find_spec("upms") is not None:
            install(root)
    except BaseException as error:
        # Python otherwise continues after an error importing sitecustomize.
        sys.stderr.write(f"Gate B fixture binding failed: {error}\n")
        os._exit(125)
    if os.environ.get("UPMS_WRITE_TAP") == "1" and os.environ.get("UPMS_WRITE_TAP_SITE"):
        runpy.run_path(os.path.join(os.environ["UPMS_WRITE_TAP_SITE"], "sitecustomize.py"),
                       run_name="upms_write_tap")
