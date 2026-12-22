"""Supply modeled mount and procfs inputs for the unprivileged owner STUB."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil


def mount_id(root, fd):
    try:
        mounts = json.loads((root / "proc/fixture-mount-ids.json").read_text())
    except FileNotFoundError:
        return 1
    actual = os.fstat(fd)
    for path, number in mounts.items():
        if os.path.samestat(actual, (root / path).stat()):
            return number
    visible = Path(os.readlink(f"/proc/self/fd/{fd}"))
    if visible.is_relative_to(root):
        for parent in visible.relative_to(root).parents:
            if str(parent) in mounts:
                return mounts[str(parent)]
    return 1


def references(view_type, scope, uid, devices, match_root):
    proc = scope.root / "proc"
    try:
        sample = json.loads((proc / "fixture-sample.json").read_text())
    except FileNotFoundError:
        sample = {}
    device = min(devices, default=0)
    ns = proc / "self/root-namespace"
    root = proc / "self/path-root"
    ns.touch()
    root.mkdir(exist_ok=True)
    alternate = proc / "self/alternate-root"
    alternate.mkdir(exist_ok=True)
    operand = proc / "self/scratch-object"
    operand.touch()
    for name, link in (("root", root), ("ns/mnt", ns)):
        path = proc / "self" / name
        path.parent.mkdir(exist_ok=True)
        if not path.is_symlink():
            path.symlink_to(link)

    def observe(pins):
        with process_rows(view_type, scope, uid, devices, match_root, pins, sample, root, ns, alternate,
                          operand, device) as view:
            return view.references(pins)
    return observe


@contextmanager
def process_rows(view_type, scope, uid, devices, match_root, pins, sample, root, ns, alternate,
                 operand, device):
    class View(view_type):
        def _identity(self, path):
            dev, inode = super()._identity(path)
            if path.is_symlink() and (path.resolve() == operand or
                                      sample.get("ref") == "root" and path.resolve() == alternate):
                return device, inode
            return dev, inode

    ref = sample.get("ref")
    pid = os.getpid()
    proc = scope.root / "proc"
    peer = pid + 1000000

    def task(tid):
        task = proc / str(tid) / "task" / str(tid)
        (task / "fd").mkdir(parents=True)
        (task / "ns").mkdir()
        (task / "stat").write_text(f"{tid} (sample) S " + "0 " * 18 + "123\n")
        (task / "status").write_text(f"Uid:\t{uid}\t{uid}\t{uid}\t{uid}\n")
        (task / "maps").write_text("")
        return task

    try:
        owner = task(pid)
        service = task(peer)
        for current in (owner, service):
            for kind in ("cwd", "root", "exe"):
                target = root
                if current == service:
                    if kind == ref:
                        target = operand if kind != "root" else alternate
                    if kind == "root":
                        if sample.get("root") == "unreadable":
                            continue
                        if sample.get("root") == "different":
                            target = alternate
                (current / kind).symlink_to(target)
            if current != service or sample.get("namespace") != "unreadable":
                (current / "ns/mnt").symlink_to(
                    operand if current == service and sample.get("namespace") == "different" else ns)
        for fd in pins:
            (owner / "fd" / str(fd)).symlink_to(operand)
        if ref == "fd":
            (service / "fd/9").symlink_to(operand)
        if ref == "owner-fd":
            (owner / "fd/12345").symlink_to(operand)
        if ref == "map":
            (service / "maps").write_text(
                f"123-456 r--p 0 {os.major(device):x}:{os.minor(device):x} 2\n")
        yield View(scope, service_uid=uid, devices=devices, match_root=match_root)
    finally:
        for tid in (pid, peer):
            shutil.rmtree(proc / str(tid), ignore_errors=True)
