"""Build and inventory a private, closed Gate B fixture tree."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import FIXTURE_ROOT
from . import test_gateb_owner as owner_fixture

W = Path(__file__).resolve().parents[1]
ACTIVE = Path("workplans/active")
RATIFICATION = ACTIVE / "UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md"
D4 = ACTIVE / "UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md"
HEAD = "19177beabdbc8d6886b95a60a147c19d7435cb4b"
REVIEWED_CHECKOUT = "bb3bc6aef0cc0c8241d907304e132558febd98b6"
AUTHORITY = "upms-increment-16c-merged"
NAMED = {
    "F-launch": ("B-3 launcher", "B-3 sinks"),
    "F-selected": ("B-4 retirement",),
    "F-capture": ("B-5b capture",),
}
BUILD_FLAGS = ("-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-fPIC", "-shared")
ROW = re.compile(r"^\| `([^\x60]+)` \| `([0-9a-f]{64})` \|$", re.M)


def git(*args):
    return subprocess.check_output(("git", "-C", W, *args), timeout=20)


def digest(raw):
    return sha256(raw).hexdigest()


def file_identity(path):
    info = path.stat(follow_symlinks=False)
    if stat.S_ISLNK(info.st_mode):
        return {"target": os.readlink(path), "uid": info.st_uid, "gid": info.st_gid}
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("staging requires a single regular file")
    return {"sha256": digest(path.read_bytes()), "mode": f"{stat.S_IMODE(info.st_mode):04o}",
            "uid": info.st_uid, "gid": info.st_gid, "bytes": info.st_size}


def ratified_set():
    if git("symbolic-ref", "--short", "HEAD").decode().strip() != AUTHORITY:
        raise ValueError("wrong staging branch")
    git("merge-base", "--is-ancestor", HEAD, "HEAD")
    record = (W / RATIFICATION).read_bytes()
    if record != git("show", f"{HEAD}:{RATIFICATION}"):
        raise ValueError("ratification record differs")
    reviewed = dict(ROW.findall(record.decode()))
    d4 = git("show", f"{HEAD}:{D4}")
    if digest(d4) != reviewed[str(D4)]:
        raise ValueError("D4 amendment differs")
    for name, expected in ROW.findall(d4.decode()):
        if reviewed.setdefault(name, expected) != expected:
            raise ValueError(f"conflicting digest for {name}")
    for name, expected in reviewed.items():
        if digest(git("show", f"{HEAD}:{name}")) != expected:
            raise ValueError(f"ratified bytes differ for {name}")
    return reviewed


def put(root, name, raw, mode):
    path = root / name
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(raw)
        os.fchmod(output.fileno(), mode)
    return path


def verify(root, entries):
    for name, entry in entries.items():
        if file_identity(root / name) != entry:
            raise ValueError(f"staged bytes or metadata differ for {name}")


def stage(parent, *, reviewed_checkout=False):
    reviewed = ratified_set()
    root = Path(tempfile.mkdtemp(prefix="gate-b-closed-", dir=parent))
    entries = {}
    try:
        tracked = git("ls-tree", "-r", "-z", HEAD, "--", "src/upms",
                      "tools/hostcheck/upms_hostcheck.py").split(b"\0")
        for row in filter(None, tracked):
            metadata, locator = row.decode().split("\t")
            mode, kind, blob = metadata.split()
            if locator == "src/upms/_hostcheck_tool.py":
                target = os.fsdecode(git("cat-file", "blob", blob))
                if mode != "120000" or target != "../../tools/hostcheck/upms_hostcheck.py":
                    raise ValueError("host-check alias differs")
                out = root / locator
                out.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                out.symlink_to(target)
                entries[locator] = file_identity(out)
                continue
            if kind != "blob" or mode not in {"100644", "100755"}:
                raise ValueError(f"unsupported staged source {locator}")
            raw = git("cat-file", "blob", blob)
            out = put(root, locator, raw, int(mode[-3:], 8))
            entries[locator] = file_identity(out)
        for name, expected in reviewed.items():
            if name not in entries:
                path = put(root, name, git("show", f"{HEAD}:{name}"), 0o644)
                entries[name] = file_identity(path)
            if entries[name]["sha256"] != expected:
                raise ValueError(f"staged ratified bytes differ for {name}")

        source = root / "src/upms/gateb_b0d_birth.c"
        native = root / "usr/local/lib/upms-gateb/gateb_b0d_birth.so"
        native.parent.mkdir(mode=0o700, parents=True)
        compiler = Path(shutil.which("cc")).resolve(strict=True)
        subprocess.run((compiler, *BUILD_FLAGS, source, "-o", native),
                       cwd=root, check=True, timeout=30)
        native.chmod(0o555)
        entries[str(native.relative_to(root))] = file_identity(native)

        for name in ("gateb_protocol.py", "gateb_lock.py"):
            path = put(root, f"usr/local/lib/upms-gateb/{name}",
                       (root / "src/upms" / name).read_bytes(), 0o644)
            entries[str(path.relative_to(root))] = file_identity(path)

        # Use the reviewed setup to materialize the installed owner and unit.
        # Its driver runs only with --stub and the fresh fixture command shims.
        owner = owner_fixture.Owner()
        with (patch.object(owner_fixture, "FIXTURE_PARENT", root),
              patch.dict(os.environ, {"TMPDIR": str(root)})):
            try:
                owner.setUp()
                owner.source.write_bytes((root / "ops-draft/upms-luks.sh").read_bytes())
                owner.invoke("setup")
                put(owner.root, "etc/upms-luks.d/gate-b-enable", b"disabled\n", 0o644)
                before = owner.snapshot_files()
                command = ("/bin/bash", owner.installed, "--stub", owner.root, "authorize",
                           "staging-closed", "--owner-user", owner.owner)
                refusal = subprocess.run(command, capture_output=True, timeout=30)
                if (refusal.returncode != 1 or b"Gate B enrollment switch closed" not in refusal.stderr
                        or owner.snapshot_files() != before):
                    raise ValueError("installed owner failed the independent closed control")
                for name, installed, mode in (
                    ("usr/local/sbin/upms-luks", owner.installed, 0o755),
                    ("etc/systemd/system/upms-luks.service", owner.unit, 0o644),
                ):
                    original = file_identity(installed)
                    if original["uid"] != os.geteuid() or original["mode"] != f"{mode:04o}":
                        raise ValueError(f"fixture installation metadata differs for {name}")
                    entries[name] = file_identity(put(root, name, installed.read_bytes(), mode))
            finally:
                owner.doCleanups()
        if entries["usr/local/sbin/upms-luks"]["sha256"] != reviewed["ops-draft/upms-luks.sh"]:
            raise ValueError("installed owner bytes differ")
        switch = "etc/upms-luks.d/gate-b-enable"
        entries[switch] = file_identity(put(root, switch, b"disabled\n", 0o644))

        selection = "etc/upms-gateb-successor.json"
        plan = {"eligible_after_amendment": NAMED, "enabled": []}
        entries[selection] = file_identity(put(root, selection, encode(plan), 0o600))
        verify(root, entries)
        return root, {
            "baseline": HEAD,
            "checkout_head": (REVIEWED_CHECKOUT if reviewed_checkout
                              else git("rev-parse", "HEAD").decode().strip()),
            "reviewed": reviewed,
            "entries": entries,
            "toolchain": {
                "cc": file_identity(compiler),
                "cc_version": subprocess.check_output((compiler, "--version"), text=True,
                                                      timeout=5).splitlines()[0],
                "cc_flags": BUILD_FLAGS,
                "owner_shell": file_identity(Path("/bin/bash").resolve(strict=True)),
                "owner_python": file_identity(Path("/usr/bin/python3").resolve(strict=True)),
                "suite_python": file_identity(Path(sys.executable).resolve(strict=True)),
                "suite_python_version": sys.version.split()[0],
            },
            "root_mode": f"{stat.S_IMODE(root.stat().st_mode):04o}",
            "selector": plan,
        }
    except BaseException:
        shutil.rmtree(root)
        raise


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--reproduce-r1", action="store_true")
    args = parser.parse_args()
    root, inventory = stage(FIXTURE_ROOT / "run", reviewed_checkout=args.reproduce_r1)
    try:
        if (FIXTURE_ROOT / "violations").exists():
            raise RuntimeError("fixture sentinel reported a real-host probe")
        with args.inventory.open("xb") as output:
            output.write(encode(inventory))
    finally:
        shutil.rmtree(root)
    print("Fixture sentinel: zero real-host probes")


if __name__ == "__main__":
    main()
