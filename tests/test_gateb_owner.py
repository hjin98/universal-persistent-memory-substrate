"""B-0b witnesses through the isolated owner entry and command shims."""

import ast
import errno
import hashlib
import fcntl
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import stat
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import ExitStack
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

from upms import gateb_host as host, gateb_scratch as scratch, gateb_storage as storage
from upms import gateb_protocol as model
from tests import gateb_sparse
from tests.test_gateb_host import BOOT, fs_uuid, put


# These command shims model device and mount observations as ordinary text.
# The real script owns its lock, control records, fsyncs, and recovery decisions.
OWNER_SHIM = r"""#!/usr/bin/python3
import fcntl
import json
import os
from pathlib import Path
import resource
import shutil
import sys

assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
root = Path(os.environ["UPMS_STUB_ROOT"])
program = Path(sys.argv[0]).name
args = sys.argv[1:]
if program == "driver":
    program = args.pop(0)
fd = os.open(root / "run/upms-luks/lifecycle.lock", os.O_RDONLY)
try:
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    pass
else:
    sys.exit("owner did not hold the host-wide lock")
finally:
    os.close(fd)
with (root / "commands").open("a") as out:
    out.write(program + " " + args[0] + "\n")

def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value)

mapper = root / "dev/mapper"
sys_block = root / "sys/block"
sys_devices = root / "sys/dev/block"
mounts = root / "mounts.json"
rows = json.loads(mounts.read_text()) if mounts.exists() else []

if program == "cryptsetup":
    sub = args[0]
    if sub in {"luksUUID", "isLuks", "luksFormat"}:
        backing = args[-1]
        has_header = "user.stub_luks" in os.listxattr(backing)
        if sub == "luksUUID":
            print(os.getxattr(backing, "user.stub_luks").decode())
        elif sub == "isLuks":
            sys.exit(0 if has_header else 1)
        else:
            assert not has_header
            os.setxattr(backing, "user.stub_luks", args[args.index("--uuid") + 1].encode())
    elif sub == "open":
        backing, name = args[-2:]
        index = ("upms-instance", "upms-verify", "upms-decompress", "upms-diag").index(name)
        device, loop_device = f"253:{index}", f"7:{index}"
        dm = sys_block / f"dm-{index}"
        loop = sys_block / f"loop{index}"
        assert not dm.exists()
        assert not (mapper / name).exists()
        if index == 0:
            assert args[args.index("--key-file") + 1] == str(root / "etc/upms-luks/instance.key")
            prefix = "CRYPT-LUKS2-" + os.getxattr(backing, "user.stub_luks").decode().replace("-", "")
            if "user.stub_fs" in os.listxattr(backing):
                put(dm / "fs", os.getxattr(backing, "user.stub_fs").decode())
        else:
            assert args[args.index("--key-file") + 1] == str(root / "dev/urandom")
            assert args[args.index("--keyfile-size") + 1] == "64"
            assert args[args.index("--cipher") + 1] == "aes-xts-plain64"
            prefix = "CRYPT-PLAIN"
        put(dm / "dm/name", name)
        put(dm / "dm/uuid", prefix + "-" + name)
        put(dm / "dev", device)
        put(loop / "dev", loop_device)
        put(loop / "loop/backing_file", backing + "\n")
        put(loop / "loop/offset", "0\n")
        put(loop / "loop/sizelimit", "0\n")
        (dm / "slaves").mkdir()
        (dm / "slaves" / loop.name).symlink_to(loop)
        sys_devices.mkdir(parents=True, exist_ok=True)
        (sys_devices / device).symlink_to(dm)
        (sys_devices / loop_device).symlink_to(loop)
        put(mapper / name, device)
    elif sub == "close":
        path = mapper / args[1]
        device = path.read_text()
        assert not any(row["maj:min"] == device for row in rows)
        minor = device.split(":")[1]
        shutil.rmtree((sys_devices / device).resolve())
        shutil.rmtree((sys_devices / ("7:" + minor)).resolve())
        (sys_devices / device).unlink()
        (sys_devices / ("7:" + minor)).unlink()
        path.unlink()
    else:
        raise AssertionError(args)
elif program == "fallocate":
    replace_source = root / "replace-source-on-fallocate"
    if replace_source.exists():
        with (root / "upms-luks.sh").open("ab") as source:
            source.write(b"\n# fixture changed the source after verification\n")
        replace_source.unlink()
    with open(args[-1], "r+b") as stream:
        stream.write(bytes(int(args[1].rstrip("G")) * 4096))
elif program in {"mke2fs", "e2fsck"}:
    path = Path(args[-2] if program == "mke2fs" else args[-1])
    fs = (sys_devices / path.read_text()) / "fs"
    if program == "mke2fs":
        value = args[args.index("-U") + 1]
        assert [args[args.index(flag) + 1] for flag in ("-b", "-I", "-i", "-J", "-m", "-t", "-T")] == [
            "4096", "256", "16384", "size=64", "0", "ext4", "default"]
        assert {"64bit", "quota", "project", "metadata_csum"} <= set(args[args.index("-O") + 1].split(","))
        assert Path(os.environ["MKE2FS_CONFIG"]) == root / "shims/mke2fs.conf"
        expected = {"upms-instance": 2093056, "upms-verify": 2097152,
                    "upms-decompress": 1048576, "upms-diag": 1048576}[path.name]
        assert int(args[-1]) == expected
        sparse = root / "format-images" / (path.name + ".img")
        sparse.parent.mkdir(exist_ok=True)
        with sparse.open("wb") as stream:
            stream.truncate(expected * 4096)
        assert not fs.exists()
        put(fs, value)
        if path.name == "upms-instance":
            backing = (sys_block / "loop0/loop/backing_file").read_text().rstrip("\n")
            os.setxattr(backing, "user.stub_fs", value.encode())
    else:
        assert fs.exists()
        if Path(args[-1]).name == "upms-verify" and (root / "writable-slot-ancestor").exists():
            (root / "mnt").chmod(0o777)
elif program == "mount":
    source, target = args[-2:]
    assert not any(row["target"] == target for row in rows)
    rows.append({"target": target, "source": source, "fsroot": "/", "fstype": "ext4",
                 "maj:min": Path(source).read_text()})
    if Path(target).name == "verify" and (root / "second-mount-after").exists():
        rows.append(dict(rows[-1], target=str(root / "other-view")))
    mounts.write_text(json.dumps(rows))
    assert args[:2] == ["-o", "nodev,nosuid,prjquota"]
    name = Path(target).name
    geometry = {"instance": [2040000, 523264, 4096], "verify": [2045000, 524288, 4096],
                "decompress": [1020000, 262144, 4096], "diag": [1020000, 262144, 4096]}
    if name == "instance" and (root / "wrong-mounted-inodes").exists():
        geometry[name][1] -= 1
    os.setxattr(target, "user.stub_geometry", json.dumps(geometry[name]).encode())
    lost = Path(target) / "lost+found"
    lost.mkdir(mode=0o700)
    # This unprivileged shim cannot chown to root. Model the formatter's
    # root:root ownership, separately from the service uid on the fixture.
    os.setxattr(lost, "user.stub_uid_gid", b"0:0")
    if Path(target).name == "verify" and (root / "nonempty-formatter-directory").exists():
        (lost / "recovered").write_text("fixture residue")
    trigger = root / "swap-on-verify-mount"
    if Path(target).name == "verify" and trigger.exists():
        (root / "proc/swaps").write_bytes(trigger.read_bytes())
        trigger.unlink()
    if Path(target).name == "instance":
        target = Path(target)
        offline = target.with_suffix(".offline")
        if offline.exists():
            shutil.rmtree(target)
            offline.rename(target)
            lost = target / "lost+found"
            lost.mkdir(mode=0o700)
            os.setxattr(lost, "user.stub_uid_gid", b"0:0")
elif program == "umount":
    assert any(row["target"] == args[0] for row in rows)
    mounts.write_text(json.dumps([row for row in rows if row["target"] != args[0]]))
    Path(args[0]).chmod(0o755)
    lost = Path(args[0]) / "lost+found"
    if lost.is_dir() and not any(lost.iterdir()):
        lost.rmdir()
    if Path(args[0]).name == "instance":
        for role in ("live", "stage", "custody"):
            path = Path(args[0]) / role
            if path.is_dir():
                path.rmdir()
    else:
        target = Path(args[0])
        shutil.rmtree(target)
        target.mkdir(mode=0o755)
elif program == "systemctl":
    assert args[0] in {"daemon-reload", "enable", "stop", "disable"}
    if args[0] != "daemon-reload":
        assert (root / "etc/systemd/system" / args[1]).is_file()
    if args[0] == "enable":
        put(root / "unit-enabled", "yes")
    elif args[0] == "disable":
        (root / "unit-enabled").unlink(missing_ok=True)
else:
    raise AssertionError(program)
"""

# Keep the frequent read-only queries in the same fixture command interface
# without paying an interpreter startup for every physical re-observation.
OWNER_QUERY_SHIM = r"""#!/bin/bash
set -eu
root=$UPMS_STUB_ROOT
program=${0##*/}
if [[ "$program" != cryptsetup || "$1" = status ]]; then
    printf '%s %s\n' "$program" "$1" >> "$root/commands"
fi
case "$program" in
    cryptsetup)
        if [[ "$1" != status ]]; then exec "$root/shims/driver" cryptsetup "$@"; fi
        kind=PLAIN offset=0 sector_size=512
        case "$2" in
            upms-instance) kind=LUKS2 offset=32768 size=16744448 ;;
            upms-verify) size=16777216 ;;
            upms-decompress|upms-diag) size=8388608 ;;
            *) exit 7 ;;
        esac
        [[ ! -f "$root/wrong-mapping-offset" ]] || offset=1
        [[ ! -f "$root/wrong-mapping-sector-size" ]] || sector_size=4096
        [[ ! -f "$root/wrong-mapping-length" ]] || size=$((size - 8))
        printf 'active\n  type: %s\n  sector size: %s\n  offset: %s sectors\n  size: %s sectors\n' \
            "$kind" "$sector_size" "$offset" "$size"
        if [[ -f "$root/duplicate-mapping-field" ]]; then
            printf '  offset: %s sectors\n' "$offset"
        fi
        ;;
    findmnt)
        mounts='[]'
        if [[ -f "$root/mounts.json" ]]; then
            IFS= read -r mounts < "$root/mounts.json" || [[ -n "$mounts" ]]
        fi
        printf '{"filesystems":%s}\n' "$mounts"
        ;;
    blkid|dumpe2fs)
        path=${!#}
        IFS= read -r device < "$path" || [[ -n "$device" ]]
        fs="$root/sys/dev/block/$device/fs"
        [[ -f "$fs" ]] || exit 2
        IFS= read -r uuid < "$fs" || [[ -n "$uuid" ]]
        if [[ "$program" = blkid ]]; then
            printf 'UUID=%s\nTYPE=ext4\n' "$uuid"
        else
            [[ ! -f "$root/wrong-feature-uuid" ]] || uuid=wrong
            features='64bit dir_index dir_nlink ext_attr extent extra_isize filetype flex_bg has_journal huge_file large_file metadata_csum project quota resize_inode sparse_super'
            [[ ! -f "$root/no-metadata-csum" ]] || features=extents
            [[ ! -f "$root/missing-project-feature" ]] || features=${features/ project / }
            [[ ! -f "$root/missing-64bit-feature" ]] || features=${features#64bit }
            [[ ! -f "$root/extra-ext4-feature" ]] || features+=' orphan_file'
            [[ ! -f "$root/needs-recovery-at-format" ]] || features+=' needs_recovery'
            case "${path##*/}" in
                upms-instance) blocks=2093056 inodes=523264 ;;
                upms-verify) blocks=2097152 inodes=524288 ;;
                upms-decompress|upms-diag) blocks=1048576 inodes=262144 ;;
            esac
            block_size=4096
            [[ ! -f "$root/wrong-block-size" ]] || block_size=2048
            [[ ! -f "$root/wrong-block-count" ]] || blocks=$((blocks - 1))
            printf 'Filesystem UUID: %s\nFilesystem features: %s\n' "$uuid" "$features"
            printf 'Block count: %s\nInode count: %s\nBlock size: %s\n' "$blocks" "$inodes" "$block_size"
            inode_size=256 reserved=0 journal=16384 project_inode=12
            [[ ! -f "$root/wrong-inode-size" ]] || inode_size=128
            [[ ! -f "$root/reserved-blocks" ]] || reserved=1
            [[ ! -f "$root/wrong-journal" ]] || journal=8192
            [[ ! -f "$root/missing-project-inode" ]] || project_inode=0
            printf 'Inode size: %s\nReserved block count: %s\nTotal journal blocks: %s\nProject quota inode: %s\n' \
                "$inode_size" "$reserved" "$journal" "$project_inode"
            if [[ -f "$root/duplicate-ext4-field" ]]; then
                printf 'Inode size: %s\n' "$inode_size"
            fi
        fi
        ;;
    *) exit 3 ;;
esac
"""


R = Path(__file__).resolve().parents[1]
NAMES = ("instance", "verify", "decompress", "diag")
CONTAINING_MOUNT = "1 0 8:1 / / rw - ext4 /dev/fixture rw\n"
COMMANDS = ("cryptsetup", "findmnt", "fallocate", "blkid", "mke2fs", "e2fsck",
            "dumpe2fs", "mount", "umount", "systemctl")
KILLED = -signal.SIGKILL
PUBLISH_CUTS = ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync")
RENAMED = ("after-rename", "after-parent-sync")
FIXTURE_PARENT = Path(os.environ.get("TMPDIR") or "/tmp").resolve()


@unittest.skipIf(os.geteuid() == 0, "owner fixture must run unprivileged")
class OwnerDispatch(unittest.TestCase):
    def test_installed_provision_refuses_before_owner_effects(self):
        script = (R / "ops-draft/upms-luks.sh").read_text()
        embedded = script.split("<<'PYTHON'\n", 1)[1].rsplit("\nPYTHON", 1)[0]
        tree = ast.parse(embedded)
        dispatch = ast.Module([node for node in tree.body if isinstance(node, ast.FunctionDef)
                               and node.name in {"require", "main"}], type_ignores=[])

        def past_early_dispatch(*args):
            raise AssertionError("reached owner initialization")

        namespace = {"STUB": False, "ARGS": ["provision-b0d", "--owner-user", "fixture-owner"],
                     "resource": SimpleNamespace(RLIMIT_CORE=0, getrlimit=past_early_dispatch)}
        exec(compile(dispatch, "fixture owner dispatch", "exec"), namespace)
        with self.assertRaisesRegex(ValueError, "^held: fixture provisioning only$"):
            namespace["main"]()
        for stub, args in ((True, ["--stub", "fixture", "provision-b0d"]), (False, ["open"])):
            with self.subTest(stub=stub, args=args):
                namespace.update(STUB=stub, ARGS=args)
                with self.assertRaisesRegex(AssertionError, "^reached owner initialization$"):
                    namespace["main"]()


class Owner(unittest.TestCase):
    def run(self, result=None):
        # In-process owner calls install pinned modules with distinct protocol types.
        with patch.dict(sys.modules):
            return super().run(result)

    def setUp(self):
        self.addCleanup(os.umask, os.umask(0o022))
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(
            prefix="upms-luks-test-", dir=FIXTURE_PARENT)))
        self.source = self.root / "upms-luks.sh"
        shutil.copyfile(R / "ops-draft/upms-luks.sh", self.source)
        self.source.chmod(0o700)
        self.owner = "fixture-owner"
        self.code = self.root / "usr/local/lib/upms-gateb"
        self.code.mkdir(parents=True)
        for name in ("gateb_protocol.py", "gateb_lock.py"):
            shutil.copyfile(R / "src/upms" / name, self.code / name)
        for name in ("gateb_policy.py", "gateb_storage.py", "gateb_scratch.py",
                     "gateb_project_quota.py", "instance_layout.py"):
            shutil.copyfile(R / "src/upms" / name, self.code / name)
        for name in ("gateb_b0d_lock", "gateb_b0d_launch", "gateb_b0d_close", "gateb_proc", "gateb_host"):
            shutil.copyfile(R / "src/upms" / (name + ".py"), self.code / (name + ".py"))
        shutil.copyfile(R / "tests/gateb_quota_stub.py", self.code / "gateb_quota_stub.py")
        shutil.copyfile(R / "tests/gateb_owner_stub.py", self.code / "gateb_owner_stub.py")
        shim = put(self.root / "shims/driver", OWNER_SHIM)
        shim.chmod(0o700)
        query = put(self.root / "shims/query", OWNER_QUERY_SHIM)
        query.chmod(0o700)
        for command in COMMANDS:
            target = query if command in ("findmnt", "blkid", "dumpe2fs", "cryptsetup") else shim
            (shim.parent / command).symlink_to(target.name)
        profile = put(shim.parent / "mke2fs.conf", "[defaults]\nbase_features = none\n")
        (shim.parent / "formatter.json").write_bytes(storage.encode({
            "binary": "/fixture/mke2fs", "sha256": hashlib.sha256(shim.read_bytes()).hexdigest(),
            "config_sha256": hashlib.sha256(profile.read_bytes()).hexdigest(), "version": "fixture-e2fsprogs-1.46.5",
        }))
        (self.root / "sys/block").mkdir(parents=True)
        (self.root / "dev/mapper").mkdir(parents=True)
        put(self.root / "dev/urandom", "")
        self.boot = put(self.root / "proc/sys/kernel/random/boot_id", BOOT + "\n")
        put(self.root / "proc/self/mountinfo", CONTAINING_MOUNT)
        self.pattern = put(self.root / "proc/sys/kernel/core_pattern", "core.%p\n")
        put(self.root / "proc/swaps", "Filename Type Size Used Priority\n")
        put(self.root / "sys/power/state", "freeze mem\n")
        put(self.root / "sys/power/resume", "0:0\n")
        put(self.root / "sys/kernel/kexec_crash_loaded", "0\n")
        self.ready = self.root / "run/upms-luks/ready"
        self.public = self.root / "etc/upms-luks.d"
        self.manifest = self.public / "manifest.tsv"
        self.serials = self.public / "serials.tsv"
        self.storage_record = self.public / storage.RECORD
        self.journal = self.public / "publication.json"
        self.state = self.root / "etc/upms-luks/owner-v8.json"
        self.trace = self.root / "trace"
        self.commands = self.root / "commands"
        self.store = self.root / "var/lib/upms-luks"
        self.key = self.state.with_name("instance.key")
        self.unit = self.root / "etc/systemd/system/upms-luks.service"
        self.installed = self.root / "usr/local/sbin/upms-luks"

    def invoke(self, *args, status=0, reason="", cut=None, installed=False, sync_fault=None):
        if cut:
            put(self.root / "kill", f"{cut} 1\n")
        if sync_fault:
            put(self.root / "sync-fault", sync_fault + "\n")
        if args == ("setup",):
            digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
            args = (*args, "--expect-sha256", digest)
        if installed:
            self.assertEqual(args, ("open",))
            command = self.boot_entry()
        else:
            source = self.source
            if args[0] in {"setup", "open", "teardown", "authorize"}:
                args = (*args, "--owner-user", self.owner)
            command = ["/bin/bash", source, "--stub", self.root, *args]
        result = subprocess.run(command, capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, status, (args, cut, result.stdout, result.stderr))
        self.assertIn(reason, result.stderr)
        if cut or sync_fault:
            self.assertFalse((self.root / ("kill" if cut else "sync-fault")).exists())
        return result

    def boot_entry(self):
        path, *entry = shlex.split(next(row.removeprefix("ExecStart=")
                                       for row in self.unit.read_text().splitlines()
                                       if row.startswith("ExecStart=")))
        return ["/bin/bash", self.root / path.lstrip("/"), "--stub", self.root, *entry]

    def read(self):
        return host.parse_manifest(self.manifest.read_bytes())

    def trace_rows(self):
        return self.trace.read_text().splitlines()

    def ledger(self, records=(), policy=()):
        put(self.public / "instance.tsv", "instance-a\t/external/ledger.json\n")
        def rows(chain):
            return [json.loads(model.encode_record(row)) for row in chain]
        return put(self.root / "external/ledger.json", json.dumps({
            "ledger": rows(records), "ledger_expected_tail": records[-1].digest if records else model.ZERO,
            "policy": rows(policy), "policy_expected_tail": policy[-1].digest if policy else model.ZERO,
        }))

    def reboot(self, *, keep=()):
        self.boot.write_text(fs_uuid(80) + "\n")
        self.ready.unlink(missing_ok=True)
        for index, name in enumerate(NAMES):
            if name not in keep:
                (self.root / f"dev/mapper/upms-{name}").unlink(missing_ok=True)
                for path in (f"sys/block/dm-{index}", f"sys/block/loop{index}"):
                    shutil.rmtree(self.root / path, ignore_errors=True)
                for path in (f"sys/dev/block/253:{index}", f"sys/dev/block/7:{index}"):
                    (self.root / path).unlink(missing_ok=True)
        self.unmount_observation(*(name for name in NAMES if name not in keep))

    def unmount_observation(self, *names):
        path = self.root / "mounts.json"
        if path.exists():
            rows = json.loads(path.read_text())
            path.write_text(json.dumps([row for row in rows if Path(row["target"]).name not in names]))
        for name in names:
            target = self.root / "mnt/upms" / name
            if target.exists():
                target.chmod(0o755)
                shutil.rmtree(target / "lost+found", ignore_errors=True)
                if name == "instance":
                    # Preserve persistent contents across a simulated reboot.
                    target.rename(target.with_suffix(".offline"))
                    target.mkdir(mode=0o755)
                else:
                    shutil.rmtree(target)
                    target.mkdir(mode=0o755)

    def seed_interrupted_open(self):
        state = json.loads(self.state.read_text())
        item = state["volumes"]["verify"][-1]
        item["step"] = "opening"
        state["phase"] = "booting"
        self.state.write_text(json.dumps(state, sort_keys=True, separators=(",", ":")) + "\n")
        lines = self.manifest.read_text().splitlines(keepends=True)
        replacement = f"opening\tverify\t{item['number']}\t{item['fs']}\t{BOOT}\tyes\tno\n"
        self.manifest.write_text("".join(replacement if row.startswith("cur\tverify\t") else
                                        row.replace("\tready\n", "\tbooting\n")
                                        if row.startswith("boot_state\t") else row for row in lines))
        self.ready.unlink()
        # This control represents an opening before the current boot's S6.
        self.storage_record.unlink(missing_ok=True)
        return item["fs"]

    def snapshot_files(self):
        return {path: path.read_bytes() for path in
                (self.manifest, self.serials, self.ready, self.state, self.trace, self.journal, self.storage_record)
                if path.exists()}

    def restore_files(self, saved):
        self.journal.unlink(missing_ok=True)
        if self.storage_record not in saved:
            self.storage_record.unlink(missing_ok=True)
        for path, data in saved.items():
            path.write_bytes(data)
        if self.journal in saved:
            self.journal.chmod(0o600)

    def assert_no_close(self):
        self.assertFalse(any(row.startswith(("cryptsetup close", "umount "))
                             for row in self.commands.read_text().splitlines()))

    def assert_teardown_held(self, reason):
        before = self.snapshot_files()
        backings = {path: path.stat().st_ino for path in self.store.glob("*.img")}
        self.assertTrue(backings)
        self.invoke("teardown", status=1, reason=reason)
        self.assertEqual(self.snapshot_files(), before)
        self.assertEqual({path: path.stat().st_ino for path in self.store.glob("*.img")}, backings)
        self.assert_no_close()

    def assert_torn_or_complete(self, command, reason=None, *, installed=False):
        if reason:
            self.invoke(command, installed=installed, status=1, reason=reason)
            self.assertFalse(self.ready.exists())
        else:
            self.invoke(command, installed=installed)
            self.assertEqual(self.invoke("status").stdout.strip(), "current")

    def assert_owner_steps(self, *operations):
        events = self.trace_rows()
        for operation in operations:
            plan, apply, observe = (events.index(f"{phase}-{operation}")
                                    for phase in ("plan", "validate", "observe"))
            self.assertLess(plan, apply, operation)
            self.assertLess(apply, observe, operation)

    def proc_sample(self, **fields):
        path = self.root / "proc/fixture-sample.json"
        if fields:
            put(path, json.dumps(fields))
        else:
            path.unlink(missing_ok=True)

    def mount_ids(self, paths):
        put(self.root / "proc/fixture-mount-ids.json", json.dumps(paths))

    def assert_scratch_hold(self, args, reason):
        saved = self.snapshot_files()
        result = self.invoke(*args, status=1, reason=reason)
        self.assertEqual(result.stderr.strip(), "upms-luks: " + reason)
        self.assertEqual(self.snapshot_files(), saved)

    def assert_setup_mount_hold(self, reason, *, mounted=False, opening=True, before_instance=False):
        result = self.invoke("setup", status=1, reason=reason)
        self.assertEqual(result.stderr.strip(), "upms-luks: " + reason)
        state = json.loads(self.state.read_text())
        if before_instance:
            self.assertEqual(state["backings"], {})
            self.assertTrue(all(not items for items in state["volumes"].values()))
            self.assertFalse(self.commands.exists())
            self.assertFalse(self.ready.exists())
            self.assertFalse(self.storage_record.exists())
            return
        scratch = state["volumes"]["verify"]
        trace = self.trace_rows()
        rows = json.loads((self.root / "mounts.json").read_text())
        self.assertEqual(any(Path(row["target"]).name == "verify" for row in rows), mounted)
        self.assertEqual(scratch[0]["step"], "opening" if opening else "reserved")
        self.assertEqual(bool(scratch[0].get("mount_intent")), mounted)
        self.assertEqual("mount-intent-verify" in trace, mounted)
        self.assertNotIn("mounted-verify", trace)
        self.assertFalse(self.journal.exists())
        self.assertFalse(self.ready.exists())
        self.assertFalse(self.storage_record.exists())
        self.assertTrue(self.serials.exists())
        self.assertIn("opening\tverify\t", self.manifest.read_text())

    def test_R13_U1_adopt_enrolled_legacy_with_absent_and_empty_parent(self):
        self.stopped_live_fixture()
        self.invoke("authorize", "enrollment-a")
        line = self.read().enrollment
        self.ledger((model._record("enrolled", 0, line[:4], model.ZERO),))
        self.invoke("activate")
        saved = self.snapshot_files()
        self.invoke("open", installed=True)
        put(self.root / "upms-alloc/cgroup.events", "populated 0\nfrozen 0\n")
        self.invoke("open", installed=True)
        self.assertEqual(self.snapshot_files(), saved)

    def test_R13_U3_adopt_holds_each_reference_until_drain(self):
        self.invoke("setup")
        self.invoke("open")
        for ref in ("fd", "cwd", "root", "exe", "map"):
            with self.subTest(ref=ref):
                self.proc_sample(ref=ref)
                self.assert_scratch_hold(("open",), "scratch_last_use_unproved")
                self.proc_sample()
                self.invoke("open")

    def test_R13_setup_adoption_checks_last_use(self):
        self.invoke("setup")
        self.proc_sample(ref="cwd")
        self.assert_scratch_hold(("setup",), "scratch_last_use_unproved")
        self.proc_sample()
        self.invoke("setup")

    def test_R13_unsealed_enrollment_checks_last_use(self):
        self.stopped_live_fixture()
        events = put(self.root / "upms-alloc/cgroup.events", "populated 0\n")
        for args in (("authorize", "enrollment-a"), ("activate",)):
            with self.subTest(action=args[0]):
                for sample in ({"ref": "fd"}, {"root": "different"}, {"namespace": "different"}):
                    self.proc_sample(**sample)
                    self.assert_scratch_hold(args, "scratch_last_use_unproved")
                self.proc_sample()
                events.write_text("populated 1\n")
                self.assert_scratch_hold(args, "scratch_last_use_unproved")
                events.write_text("populated 0\n")
                self.invoke(*args)
                line = self.read().enrollment
                if args[0] == "authorize":
                    self.assertEqual(line[-1], "pending")
                    self.ledger((model._record("enrolled", 0, line[:4], model.ZERO),))
                else:
                    self.assertEqual(line[-1], "active")

    def test_R13_unsealed_enrollment_rechecks_last_use_during_validation(self):
        self.stopped_live_fixture()
        with patch.dict(sys.modules):
            tool, _, _ = self.fixture_tool()
            point = tool.point

            def add_reference(label):
                point(label)
                if label == "plan-authorize_first_enrollment":
                    self.proc_sample(ref="fd")

            tool.point = add_reference
            before = self.snapshot_files()
            with self.assertRaisesRegex(ValueError, "^scratch_last_use_unproved$"):
                tool.locked("authorize", ["enrollment-a"])
        self.assertEqual(self.trace_rows()[-1], "plan-authorize_first_enrollment")
        before.pop(self.trace)
        self.assertEqual({path: data for path, data in self.snapshot_files().items() if path != self.trace}, before)
        self.proc_sample()
        self.invoke("authorize", "enrollment-a")

    def test_R13_U4_adopt_requires_positive_work_parent(self):
        self.invoke("setup")
        events = put(self.root / "upms-alloc/cgroup.events", "populated 0\n")
        self.invoke("open")
        events.write_text("populated 1\n")
        self.assert_scratch_hold(("open",), "scratch_last_use_unproved")
        events.write_text("populated 0\n")
        events.chmod(0)
        self.assert_scratch_hold(("open",), "scratch_last_use_unproved")
        events.chmod(0o644)
        parent = events.parent
        alternate = parent.with_name("other-parent")
        parent.rename(alternate)
        parent.symlink_to(alternate)
        self.assert_scratch_hold(("open",), "scratch_last_use_unproved")
        parent.unlink()
        alternate.rename(parent)
        self.invoke("open")

    def test_R13_U5_adopt_refuses_unnamed_owner_descriptor(self):
        self.invoke("setup")
        self.invoke("open")
        self.proc_sample(ref="owner-fd")
        self.assert_scratch_hold(("open",), "scratch_last_use_unproved")

    def seal_owner_fixture(self):
        put(self.public / "gate-b-enable", "disabled\n")
        command = ["/bin/bash", self.source, "--stub", self.root, "provision-b0d",
                   "--owner-user", self.owner]
        result = subprocess.run(command, capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.ready.with_name("lifecycle.lock").chmod(0)
        put(self.public / "gate-b-enable", "enabled\n")
        return put(self.root / "upms-alloc/cgroup.events", "populated 0\n")

    def test_R13_U6_sealed_routes_borrow_use_and_prove_last_use(self):
        self.stopped_live_fixture()
        events = self.seal_owner_fixture()
        for args in (("authorize", "enrollment-a"), ("activate",)):
            with self.subTest(action=args[0]):
                # The owner command is a different process from the use-only holder.
                for name in NAMES[1:]:
                    with self.subTest(use=name):
                        use = self.ready.with_name("b0d") / f"use-scratch:{name}"
                        with use.open("r+b") as holder:
                            fcntl.lockf(holder, fcntl.LOCK_EX)
                            self.assert_scratch_hold(args, "b0d_lock_busy")
                            if name == "verify":
                                self.assert_scratch_hold(("open",), "held: B-0d owner operation deferred")
                                self.assertEqual(self.invoke("status").stdout.strip(), "current")
                for ref in ("map", "root"):
                    self.proc_sample(ref=ref)
                    self.assert_scratch_hold(args, "b0d_last_use_unproved")
                self.proc_sample()
                events.write_text("populated 1\n")
                self.assert_scratch_hold(args, "b0d_parent_populated")
                events.write_text("populated 0\n")
                self.invoke(*args)
                line = self.read().enrollment
                if args[0] == "authorize":
                    self.assertEqual(line[-1], "pending")
                    self.ledger((model._record("enrolled", 0, line[:4], model.ZERO),))
                else:
                    self.assertEqual(line[-1], "active")

    def test_R13_enrollment_rechecks_use_tokens_after_checker(self):
        self.stopped_live_fixture()
        self.seal_owner_fixture()
        token_path = self.ready.with_name("b0d") / "use-scratch:diag"
        before = self.snapshot_files()
        with patch.dict(sys.modules):
            tool, _, _ = self.fixture_tool()
            check = tool.check_setup_layout

            def invalidate_use(**kwargs):
                proof = check(**kwargs)
                if self.trace_rows()[-1] == "plan-authorize_first_enrollment":
                    token_path.chmod(0)
                return proof

            tool.check_setup_layout = invalidate_use
            mode = stat.S_IMODE(token_path.stat().st_mode)
            try:
                with self.assertRaisesRegex(ValueError, "^b0d_lock_identity_unproved$"):
                    tool.locked("authorize", ["enrollment-a"])
            finally:
                token_path.chmod(mode)
        self.assertEqual(self.trace_rows()[-1], "plan-authorize_first_enrollment")
        after = self.snapshot_files()
        before.pop(self.trace)
        after.pop(self.trace)
        self.assertEqual(after, before)
        self.invoke("authorize", "enrollment-a")

    def test_R13_adoption_rechecks_O_after_readiness_and_measurement(self):
        self.invoke("setup")
        lock_path = self.ready.with_name("lifecycle.lock")
        before = self.snapshot_files()
        for boundary in ("readiness", "measurement"):
            with self.subTest(boundary=boundary), patch.dict(sys.modules):
                tool, _, _ = self.fixture_tool()
                observe = tool.observe_readiness
                measure = tool.measure_storage
                adopt = tool.adopt_scratch
                policy = tool.policy
                after_policy = False
                after_ready = False
                measured = []

                def pass_policy(*args, **kwargs):
                    nonlocal after_policy
                    policy(*args, **kwargs)
                    after_policy = True

                def readiness():
                    nonlocal after_ready
                    result = observe()
                    if not after_policy:  # Policy observes readiness as part of its own snapshot.
                        return result
                    self.assertEqual(result.status, "current", result.reason)
                    after_ready = True
                    if boundary == "readiness":
                        lock_path.chmod(0o666)
                    return result

                def storage(name, *args, **kwargs):
                    if after_ready:
                        measured.append(name)
                    return measure(name, *args, **kwargs)

                def walk():
                    adopt()
                    if boundary == "measurement":
                        lock_path.chmod(0o666)

                tool.observe_readiness = readiness
                tool.measure_storage = storage
                tool.adopt_scratch = walk
                tool.policy = pass_policy
                try:
                    with self.assertRaisesRegex(ValueError, "^untrusted lifecycle lock$"):
                        tool.locked("open", [])
                finally:
                    lock_path.chmod(0o644)
                self.assertEqual(measured, ["instance"] if boundary == "measurement" else [])
                self.assertEqual(self.snapshot_files(), before)
        self.invoke("open")

    def test_R13_U7_teardown_holds_before_withdraw(self):
        self.invoke("setup")
        self.proc_sample(ref="fd")
        self.assert_scratch_hold(("teardown",), "scratch_last_use_unproved")
        self.assert_no_close()
        self.proc_sample()
        self.invoke("teardown")
        self.assertFalse(self.ready.exists())
        self.assertFalse(self.manifest.exists())

    def test_R13_teardown_drops_scratch_pins_before_unmount(self):
        for retry in (False, True):
            with self.subTest(retry=retry), patch.dict(sys.modules):
                self.setUp()
                self.invoke("setup")
                if retry:
                    self.invoke("teardown", status=KILLED, cut="teardown-intent")
                tool, _, _ = self.fixture_tool()
                observed = tool.observe_directory
                cmd = tool.cmd
                pins = {}
                checked = []

                def observe(name, *args, **kwargs):
                    result = observed(name, *args, **kwargs)
                    if name != "instance":
                        target = tool.mounts / name
                        pins[target] = tool.dir_pins[target]
                    return result

                def check_unmount(program, *args, **kwargs):
                    if program == "umount" and not checked:
                        self.assertEqual({path.name for path in pins}, set(NAMES[1:]))
                        for target, fd in pins.items():
                            try:
                                info = os.fstat(fd)
                            except OSError as error:
                                self.assertEqual(error.errno, errno.EBADF)
                            else:
                                self.assertFalse(os.path.samestat(info, target.stat()),
                                                 f"pin open at unmount: {target.name}")
                        checked.append(args[-1].name)
                    return cmd(program, *args, **kwargs)

                tool.observe_directory = observe
                tool.cmd = check_unmount
                tool.locked("teardown", [])
                self.assertEqual(checked, ["instance"])

    def test_R13_teardown_reproves_last_use_at_every_retry_cut(self):
        cuts = ["validate-never-enrolled-teardown", "teardown-withdraw-before-unlink",
                "teardown-withdraw-after-unlink", "teardown-withdraw-after-parent-sync", "teardown-withdraw",
                *(f"teardown-intent-state-{cut}" for cut in PUBLISH_CUTS), "teardown-intent-state",
                "teardown-intent"]
        for name in NAMES:
            cuts.extend((f"teardown-{name}-unmounted", f"teardown-{name}-closed", f"teardown-remove-{name}"))
        cuts.extend(("teardown-unit-stopped", "teardown-unit-disabled", "teardown-unit-removed",
                     "teardown-unit-reloaded"))
        cuts.extend(f"teardown-removed-{path.name}" for path in
                    (self.installed, self.key, self.ready, self.manifest, self.serials, self.journal,
                     self.storage_record))
        for cut in (*cuts, "teardown-complete"):
            with self.subTest(cut=cut):
                self.setUp()
                self.invoke("setup")
                self.invoke("teardown", status=KILLED, cut=cut)
                self.commands.write_text("")
                if self.state.exists():
                    backing_ids = {path: path.stat().st_ino for path in self.store.iterdir()}
                    for sample in ({"ref": "fd"}, {"namespace": "different"}):
                        if "ref" in sample and not any((self.root / "dev/mapper" / f"upms-{name}").exists()
                                                       for name in NAMES[1:]):
                            continue  # No surviving scratch device can be referenced.
                        self.proc_sample(**sample)
                        self.assert_scratch_hold(("teardown",), "scratch_last_use_unproved")
                        self.assert_no_close()
                        self.assertEqual({path: path.stat().st_ino for path in self.store.iterdir()}, backing_ids)
                    self.proc_sample()
                    self.invoke("teardown")
                else:
                    self.assertEqual(cut, "teardown-complete")
                    self.invoke("teardown", status=1, reason="held: owner history missing")
                    self.assert_no_close()
                self.assertFalse(any(self.store.iterdir()))
                self.assertFalse(any((self.root / "dev/mapper").iterdir()))
                self.assertEqual(json.loads((self.root / "mounts.json").read_text()), [])
                self.assertFalse(any(path.exists() for path in (self.state, self.ready, self.manifest,
                                                               self.serials, self.storage_record, self.unit)))

    def test_R13_teardown_retry_rejects_mapper_left_without_backing(self):
        self.invoke("setup")
        self.invoke("teardown", status=KILLED, cut="teardown-remove-verify")
        dm_name = put(self.root / "sys/block/dm-1/dm/name", "upms-verify\n")
        self.commands.write_text("")
        self.assert_scratch_hold(("teardown",), "scratch_last_use_unproved")
        self.assert_no_close()
        self.assertTrue((self.store / "decompress.img").is_file())
        shutil.rmtree(dm_name.parents[1])
        self.invoke("teardown")

    def test_R13_teardown_loop_checks_for_mapper_after_retry_proof(self):
        self.invoke("setup")
        self.invoke("teardown", status=KILLED, cut="teardown-remove-instance")
        before = self.snapshot_files()
        tool, _, _ = self.fixture_tool()
        check = tool.check_setup_layout
        node = self.root / "dev/mapper/upms-instance"

        def leave_mapper(*args, **kwargs):
            check(*args, **kwargs)
            put(node, "253:0\n")

        with (patch.object(tool, "check_setup_layout", side_effect=leave_mapper),
              self.assertRaisesRegex(ValueError, "^held: missing backing for mapper: instance$")):
            tool.locked("teardown", [])
        self.assertEqual(self.snapshot_files(), before)
        self.assertTrue((self.store / "verify.img").is_file())
        node.unlink()
        self.invoke("teardown")

    def test_R13_teardown_retry_rejects_mount_without_mapper_or_backing(self):
        self.invoke("setup")
        mounts = self.root / "mounts.json"
        row = next(row for row in json.loads(mounts.read_bytes()) if Path(row["target"]).name == "instance")
        self.invoke("teardown", status=KILLED, cut="teardown-remove-instance")
        remaining = json.loads(mounts.read_bytes())
        mounts.write_text(json.dumps([*remaining, row]))
        self.commands.write_text("")
        self.assert_scratch_hold(("teardown",), "wrong, stacked or shared mount: instance")
        self.assert_no_close()
        self.assertTrue((self.store / "verify.img").is_file())
        mounts.write_text(json.dumps(remaining))
        self.invoke("teardown")

    def test_R13_U8_legacy_guard_refuses_seal_and_legacy_uses_no_b0d_token(self):
        self.invoke("setup")
        self.assertFalse(self.ready.with_name("b0d").exists())
        self.invoke("open")
        self.assertFalse(self.ready.with_name("b0d").exists())
        self.seal_owner_fixture()
        tool, _, _ = self.fixture_tool()
        before = self.snapshot_files()
        tool.owner = os.geteuid()
        tool.state = json.loads(self.state.read_text())
        tool.run_locked = lambda *_: tool.legacy_last_use()
        tool.store_fd = os.open(self.store, os.O_RDONLY | os.O_DIRECTORY)
        with patch.dict(sys.modules):
            tool.bind_scratch()
            with self.assertRaisesRegex(ValueError, "^scratch_last_use_unproved$"):
                tool.locked("status", [])
        self.assertEqual(self.snapshot_files(), before)

    def test_R13_legacy_guard_requires_installed_cgroup_anchor(self):
        self.invoke("setup")
        put(self.root / "sys/fs/cgroup/user.slice/service/upms-alloc/cgroup.events", "populated 1\n")
        self.invoke("open")  # The STUB contract interprets the fixture's own parent only.
        with patch.dict(sys.modules):
            tool, _, _ = self.fixture_tool()
            original = tool.legacy_last_use
            namespace = type(tool).legacy_last_use.__globals__

            def fixture_input(method):
                def run(*args, **kwargs):
                    with patch.dict(namespace, STUB=True):
                        return method(*args, **kwargs)
                return run

            for method in ("scratch_devices", "mount_state", "observe_directory", "scratch_references", "mount_id"):
                setattr(tool, method, fixture_input(getattr(tool, method)))

            def installed_guard():
                with patch.dict(namespace, STUB=False):
                    return original()

            tool.legacy_last_use = installed_guard
            before = self.snapshot_files()
            with self.assertRaisesRegex(ValueError, "^scratch_work_parent_unbound$"):
                tool.locked("open", [])
            self.assertEqual(self.snapshot_files(), before)

    def test_R13_U9_mount_propagation_uses_exact_containing_mount(self):
        hold = "scratch_slot_second_view: prepare a private mount containing the scratch slots"
        for tags, peer, expected in (("", False, None), ("master:9 ", False, None),
                                     ("shared:7 ", False, hold), ("shared:7 ", True, hold),
                                     ("master:9 shared:7 ", False, hold),
                                     ("master:9 shared:7 ", True, hold),
                                     ("missing", False, hold), ("unreadable", False, hold),
                                     ("duplicate", False, hold)):
            with self.subTest(tags=tags, peer=peer):
                self.setUp()
                info = self.root / "proc/self/mountinfo"
                row = "1 0 8:1 / / rw {}- ext4 /dev/fixture rw\n"
                unrelated = "2 0 8:1 /peer /other rw shared:7 - ext4 /dev/fixture rw\n"
                if tags == "unreadable":
                    info.chmod(0)
                elif tags == "missing":
                    info.write_text(unrelated)
                elif tags == "duplicate":
                    info.write_text(row.format("") * 2)
                else:
                    info.write_text(row.format(tags) + (unrelated if peer else ""))
                if expected is None:
                    self.invoke("setup")
                    self.assertIn("mounted-verify", self.trace_rows())
                else:
                    self.assert_setup_mount_hold(expected, before_instance=True)

    def test_R13_containing_mount_id_is_read_from_slot(self):
        hold = "scratch_slot_second_view: prepare a private mount containing the scratch slots"
        for shared in (1, 2):
            with self.subTest(shared=shared):
                self.setUp()
                put(self.root / "proc/self/mountinfo", "".join(
                    f"{number} {parent} 8:1 / {target} rw {'shared:7 ' if number == shared else ''}"
                    "- ext4 /dev/fixture rw\n"
                    for number, parent, target in ((1, 0, "/"), (2, 1, "/mnt/upms"))))
                # The fixture marks the slot directory as part of mount 2 too.
                mounts = {"mnt/upms": 2}
                for name in NAMES[1:]:
                    slot = self.root / "mnt/upms" / name
                    slot.mkdir(parents=True)
                    mounts[str(slot.relative_to(self.root))] = 2
                self.mount_ids(mounts)
                if shared == 1:
                    self.invoke("setup")
                else:
                    self.assert_setup_mount_hold(hold, before_instance=True)

    def test_R13_U10_slot_and_ancestor_aliases_hold(self):
        self.invoke("setup")
        self.assertIn("mounted-verify", self.trace_rows())
        for target in ("mnt/upms/verify", "mnt/upms"):
            with self.subTest(target=target):
                self.setUp()
                path = self.root / target
                path.mkdir(parents=True)
                path.with_name(path.name.swapcase()).symlink_to(path)
                self.assert_setup_mount_hold("scratch_slot_second_name", before_instance=True)

    def test_R13_U11_service_root_and_namespace_before_mount_and_adoption(self):
        cases = ({"root": "different"}, {"root": "unreadable"},
                 {"namespace": "different"}, {"namespace": "unreadable"})
        self.invoke("setup")
        self.invoke("open")
        for case in cases:
            with self.subTest(case=case, route="open"):
                self.proc_sample(**case)
                self.assert_scratch_hold(("open",), "scratch_last_use_unproved")
                self.proc_sample()
        for case in cases:
            with self.subTest(case=case, route="setup"):
                self.setUp()
                self.proc_sample(**case)
                self.invoke("setup", status=1, reason="scratch_last_use_unproved")
                state = json.loads(self.state.read_text())
                self.assertEqual(state["backings"], {})
                self.assertEqual(state["volumes"]["verify"], [])
                self.assertFalse(self.commands.exists())
                self.assertFalse(self.ready.exists())
                self.assertFalse(self.storage_record.exists())

    def test_R13_later_boot_open_checks_root_and_namespace(self):
        self.invoke("setup")
        self.reboot()
        self.commands.write_text("")
        for sample in ({"root": "different"}, {"namespace": "unreadable"}):
            with self.subTest(sample=sample):
                self.proc_sample(**sample)
                self.assert_scratch_hold(("open",), "scratch_last_use_unproved")
                self.assertNotIn("cryptsetup open", self.commands.read_text())
        self.proc_sample()
        self.invoke("open")

    def test_R13_root_mount_id_is_part_of_identity(self):
        self.invoke("setup")
        self.invoke("open")
        self.proc_sample(root="different")
        path = "proc/self/alternate-root"
        self.mount_ids({path: 1})
        with patch.dict(sys.modules):
            tool, _, _ = self.fixture_tool()
            bind = tool.bind_scratch

            def bind_with_same_root_inode():
                bind()
                common = os.stat(self.root / "proc/self/path-root")
                different = os.stat(self.root / path)
                identity = tool.proc.identity
                tool.proc.identity = lambda info: identity(common if os.path.samestat(info, different) else info)

            tool.bind_scratch = bind_with_same_root_inode
            # Model a bind mount of the same root object with a different mount ID.
            tool.locked("open", [])
            self.mount_ids({path: 2})
            before = self.snapshot_files()
            with self.assertRaisesRegex(ValueError, "^scratch_last_use_unproved$"):
                tool.locked("open", [])
            self.assertEqual(self.snapshot_files(), before)

    def test_R13_U12_empty_and_owner_controlled_slot(self):
        self.invoke("setup")
        self.assertIn("mounted-verify", self.trace_rows())
        for case in ("link", "slot-mode", "ancestor-mode"):
            with self.subTest(case=case):
                self.setUp()
                slot = self.root / "mnt/upms/verify"
                slot.mkdir(parents=True)
                if case == "link":
                    outside = put(self.root / "outside", "fixture\n")
                    (slot / "link").symlink_to(outside)
                    (self.root / "outside-link").symlink_to(slot / "link")
                    expected = "nonempty mount slot: verify; stop the service before emptying it"
                elif case == "slot-mode":
                    slot.chmod(0o777)
                    expected = f"unexpected owner, type or mode: {slot}"
                else:
                    put(self.root / "writable-slot-ancestor", "")
                    expected = "held: untrusted directory in owner path"
                # The formatter shim changes the ancestor after the early check.
                self.assert_setup_mount_hold(expected, before_instance=case != "ancestor-mode")
                if case == "link":
                    self.assertEqual((self.root / "outside-link").read_bytes(), b"fixture\n")

    def test_R13_slot_checks_ancestor_owner_and_installed_filesystem(self):
        with patch.dict(sys.modules):
            tool, _, _ = self.fixture_tool()
            tool.bind_scratch()
            target = self.root / "mnt/upms/verify"
            target.mkdir(parents=True)
            alien = target.parent.stat()
            namespace = type(tool).scratch_slot.__globals__
            mount_id = namespace["owner_stub"].mount_id
            tool.mount_id = lambda fd: mount_id(self.root, fd)
            info = self.root / "proc/self/mountinfo"

            class FixtureOS:
                def __init__(self, foreign_owner):
                    self.foreign_owner = foreign_owner

                def __getattr__(self, name):
                    return getattr(os, name)

                def open(self, path, *args, **kwargs):
                    return os.open(self_root if path == "/" else path, *args, **kwargs)

                def fstat(self, fd):
                    observed = os.fstat(fd)
                    if self.foreign_owner and os.path.samestat(observed, alien):
                        return SimpleNamespace(st_uid=observed.st_uid + 1, st_mode=observed.st_mode)
                    return observed

            self_root = self.root
            for name, foreign_owner, fs, reason in (
                    ("verify", False, "ext4", None), ("verify", True, "ext4", "held: untrusted directory in owner path"),
                    ("verify", False, "tmpfs", "scratch_slot_second_name"),
                    ("vérify", False, "ext4", "scratch_slot_second_name")):
                with self.subTest(name=name, foreign_owner=foreign_owner, filesystem=fs):
                    slot = target.with_name(name)
                    slot.mkdir(exist_ok=True)
                    info.write_text(CONTAINING_MOUNT.replace("ext4", fs))
                    with patch.dict(namespace, STUB=False, os=FixtureOS(foreign_owner)), ExitStack() as held:
                        if reason:
                            with self.assertRaisesRegex(ValueError, f"^{reason}$"):
                                tool.scratch_slot(slot, held)
                        else:
                            tool.scratch_slot(slot, held)

    def test_R13_slot_refusals_can_be_repaired_and_retried(self):
        for action in ("setup", "open"):
            for name, defect in (("instance", "nonempty"), *((name, "shared") for name in NAMES[1:])):
                with self.subTest(action=action, name=name, defect=defect):
                    self.setUp()
                    if action == "open":
                        self.invoke("setup")
                        self.reboot()
                    target = self.root / "mnt/upms" / name
                    target.mkdir(parents=True, exist_ok=True)
                    if defect == "shared":
                        fault = self.root / "proc/self/mountinfo"
                        self.mount_ids({str(target.relative_to(self.root)): 2})
                        fault.write_text(CONTAINING_MOUNT
                                         + f"2 1 8:1 / /mnt/upms/{name} rw shared:7 - ext4 /dev/fixture rw\n")
                        reason = "scratch_slot_second_view: prepare a private mount containing the scratch slots"
                    else:
                        fault = put(target / "entry", "")
                        reason = f"nonempty mount slot: {name}"
                    self.commands.write_text("")
                    self.invoke(action, status=1, reason=reason)
                    self.assertFalse(any((self.root / "dev/mapper").iterdir()))
                    commands = self.commands.read_text()
                    self.assertNotIn("cryptsetup open", commands)
                    self.assertNotIn("cryptsetup luksFormat", commands)
                    state = json.loads(self.state.read_bytes())
                    instance = state["volumes"]["instance"]
                    if action == "setup":
                        if defect == "shared":
                            self.assertEqual(state["backings"], {})
                            self.assertEqual(instance, [])
                        else:
                            self.assertEqual(instance[0]["step"], "reserved")
                    else:
                        self.assertNotIn("reopen_boot", instance[0])
                        if defect == "shared":
                            self.assertEqual(state["boot"], BOOT)
                    self.assertFalse(self.ready.exists())
                    if defect == "shared":
                        self.mount_ids({})
                        fault.write_text(CONTAINING_MOUNT)
                    else:
                        fault.unlink()
                    self.invoke(action)
                    self.assertEqual(self.invoke("status").stdout.strip(), "current")
                    if action == "setup":
                        self.invoke("teardown")

    def fixture_setup(self):
        (self.root / "run").mkdir()
        tool, _, _ = self.fixture_tool()
        namespace = type(tool).locked.__globals__
        tool.account = namespace["owner_account"](self.owner, self.root)
        tool.owner, tool.group = os.getuid(), os.getgid()
        tool.requests = self.root / "requests"
        tool.install_bytes = self.source.read_bytes()
        return tool, ["--expect-sha256", hashlib.sha256(tool.install_bytes).hexdigest()]

    def test_R13_scratch_slot_checked_again_before_opening_intent(self):
        for name in NAMES[1:]:
            with self.subTest(name=name), patch.dict(sys.modules):
                self.setUp()
                tool, args = self.fixture_setup()
                point = tool.point
                entry = self.root / "mnt/upms" / name / "late-entry"

                def add_entry(label):
                    point(label)
                    if label == "plan-record_open_intent" and tool.active(name):
                        put(entry, "")

                tool.point = add_entry
                reason = f"nonempty mount slot: {name}; stop the service before emptying it"
                with self.assertRaisesRegex(ValueError, f"^{reason}$"):
                    tool.locked("setup", args)
                state = json.loads(self.state.read_bytes())
                self.assertEqual(state["volumes"][name][0]["step"], "reserved")
                self.assertFalse((self.root / "dev/mapper" / f"upms-{name}").exists())
                entry.unlink()
                self.invoke("setup")

    def test_R13_slot_is_checked_again_after_mapping_open(self):
        for name in ("instance", "verify"):
            with self.subTest(name=name), patch.dict(sys.modules):
                self.setUp()
                tool, args = self.fixture_setup()
                cmd = tool.cmd

                def add_entry(program, *args, **kwargs):
                    result = cmd(program, *args, **kwargs)
                    if program == "cryptsetup" and args[0] == "open" and args[-1] == f"upms-{name}":
                        put(self.root / "mnt/upms" / name / "late-entry", "")
                    return result

                tool.cmd = add_entry
                reason = f"nonempty mount slot: {name}"
                if name != "instance":
                    reason += "; stop the service before emptying it"
                with self.assertRaisesRegex(ValueError, f"^{reason}$"):
                    tool.locked("setup", args)
                self.assertFalse(self.ready.exists())
                self.assertFalse(self.storage_record.exists())
                self.assertNotIn(f"mount-intent-{name}", self.trace_rows())
                self.assertTrue((self.root / "dev/mapper" / f"upms-{name}").exists())

    def test_R13_U13_other_device_mount_before_and_after_mount(self):
        self.invoke("setup")
        self.assertIn("mounted-verify", self.trace_rows())
        self.setUp()
        put(self.root / "mounts.json", json.dumps([{
            "target": str(self.root / "other-view"), "source": str(self.root / "other-device"),
            "fsroot": "/", "fstype": "ext4", "maj:min": "253:1",
        }]))
        self.assert_setup_mount_hold("wrong, stacked or shared mount: verify")
        self.setUp()
        put(self.root / "second-mount-after", "")
        self.assert_setup_mount_hold("wrong, stacked or shared mount: verify", mounted=True)

    def test_R13_refuses_changed_owner_extensions_before_execution(self):
        for name in ("gateb_b0d_lock", "gateb_proc", "gateb_host", "gateb_b0d_launch", "gateb_b0d_close",
                     "gateb_owner_stub"):
            with self.subTest(module=name):
                path = self.code / (name + ".py")
                original = path.read_bytes()
                witness = self.root / "executed"
                try:
                    path.write_bytes(original + f"\nopen({str(witness)!r}, 'w').close()\n".encode())
                    self.invoke("setup", status=1, reason="SHA-256 mismatch")
                    self.assertFalse(witness.exists())
                    self.assertFalse(self.state.exists())
                    self.assertFalse(self.commands.exists())
                finally:
                    path.write_bytes(original)
        self.invoke("setup")

    def test_W01_G02_refuse_missing_or_mismatched_pinned_artifacts(self):
        for name in ("gateb_protocol.py", "gateb_lock.py"):
            with self.subTest(name=name):
                path = self.code / name
                original = path.read_bytes()
                path.unlink()
                self.invoke("setup", status=1, reason=name)
                path.write_bytes(original + b"\n")
                self.invoke("setup", status=1, reason="SHA-256 mismatch")
                path.write_bytes(original)
                self.assertFalse(self.commands.exists())
                self.assertFalse(self.state.exists())
        self.invoke("setup")
        before = self.snapshot_files(), self.commands.read_bytes()
        for path in self.code.glob("*.py"):
            with self.subTest(installed=path.name):
                original = path.read_bytes()
                path.unlink()
                self.invoke("open", installed=True, status=1, reason=path.name)
                path.write_bytes(original + b"\n")
                self.invoke("open", installed=True, status=1, reason="SHA-256 mismatch")
                path.write_bytes(original)
                self.assertEqual((self.snapshot_files(), self.commands.read_bytes()), before)

    def test_W04i_W04j_W32b_setup_plan_validate_observe_and_ready_last(self):
        self.invoke("setup")
        self.assert_owner_steps("reserve_generation", "record_open_intent", "open_mapping",
                                "publish_generation", "publish_readiness")
        events = self.trace_rows()
        self.assertLess(events.index("boot-settled-manifest-after-parent-sync"), events.index("ready-after-rename"))
        self.assertEqual(events[-1], "observe-publish_readiness")
        self.assertEqual(self.invoke("status").stdout.strip(), "current")
        manifest = self.read()
        self.assertEqual(manifest.revision, 8)
        self.assertEqual(self.ready.read_text().splitlines()[0], BOOT)
        self.assertEqual(tuple(item.name for item in manifest.current), NAMES)
        self.assert_no_close()

    def test_G02_W12_E35_refused_and_deferred_rows_leave_owner_prefix(self):
        self.invoke("setup")
        put(self.public / "gate-b-enable", "enabled\n")
        before = self.snapshot_files()
        catalog = (
            ("rekey", "request"), ("retire",), ("close",), ("destroy",),
            ("withdraw-retirement-readiness",), ("close-requested-mapping",),
            ("record-request-completion",), ("retirement-completion",), ("remove-acknowledged-request",),
            ("publish-retirement-request",), ("adopt",), ("close-dependent-successor",),
            ("remove-partial-nonce-temporary",), ("authorize-reregister",), ("terminal",), ("reregister",),
        )
        for args in catalog:
            with self.subTest(args=args):
                self.invoke(*args, status=1, reason="deferred"
                            if args[0] in ("authorize-reregister", "terminal", "reregister") else "B-0d")
                self.assertEqual(self.snapshot_files(), before)
        # These D1 capabilities are owned by S or its qualified producer.
        # Supplying their model spelling to O cannot make them an owner entry.
        for operation in (
                "verify_image", "first_migration_write", "select_no_write_original", "select_forward_original",
                "select_corrected_stage", "verify_scratch_path_removal", "verify_image_disposition",
                "verify_terminal_accounting", "positive_release", "authorize_capture_reader", "attest_slot_exchange",
                "fence_retained_original", "rescind_prepared", "migration_started", "request_retirement",
                "terminal_seal", "de_enrollment", "plan_re_registration", "project_migration_started_authority",
                "project_migration_started_journal", "settle_migration_started", "project_selected_authority",
                "project_selected_journal", "settle_selected", "project_sealed_authority", "project_sealed_journal",
                "settle_sealed", "project_released_authority", "settle_released", "clear_released_journal",
                "clear_released_stage_marker", "clear_rescinded_journal", "finish_rescission",
                "project_retained_original_intent", "settle_retained_original_intent", "publish_phase_intent",
                "append_phase_intent", "mark_enrollment_terminal"):
            with self.subTest(operation=operation):
                self.invoke(operation, status=1, reason="invalid owner operation")
                self.assertEqual(self.snapshot_files(), before)
        self.assert_no_close()

    def test_G03a_G03b_G03c_G03f_W31b_W32a_installed_boot_holds_before_prefix(self):
        self.invoke("setup")
        put(self.public / "gate-b-enable", "enabled\n")
        saved = self.manifest.read_text()
        gen = self.read().current[1]
        row = f"request\tenrollment\t1\tverify\t1\t{gen.filesystem_uuid}\t{'a'*64}\t{BOOT}\n"
        cases = (
            ("intent\t" + row, "interrupted_close"),
            ("done\t" + row, "B-0d"),
        )
        for record, reason in cases:
            with self.subTest(record=record):
                self.manifest.write_text(saved + record)
                before = self.snapshot_files()
                self.invoke("open", installed=True, status=1, reason=reason)
                self.assertEqual(self.snapshot_files(), before)
        self.manifest.write_text(saved)
        pending = put(self.public / "teardown.tsv", "legacy challenge\n")
        before = self.snapshot_files()
        self.invoke("open", installed=True, status=1, reason="resumed teardown")
        self.assertTrue(pending.exists())
        self.assertEqual(before, self.snapshot_files())
        self.assert_no_close()

    def test_W09a_G04_restore_withdraws_before_event_and_leaves_backing(self):
        self.invoke("setup")
        backing = self.root / "var/lib/upms-luks/instance.img"
        before = (backing.stat().st_ino, hashlib.sha256(backing.read_bytes()).hexdigest())
        self.invoke("restore", "instance")
        self.assert_owner_steps("record_owner_restore")
        self.assertFalse(self.ready.exists())
        self.assertEqual(self.read().restores, (host.RestoreEvent(1, "instance", BOOT),))
        self.assertEqual((backing.stat().st_ino, hashlib.sha256(backing.read_bytes()).hexdigest()), before)
        events = self.trace_rows()
        self.assertLess(events.index("restore-withdraw-after-parent-sync"), events.index("restore-serial-after-rename"))
        self.assertLess(events.index("restore-serial-after-parent-sync"), events.index("restore-event-manifest-after-rename"))
        self.invoke("open", status=1, reason="owner_restore_pending_provenance", installed=True)

    def test_W09b_W03b_RB02_missing_body_beneath_surviving_serial(self):
        self.ledger()
        self.invoke("setup")
        surviving = model._record("enrolled", 0, ("instance-a", "other-enrollment", "/external/ledger.json", "a"*64),
                                  model.ZERO)
        self.ledger((surviving,))
        before = self.snapshot_files()
        self.invoke("open", installed=True, status=1, reason="owner enrollment line missing")
        self.assertEqual(self.snapshot_files(), before)
        self.ledger()
        old_manifest, old_state = self.manifest.read_bytes(), self.state.read_bytes()
        self.invoke("restore", "instance")
        self.manifest.write_bytes(old_manifest)
        self.state.write_bytes(old_state)
        self.invoke("open", status=1, reason="history missing beneath serial", installed=True)

    def test_W40a_G04_exact_never_enrolled_teardown(self):
        self.invoke("setup")
        self.invoke("teardown")
        for path in (self.state, self.manifest, self.serials, self.ready, self.key, self.unit, self.installed):
            self.assertFalse(path.exists(), path.name)
        self.assertFalse(any(self.store.iterdir()))

    def test_W40b_unobservable_mount_intent_refuses(self):
        self.invoke("setup")
        self.unmount_observation("verify")
        self.assert_teardown_held("setup mount or mount intent unverified: verify")

    def test_W40c_supplied_later_generation_refuses_below_teardown(self):
        self.invoke("setup")
        self.seed_interrupted_open()
        state = json.loads(self.state.read_text())
        generation = state["volumes"]["verify"][0]
        generation["step"] = "retired"
        generation.update(reason="abandoned-open", request="-")
        successor = dict(generation, number=2, fs=fs_uuid(91), step="reserved")
        state["volumes"]["verify"].append(successor)
        state["generation_serials"]["verify"] = 3
        self.state.write_text(json.dumps(state, sort_keys=True, separators=(",", ":")) + "\n")
        lines = self.manifest.read_text().splitlines(keepends=True)
        self.manifest.write_text("".join(
            f"ret\tverify\t1\t{generation['fs']}\t{generation['at']}\tabandoned-open\t-\tno\n"
            f"opening\tverify\t2\t{successor['fs']}\t{BOOT}\tno\tno\n"
            if line.startswith("opening\tverify\t") else line for line in lines))
        self.serials.write_text(self.serials.read_text().replace("verify\t2", "verify\t3"))
        self.assert_teardown_held("later or retired generation outside disposable setup: verify")

    def test_W40a_teardown_refuses_restore_request_taint_and_later_boot(self):
        self.invoke("setup")
        request = put(self.root / "requests/request.tsv", "outstanding request\n")
        self.assert_teardown_held("teardown has outstanding request files")
        self.assertTrue(request.is_file())
        request.unlink()
        original = self.snapshot_files()
        state = json.loads(original[self.state])
        state["volumes"]["verify"][0]["tainted"] = True
        self.state.write_text(json.dumps(state, sort_keys=True, separators=(",", ":")) + "\n")
        self.manifest.write_text("".join(
            row.removesuffix("\tno\tyes\n") + "\tyes\tyes\n" if row.startswith("cur\tverify\t") else row
            for row in original[self.manifest].decode().splitlines(keepends=True)))
        self.assert_teardown_held("teardown has a tainted generation")
        for path, raw in original.items():
            path.write_bytes(raw)
        self.boot.write_text(fs_uuid(80) + "\n")
        self.assert_teardown_held("teardown requires the setup boot")
        self.boot.write_text(BOOT + "\n")
        self.invoke("restore", "instance")
        self.assert_teardown_held("teardown has owner restore history")

    def test_W40a_teardown_refuses_each_unaccounted_root_and_artifact(self):
        self.invoke("setup")
        for relative, reason in (
                ("instance/.registration-nonce", "unaccounted setup root content: instance"),
                ("verify/payload", "unaccounted setup root content: verify"),
                ("instance/live/file", "unaccounted setup role content or identity: live"),
                ("instance/lost+found/file", "unaccounted lost+found content or identity: instance")):
            with self.subTest(relative=relative):
                residue = put(self.root / "mnt/upms" / relative, "fixture residue")
                self.assert_teardown_held(reason)
                self.assertEqual(residue.read_text(), "fixture residue")
                residue.unlink()
        for path, reason in ((self.unit, "boot unit differs"), (self.installed, "installed binary differs")):
            with self.subTest(artifact=path.name):
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                self.assert_teardown_held(reason)
                path.write_bytes(original)

    def test_W40a_teardown_refuses_policy_witness_or_receipt(self):
        self.ledger()
        self.invoke("setup")
        affected = (("scratch:verify", 1),)
        row = model._record("policy_taint_observed", 0, ("incident-a", affected, "a"*64, "supervisor"), model.ZERO)
        self.ledger(policy=(row,))
        self.assert_teardown_held("teardown has policy witness history")
        state = json.loads(self.state.read_bytes())
        state["policy_receipts"] = [[row.digest, "incident-a", "supervisor"]]
        self.state.write_text(json.dumps(state, sort_keys=True, separators=(",", ":")) + "\n")
        self.manifest.write_text(self.manifest.read_text() + f"policy_receipt\t{row.digest}\tincident-a\tsupervisor\n")
        self.assert_teardown_held("teardown has policy receipt history")

    def test_W40a_never_enrolled_teardown_resumes_only_in_setup_boot(self):
        self.invoke("setup")
        self.invoke("teardown", status=KILLED, cut="teardown-remove-verify")
        self.assertFalse((self.store / "verify.img").exists())
        self.assertTrue((self.store / "decompress.img").is_file())
        self.assertFalse(self.ready.exists())
        original = self.snapshot_files(), self.commands.read_bytes()
        self.boot.write_text(fs_uuid(80) + "\n")
        self.invoke("teardown", status=1, reason="held: later-boot teardown")
        self.assertEqual((self.snapshot_files(), self.commands.read_bytes()), original)
        self.boot.write_text(BOOT + "\n")
        self.invoke("teardown")
        self.assertFalse(any(self.store.iterdir()))
        for path in (self.state, self.manifest, self.serials, self.key, self.unit, self.installed):
            self.assertFalse(path.exists(), path.name)

    def test_E35_setup_gate_refuses_before_work_roots(self):
        for residue, reason in (
                ("etc/upms-luks.d/teardown.tsv", "B-0d: resumed teardown"),
                ("requests/r1.tsv", "B-0d: retirement or close-dependent successor"),
                ("missing external ledger", "held: configured external ledger slot unreadable"),
                ("unsafe external ledger", "held: configured external ledger slot unreadable"),
                ("ledger retirement request", "B-0d: retirement or close-dependent successor"),
                ("private pending teardown", "B-0d: resumed teardown"),
                ("private enrollment", "B-0d: enrolled setup or teardown")):
            with self.subTest(residue=residue):
                self.setUp()
                if residue.endswith("external ledger"):
                    put(self.public / "instance.tsv", "instance-a\t/external/ledger.json\n")
                    if residue.startswith("unsafe"):
                        put(self.root / "external/ledger.json", "{}").chmod(0o622)
                elif residue == "ledger retirement request":
                    self.ledger((model._record("retirement_request", 1, (), model.ZERO),))
                elif residue.startswith("private "):
                    state = {"version": 8, "requests": {}, "restores": [],
                             "owner_account": [self.owner, os.getuid(), os.getgid(), str(self.root)]}
                    if residue == "private enrollment":
                        self.ledger()
                        state["enrollment"] = ["instance-a", "enrollment-a", "/external/ledger.json", "a"*64, "pending"]
                    else:
                        state["teardown_pending"] = True
                    put(self.state, json.dumps(state)).chmod(0o600)
                else:
                    put(self.root / residue, "fixture residue\n")
                put(self.public / "gate-b-enable", "enabled\n")
                before = self.snapshot_files(), set(self.root.rglob("*"))
                self.invoke("setup", status=1, reason=reason)
                after = set(self.root.rglob("*")) - {self.root / "run", self.ready.parent,
                                                      self.ready.with_name("lifecycle.lock")}
                self.assertEqual((self.snapshot_files(), after), before)

    def test_E35_setup_refuses_earlier_key_backing_or_serial_custody(self):
        for attribute in ("key", "store", "serials"):
            with self.subTest(custody=attribute):
                self.setUp()
                path = getattr(self, attribute)
                if attribute == "store":
                    path.mkdir(parents=True, mode=0o700)
                    path /= "instance.img"
                put(path, "fixture custody")
                if attribute == "key":
                    path.parent.chmod(0o700)
                before = path.stat().st_ino
                self.invoke("setup", status=1, reason="earlier backing, key or serial custody")
                self.assertEqual((path.stat().st_ino, path.read_text()), (before, "fixture custody"))
                self.assertFalse(self.state.exists())
                self.assertFalse(self.commands.exists())

    def test_E35_setup_refuses_unadmitted_backing_before_allocation_intent(self):
        self.invoke("setup", status=KILLED, cut="setup-state-manifest")
        path = put(self.store / "instance.img", "unadmitted fixture bytes")
        path.chmod(0o600)
        before = path.stat().st_ino
        self.invoke("setup", status=1, reason="unadmitted backing already exists: instance")
        self.assertEqual((path.stat().st_ino, path.read_text()), (before, "unadmitted fixture bytes"))
        self.assertFalse(self.commands.exists())

    def test_E35_setup_refuses_invalid_existing_key_custody(self):
        self.invoke("setup", status=KILLED, cut="instance-key")
        inode = self.key.stat().st_ino
        self.key.chmod(0o600)
        self.invoke("setup", status=1, reason="existing instance key custody differs")
        self.key.write_bytes(b"short fixture key")
        self.key.chmod(0o400)
        self.invoke("setup", status=1, reason="existing instance key custody differs")
        self.assertEqual(self.key.stat().st_ino, inode)
        self.assertNotIn("cryptsetup luksFormat", self.commands.read_text().splitlines())

    def test_E35_setup_refuses_wrong_source_digest_and_untrusted_directory(self):
        self.invoke("setup", "--expect-sha256", "a"*64, status=1, reason="source SHA-256 mismatch")
        directory = self.root / "source"
        directory.mkdir(mode=0o775)
        directory.chmod(0o775)
        self.source = self.source.rename(directory / self.source.name)
        self.invoke("setup", status=1, reason="untrusted directory in owner path")
        self.assertFalse(self.state.exists())
        self.assertFalse(self.store.exists())

    def test_E35_setup_refuses_replaced_store(self):
        self.invoke("setup", status=KILLED, cut="setup-state-manifest")
        self.store.rename(self.store.with_suffix(".moved"))
        self.store.mkdir(mode=0o700)
        self.invoke("setup", status=1, reason="backing store identity differs")
        self.assertFalse(any(self.store.iterdir()))

    def test_E35_setup_refuses_replaced_backing_inode(self):
        self.invoke("setup", status=KILLED, cut="backing-instance")
        backing = self.store / "instance.img"
        backing.rename(backing.with_suffix(".moved"))
        put(backing, "different object").chmod(0o600)
        before = backing.stat().st_ino, self.commands.read_bytes()
        self.invoke("setup", status=1, reason="backing identity differs: instance")
        self.assertEqual((backing.stat().st_ino, self.commands.read_bytes()), before)
        self.assertEqual(backing.read_text(), "different object")

    def test_E35_setup_install_uses_the_verified_buffer(self):
        expected = self.source.read_bytes()
        put(self.root / "replace-source-on-fallocate", "replace\n")
        self.invoke("setup")
        self.assertNotEqual(self.source.read_bytes(), expected)
        self.assertEqual(self.installed.read_bytes(), expected)
        self.assertEqual(self.invoke("status").stdout.strip(), "current")

    def test_E35_setup_requires_feature_and_exact_measurement_uuid(self):
        for fixture, reason in (("no-metadata-csum", "ext4 metadata_csum is absent: instance"),
                                ("wrong-feature-uuid", "ext4 feature measurement UUID differs: instance")):
            with self.subTest(fixture=fixture):
                self.setUp()
                put(self.root / fixture, "fault\n")
                self.invoke("setup", status=1, reason=reason)
                self.assertFalse(self.ready.exists())
                self.assertNotIn("mount -o", self.commands.read_text().splitlines())

    def test_W04f_W10a_first_enrollment_and_activation_classifier(self):
        self.ledger()
        self.invoke("setup")
        marker = self.ready.read_bytes()
        self.invoke("authorize", "enrollment-a", status=1, reason="switch closed")
        put(self.public / "gate-b-enable", "enabled\n")
        self.assert_first_refuses(("authorize", "enrollment-a"), "held: empty live root outside FIRST")
        self.populate_live_fixture()
        self.invoke("authorize", "enrollment-a")
        line = self.read().enrollment
        self.assertEqual(line[-1], "pending")
        self.assertEqual(self.ready.read_bytes(), marker)
        self.invoke("activate", status=1, reason="pending_enrollment_unverified")
        self.ledger((model._record("enrolled", 0, line[:4], model.ZERO),))
        self.invoke("activate")
        self.assertEqual(self.read().enrollment, (*line[:4], "active"))
        self.assertEqual(self.ready.read_bytes(), marker)
        self.assertEqual(self.invoke("status").stdout.strip(), "current")
        put(self.public / "gate-b-enable", "disabled\n")
        self.reboot()
        self.invoke("open", installed=True)
        self.assertEqual(self.ready.read_text().splitlines()[0], self.boot.read_text().strip())
        self.assertEqual(self.read().enrollment, (*line[:4], "active"))
        before = self.snapshot_files()
        self.invoke("teardown", status=1, reason="enrolled")
        self.assertEqual(self.snapshot_files(), before)

    def stopped_live_fixture(self):
        self.ledger()
        self.invoke("setup")
        put(self.public / "gate-b-enable", "enabled\n")
        return self.populate_live_fixture()

    def populate_live_fixture(self):
        live = self.root / "mnt/upms/instance/live"
        pg_bin = os.getenv("UPMS_PG_BIN")
        initdb = str(Path(pg_bin) / "initdb") if pg_bin else shutil.which("initdb")
        self.assertIsNotNone(initdb, "set UPMS_PG_BIN to the PostgreSQL 16 bin directory")
        self.pg_bin = Path(initdb).parent
        pg = live / "pg"
        subprocess.run([initdb, "-D", pg, "--no-sync", "-A", "trust", "--locale=C"],
                       check=True, capture_output=True, timeout=45)
        for name in ("keys", "log", "objects", "objects/objects", "objects/staging"):
            (live / name).mkdir(mode=0o700)
        put(live / "keys/kms.json", "{}\n").chmod(0o600)
        put(live / "log/local.log", "").chmod(0o600)
        identifier, = struct.unpack_from("<Q", (pg / "global/pg_control").read_bytes())
        record = {"data_dir": str(live), "revision": 1, "digest": hashlib.sha256(os.fsencode(live)).hexdigest(),
                  "system_identifier": str(identifier)}
        put(self.public / "fixture-a5.json", json.dumps(record)).chmod(0o600)
        return live

    def test_W10a_first_enrollment_and_activation_admit_stopped_postgresql(self):
        live = self.stopped_live_fixture()
        control = (live / "pg/global/pg_control").read_bytes()
        self.assert_teardown_held("unaccounted setup role content or identity: live")
        self.invoke("authorize", "enrollment-a")
        line = self.read().enrollment
        self.assertEqual(line[-1], "pending")
        self.ledger((model._record("enrolled", 0, line[:4], model.ZERO),))
        self.invoke("activate")
        self.assertEqual(self.read().enrollment, (*line[:4], "active"))
        self.assertEqual((live / "pg/global/pg_control").read_bytes(), control)

    def test_layout_a5_requires_matching_committed_revision(self):
        live = self.stopped_live_fixture()
        record = self.public / "fixture-a5.json"
        original = record.read_bytes()
        changed = json.loads(original)
        changed["data_dir"] = str(live.with_name("original"))
        record.write_text(json.dumps(changed))
        self.assert_first_refuses(("authorize", "enrollment-a"), "held: A5 committed configuration unproved")
        record.write_bytes(original)
        self.invoke("authorize", "enrollment-a")
        line = self.read().enrollment
        self.ledger((model._record("enrolled", 0, line[:4], model.ZERO),))
        changed = json.loads(original)
        changed["revision"] += 1
        record.write_text(json.dumps(changed))
        self.assert_first_refuses(("activate",), "pending_enrollment_unverified")
        record.write_bytes(original)
        self.invoke("activate")

    def test_layout_a5_shared_inventory_at_first(self):
        live = self.stopped_live_fixture()
        args = ("authorize", "enrollment-a")
        inventory = "held: A5 live instance inventory unproved"
        (live / "archive-staging").mkdir(mode=0o700)
        (live / "credentials").mkdir(mode=0o700)
        (live / "pg.log").touch(mode=0o600)
        shard = live / "objects/objects/aa"
        shard.mkdir(mode=0o700)
        (shard / ("a" * 26)).touch(mode=0o600)
        (live / "objects/staging" / ("b" * 26 + "." + "a" * 26 + ".1")).touch(mode=0o600)
        for name in ("unknown", "pg/unexpected", "keys/extra", "log/extra", "objects/junk",
                     "objects/objects/aa/invalid", "archive-staging/anything.partial"):
            with self.subTest(name=name):
                item = put(live / name, "fixture\n")
                try:
                    self.assert_first_refuses(args, inventory, exact=True)
                    self.assertEqual(item.read_text(), "fixture\n")
                finally:
                    item.unlink()
        hba = live / "pg/pg_hba.conf"
        saved = self.root / "saved-hba"
        hba.rename(saved)
        try:
            self.assert_first_refuses(args, inventory, exact=True)
        finally:
            saved.rename(hba)
        self.invoke(*args)
        self.assertEqual(self.read().enrollment[-1], "pending")

    def test_layout_a5_foreign_descendant_and_receipt_refuse(self):
        live = self.stopped_live_fixture()
        args = ("authorize", "enrollment-a")
        log = live / "log/local.log"
        os.setxattr(log, "user.stub_project", struct.pack("=IIIII8s", 0, 0, 0, 2, 0, bytes(8)))
        try:
            self.assert_first_refuses(args, "held: part-tagged project descendant", exact=True)
            self.assertTrue(os.getxattr(log, "user.stub_project"))
        finally:
            os.removexattr(log, "user.stub_project")
        record = self.public / "fixture-a5.json"
        original = record.read_bytes()
        changed = json.loads(original)
        changed["system_identifier"] = str(int(changed["system_identifier"]) + 1)
        record.write_text(json.dumps(changed))
        try:
            self.assert_first_refuses(args, "held: A5 committed configuration unproved", exact=True)
        finally:
            record.write_bytes(original)
        self.invoke(*args)
        self.assertEqual(self.read().enrollment[-1], "pending")

    def test_sparse_first_admits_only_a_status_segment(self):
        live = self.stopped_live_fixture()
        args = ("authorize", "enrollment-a")
        charge = "held: A5 resident type or charge unproved"
        with gateb_sparse.refused(live) as cases:
            for case in cases:
                with self.subTest(refused=case):
                    self.assert_first_refuses(args, charge, exact=True)
        before = self.snapshot_files()
        with gateb_sparse.admitted(live) as cases:
            for case in cases:
                with self.subTest(admitted=case):
                    self.invoke(*args)
                    self.assertEqual(self.read().enrollment[-1], "pending")
                    self.restore_files(before)
            # The last of these segments is still in place.
            self.assertTrue(gateb_sparse.sparse_files(live))
            self.check_stopped_source_refusals(args, live)
            tool, _, _ = self.fixture_tool()
            layout, pid = tool.fixture_first_live.__globals__["instance_layout"], live / "pg/postmaster.pid"
            prepared = live / "pg/pg_twophase/00000001"
            with gateb_sparse.at_walk(layout, "resident_use", 0, None) as calls:
                tool.locked(args[0], [args[1]])
            self.assertEqual(self.read().enrollment[-1], "pending")
            control = live / "pg/global/pg_control"
            clean = control.read_bytes()

            def passing():
                prepared.write_bytes(b"1")
                prepared.unlink()

            for name, change, reason in (
                    # A PID file also changes the PostgreSQL directory, which the second reading sees first.
                    ("server", lambda: pid.write_bytes(b"1"), charge),
                    ("prepared", lambda: prepared.write_bytes(b"1"), charge),
                    ("prepared and gone", passing, charge),
                    ("state", lambda: control.write_bytes(gateb_sparse.running(clean)),
                     "held: stopped-source pg_control is not DB_SHUTDOWNED")):
                for number in range(1, len(calls) + 1):
                    self.restore_files(before)
                    tool, _, _ = self.fixture_tool()
                    layout = tool.fixture_first_live.__globals__["instance_layout"]
                    with (self.subTest(change=name, walk=number),
                          gateb_sparse.at_walk(layout, "resident_use", number, change),
                          self.assertRaisesRegex(ValueError, f"^{reason}$")):
                        tool.locked(args[0], [args[1]])
                    control.write_bytes(clean)
                    pid.unlink(missing_ok=True)
                    prepared.unlink(missing_ok=True)
                    self.assertIsNone(self.read().enrollment)

    def test_sparse_first_admits_a_recovered_cluster(self):
        live = self.stopped_live_fixture()
        gateb_sparse.crash_and_recover(live / "pg", self.pg_bin)
        self.assertEqual(gateb_sparse.sparse_files(live), {gateb_sparse.SEGMENT})
        extents = gateb_sparse.extents(live / gateb_sparse.SEGMENT)
        self.invoke("authorize", "enrollment-a")
        self.assertEqual(self.read().enrollment[-1], "pending")
        self.assertEqual(gateb_sparse.extents(live / gateb_sparse.SEGMENT), extents)

    def test_layout_a5_over_budget_refuses_before_enrollment(self):
        self.stopped_live_fixture()
        tool, _, _ = self.fixture_tool()
        before = self.snapshot_files()
        original_stat = os.stat
        _, mib, _ = storage.INSTANCE_PROJECTS["live"]

        def charged(name, *args, **kwargs):
            info = original_stat(name, *args, **kwargs)
            if name == "local.log" and kwargs.get("dir_fd") is not None:
                fields = {key: getattr(info, key) for key in dir(info) if key.startswith("st_")}
                fields["st_blocks"] = mib * 1024**2 // 512 + 1
                return SimpleNamespace(**fields)
            return info

        with patch.object(os, "stat", side_effect=charged):
            with self.assertRaisesRegex(ValueError, "^held: A5 live block or inode fit unproved$"):
                tool.locked("authorize", ["enrollment-a"])
        self.assertEqual(self.snapshot_files(), before)
        self.invoke("authorize", "enrollment-a")
        self.assertEqual(self.read().enrollment[-1], "pending")

    def test_layout_a5_proof_changes_after_authorization_plan(self):
        self.stopped_live_fixture()
        record = self.public / "fixture-a5.json"
        original = record.read_bytes()
        revision = json.loads(original)
        revision["revision"] += 1
        tool, _, _ = self.fixture_tool()
        point = tool.point

        def change_after_plan(label):
            point(label)
            if label == "plan-authorize_first_enrollment":
                record.write_text(json.dumps(revision))

        before = self.snapshot_files()
        with patch.object(tool, "point", side_effect=change_after_plan):
            with self.assertRaisesRegex(ValueError, "^held: A5 stopped instance proof changed$"):
                tool.locked("authorize", ["enrollment-a"])
        after = self.snapshot_files()
        self.assertEqual({p: b for p, b in before.items() if p != self.trace},
                         {p: b for p, b in after.items() if p != self.trace})
        self.assertEqual(self.trace_rows()[-1], "plan-authorize_first_enrollment")
        self.assertEqual(json.loads(record.read_bytes()), revision)
        record.write_bytes(original)
        self.invoke("authorize", "enrollment-a")
        self.assertEqual(self.read().enrollment[-1], "pending")

    def assert_first_refuses(self, args, reason, *, exact=False):
        before = self.snapshot_files()
        result = self.invoke(*args, status=1, reason=reason)
        if exact:
            self.assertEqual(result.stderr.strip(), f"upms-luks: {reason}")
        self.assertEqual(self.snapshot_files(), before)

    def check_stopped_source_refusals(self, args, live):
        live = live / "pg"
        control = live / "global/pg_control"
        pid = put(live / "postmaster.pid", f"{os.getpid()}\n{live}\n")
        self.assert_first_refuses(args, "postmaster.pid present")
        pid.unlink()
        control.chmod(0)
        try:
            self.assert_first_refuses(args, "unreadable stopped-source pg_control")
        finally:
            control.chmod(0o600)
        original = control.read_bytes()
        changed = bytearray(original)
        changed[40] ^= 1
        control.write_bytes(changed)
        try:
            self.assert_first_refuses(args, "pg_control checksum")
        finally:
            control.write_bytes(original)
        for offset, value, reason in (
                (16, 6, "pg_control is not DB_SHUTDOWNED"),
                (8, 1700, "pg_control version or layout differs")):
            with self.subTest(action=args[0], field=offset):
                changed = bytearray(original)
                struct.pack_into("=I", changed, offset, value)
                crc = 0xffffffff
                for byte in changed[:288]:
                    crc ^= byte
                    for _ in range(8):
                        crc = (crc >> 1) ^ (0x82f63b78 if crc & 1 else 0)
                struct.pack_into("=I", changed, 288, crc ^ 0xffffffff)
                control.write_bytes(changed)
                try:
                    self.assertFalse(pid.exists())
                    self.assert_first_refuses(args, reason)
                finally:
                    control.write_bytes(original)
        control.write_bytes(original[:4096])
        try:
            self.assert_first_refuses(args, "pg_control size")
        finally:
            control.write_bytes(original)
        alias = self.root / "control-fixture"
        os.link(control, alias)
        try:
            self.assert_first_refuses(args, "unreadable stopped-source pg_control")
        finally:
            alias.unlink()
        control.rename(alias)
        control.symlink_to(alias)
        try:
            self.assert_first_refuses(args, "unreadable stopped-source pg_control")
        finally:
            control.unlink()
            alias.rename(control)
        version = live / "PG_VERSION"
        version.write_text("17\n")
        try:
            self.assert_first_refuses(args, "PostgreSQL version differs")
        finally:
            version.write_text("16\n")

    def test_W10a_control_file_requires_service_uid(self):
        live = self.stopped_live_fixture()
        tool, _, _ = self.fixture_tool()
        observe_file = tool.first_scope.__func__.__globals__["stopped_source_file"]
        fd = os.open(live / "pg/global", os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, fd)
        self.assertEqual(len(observe_file(fd, "pg_control", os.getuid(), 8192)), 8192)
        with self.assertRaisesRegex(ValueError, "unreadable stopped-source pg_control"):
            observe_file(fd, "pg_control", os.getuid() + 1, 8192)

    def test_W10a_role_mode_and_symlink_refuse_with_setup_identity(self):
        self.stopped_live_fixture()
        instance = self.root / "mnt/upms/instance"
        args = ("authorize", "enrollment-a")
        for role in model.PERSISTENT_ROLES:
            with self.subTest(role=role):
                path = instance / role
                inode = path.stat().st_ino
                path.chmod(0o755)
                try:
                    self.assertEqual(path.stat().st_ino, inode)
                    self.assert_first_refuses(args, f"held: unaccounted setup role content or identity: {role}")
                finally:
                    path.chmod(0o700)
        live = instance / "live"
        saved = self.root / "live-original"
        live.rename(saved)
        live.symlink_to(saved, target_is_directory=True)
        try:
            self.assert_first_refuses(args, "held: unaccounted setup role content or identity: live")
        finally:
            live.unlink()
            saved.rename(live)
        self.invoke(*args)

    def test_W10a_role_generation_refuses_reused_inode(self):
        live = self.stopped_live_fixture()
        setup = json.loads(self.state.read_bytes())
        generation = setup["setup_role_generations"]["live"]
        if generation is None:
            self.skipTest("fixture filesystem lacks FS_IOC_GETVERSION")
        inode = live.stat().st_ino
        self.assertEqual(setup["setup_roles"]["live"], inode)
        fd = os.open(live, os.O_RDONLY | os.O_DIRECTORY)
        try:
            value = bytearray(4)
            self.assertEqual(fcntl.ioctl(fd, 0x80087601, value), 0)
        finally:
            os.close(fd)
        self.assertEqual(generation, struct.unpack("=I", value)[0])
        ioctl = fcntl.ioctl

        def recycled(fd, request, buffer):
            if request == 0x80087601 and os.fstat(fd).st_ino == inode:
                struct.pack_into("=I", buffer, 0, generation ^ 1)
                return 0
            return ioctl(fd, request, buffer)

        tool, _, _ = self.fixture_tool()
        before = self.snapshot_files()
        with patch.object(fcntl, "ioctl", side_effect=recycled):
            with self.assertRaisesRegex(ValueError, "held: unaccounted setup role content or identity: live"):
                tool.locked("authorize", ["enrollment-a"])
        self.assertEqual(self.snapshot_files(), before)
        self.invoke("authorize", "enrollment-a")

    def check_first_scope_residue(self, args, live):
        stem = "upms-b8-" + "a" * 64 + "-1"
        for parent, name, reason in (
                (live, ".upms-nonce", "reserved stopped-source residue"),
                (live, ".upms-nonce.tmp", "reserved stopped-source residue"),
                (live, "authority", "reserved stopped-source residue"),
                (live, ".upms-b1-journal-" + "a" * 24 + ".tmp", "reserved stopped-source residue"),
                (live, "upgrade-" + "a" * 26 + ".upmsimg.partial", "reserved stopped-source residue"),
                (live, stem + ".working", "recovery-copy name in wrong allocation"),
                (live, stem + ".verify", "unclassifiable recovery-copy name"),
                (live.parent / "stage", "marker", "unaccounted setup role content or identity: stage"),
                (live.parent / "custody", stem + ".upmsimg", "unaccounted setup role content or identity: custody"),
                (self.root / "mnt/upms/decompress", stem + ".staging", "unaccounted setup root content: decompress")):
            with self.subTest(action=args[0], root=parent.name, residue=name):
                residue = put(parent / name, "fixture residue")
                try:
                    self.assert_first_refuses(args, reason)
                finally:
                    residue.unlink()

    def test_W10a_first_enrollment_and_activation_refuse_unproved_stopped_scope(self):
        live = self.stopped_live_fixture()
        for args in (("authorize", "enrollment-a"), ("activate",)):
            with self.subTest(action=args[0]):
                self.check_stopped_source_refusals(args, live)
                self.check_first_scope_residue(args, live)
                original = live.with_name("original")
                for role in (live, live.parent / "stage", live.parent / "custody"):
                    role.rename(original)
                    # Keep the containing allocation's root exact. Clone the
                    # contents so only the setup role's inode distinguishes it.
                    shutil.copytree(original, role)
                    replacement = self.root / "replacement"
                    original.rename(replacement)
                    try:
                        self.assert_first_refuses(args, f"unaccounted setup role content or identity: {role.name}")
                    finally:
                        shutil.rmtree(role)
                        replacement.rename(role)
                if args[0] == "authorize":
                    self.invoke(*args)
                    line = self.read().enrollment
                    self.ledger((model._record("enrolled", 0, line[:4], model.ZERO),))

    def test_W44a_setup_makes_formatter_directory_readable_by_service(self):
        self.ledger()
        self.invoke("setup")
        put(self.public / "gate-b-enable", "enabled\n")
        mounts = self.root / "mnt/upms"
        instance_lost = mounts / "instance/lost+found"
        self.assertEqual(os.getxattr(instance_lost, "user.stub_uid_gid"), b"0:0")
        self.assertEqual(stat.S_IMODE(instance_lost.stat().st_mode), 0o700)
        for name in ("verify", "decompress", "diag"):
            lost = mounts / name / "lost+found"
            self.assertEqual(os.getxattr(lost, "user.stub_uid_gid"), f"{os.getuid()}:{os.getgid()}".encode())
            info = lost.stat()
            self.assertEqual((info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)),
                             (os.getuid(), os.getgid(), 0o700))
            self.assertEqual(list(lost.iterdir()), [])
        tool, _, _ = self.fixture_tool()
        namespace = tool.check_setup_layout.__func__.__globals__
        fd = os.open(mounts / "verify/lost+found", os.O_RDONLY | os.O_DIRECTORY)
        try:
            with patch.dict(namespace, STUB=False), patch.object(os, "fchown") as change_owner:
                namespace["own_formatter_directory"](fd, os.getuid(), os.getgid())
                change_owner.assert_called_once_with(fd, os.getuid(), os.getgid())
        finally:
            os.close(fd)
        # The previous layout can still be torn down, but FIRST cannot
        # admit an unreadable scratch directory for the inventory producer.
        os.setxattr(mounts / "verify/lost+found", "user.stub_uid_gid", b"0:0")
        self.assert_first_refuses(("authorize", "enrollment-a"), "untrusted lost+found: verify")
        self.invoke("teardown")

    def test_W44a_setup_refuses_nonempty_formatter_directory_before_readiness(self):
        put(self.root / "nonempty-formatter-directory", "")
        self.invoke("setup", status=1, reason="nonempty formatter lost+found: verify")
        self.assertFalse(self.ready.exists())
        self.assertEqual((self.root / "mnt/upms/verify/lost+found/recovered").read_text(), "fixture residue")

    def test_W44a_instance_formatter_directory_stays_root_owned(self):
        self.ledger()
        self.invoke("setup")
        put(self.public / "gate-b-enable", "enabled\n")
        lost = self.root / "mnt/upms/instance/lost+found"
        self.assertEqual(os.getxattr(lost, "user.stub_uid_gid"), b"0:0")
        with self.subTest("service-owned"):
            os.setxattr(lost, "user.stub_uid_gid", f"{os.getuid()}:{os.getgid()}".encode())
            self.assert_first_refuses(("authorize", "enrollment-a"), "untrusted lost+found: instance")
            self.assert_teardown_held("untrusted lost+found: instance")
        with self.subTest("wrong formatter group"):
            os.setxattr(lost, "user.stub_uid_gid", b"0:1")
            self.assert_first_refuses(("authorize", "enrollment-a"), "untrusted lost+found: instance")
            self.assert_teardown_held("untrusted lost+found: instance")
        os.setxattr(lost, "user.stub_uid_gid", b"0:0")
        self.invoke("teardown")

    def discard_verify_mapping(self):
        self.unmount_observation("verify")
        (self.root / "dev/mapper/upms-verify").unlink()
        for path in ("sys/block/dm-1", "sys/block/loop1"):
            shutil.rmtree(self.root / path)
        for path in ("sys/dev/block/253:1", "sys/dev/block/7:1"):
            (self.root / path).unlink()

    def test_W32b_W39a_G03d_G04_interrupted_open_full_producer_matrix(self):
        for earlier in (False, True):
            for physical in ("usable", "incomplete", "absent", "ambiguous"):
                with self.subTest(earlier=earlier, physical=physical):
                    self.setUp()
                    self.invoke("setup")
                    reserved = self.seed_interrupted_open()
                    if earlier:
                        self.reboot(keep=("verify",) if physical != "absent" else ())
                    if physical == "incomplete":
                        self.unmount_observation("verify")
                    if physical == "ambiguous":
                        (self.root / "dev/mapper/upms-verify").unlink()
                    if not earlier and physical == "absent":
                        self.discard_verify_mapping()
                    before = self.snapshot_files()
                    if earlier and physical != "absent":
                        self.invoke("open", installed=True, status=1,
                                    reason="earlier_boot_mapping_present_or_ambiguous")
                        self.assertEqual(self.snapshot_files(), before)
                    elif physical in ("incomplete", "ambiguous"):
                        self.invoke("open", installed=True, status=1, reason="unpublished_mapping_unverified")
                        self.assertEqual(self.snapshot_files(), before)
                    else:
                        self.invoke("open", installed=True)
                        final = self.read()
                        verify = next(row for row in final.current if row.name == "verify")
                        if physical == "usable":
                            self.assertEqual(verify.filesystem_uuid, reserved)
                            self.assertEqual(verify.protection.generation, 1)
                        else:
                            prior = next(row for row in final.retired if row.name == "verify")
                            self.assertEqual(prior.reason, "restart" if earlier else "abandoned-open")
                            self.assertEqual(prior.filesystem_uuid, reserved)
                            self.assertEqual(verify.protection.generation, 2)
                            self.assertNotEqual(verify.filesystem_uuid, reserved)
                        self.assertEqual(self.trace_rows()[-1], "observe-publish_readiness")
                    self.assert_no_close()

    def test_W31b_W32a_G03b_close_hold_precedes_open_cleanup_and_retry(self):
        self.invoke("setup")
        self.seed_interrupted_open()
        current = next(row for row in self.read().current if row.name == "decompress")
        fields = ["exact", "enrollment-a", "1", "decompress", "1", current.filesystem_uuid, "a" * 64]
        state = json.loads(self.state.read_text())
        state["requests"]["exact"] = {"fields": fields, "boot": BOOT, "step": "intent"}
        self.state.write_text(json.dumps(state, sort_keys=True, separators=(",", ":")) + "\n")
        with self.manifest.open("a") as manifest:
            manifest.write("\t".join(("intent", *fields, BOOT)) + "\n")
        for physical in ("usable", "unmounted", "absent"):
            with self.subTest(physical=physical):
                if physical == "unmounted":
                    self.unmount_observation("decompress")
                    self.discard_verify_mapping()
                elif physical == "absent":
                    (self.root / "dev/mapper/upms-decompress").unlink()
                    shutil.rmtree(self.root / "sys/block/dm-2")
                before = self.snapshot_files()
                commands = self.commands.read_bytes()
                self.invoke("open", installed=True, status=1, reason="interrupted_close")
                self.invoke("rekey", "exact", status=1, reason="B-0d")
                self.assertEqual(self.snapshot_files(), before)
                self.assertEqual(self.commands.read_bytes(), commands)

    def test_W24a_W04h_RB02_G04_supervisor_first_policy_projection(self):
        self.ledger()
        self.invoke("setup")
        self.ready.unlink()
        affected = tuple(("scratch:" + name, 1) for name in NAMES[1:])
        wrong = model._record("policy_taint_observed", 0, ("incident-a", affected[:1], "a"*64, "supervisor"), model.ZERO)
        self.ledger(policy=(wrong,))
        before = self.snapshot_files()
        self.invoke("project-policy", status=1, reason="policy witness affected set differs")
        self.assertEqual(self.snapshot_files(), before)
        witness = model._record("policy_taint_observed", 0, ("incident-a", affected, "a"*64, "supervisor"), model.ZERO)
        self.ledger(policy=(witness,))
        self.invoke("project-policy")
        self.assert_owner_steps("project_supervisor_policy_incident", "persist_generation_taint",
                                "clear_policy_guard", "finish_policy_invalidation")
        state = self.read()
        self.assertEqual(state.policy_receipts, ((witness.digest, "incident-a", "supervisor"),))
        self.assertIsNone(state.incident)
        self.assertTrue(all(row.tainted for row in state.current[1:]))
        self.assertFalse(self.ready.exists())
        trace = self.trace_rows()
        self.assertLess(trace.index("policy-project-manifest-after-parent-sync"),
                        trace.index("persist_generation_taint-manifest-after-rename"))
        self.ledger()
        self.invoke("open", installed=True, status=1, reason="projected_policy_witness_missing")

    def test_W24b_W04h_RB02_G04_owner_first_policy_receipt_before_clear(self):
        self.ledger()
        self.invoke("setup")
        self.pattern.write_text("|unexpected-handler\n")
        self.invoke("policy-check", status=1, reason="core pattern")
        self.assert_owner_steps("withdraw_policy_readiness", "record_policy_incident")
        self.assertFalse(self.ready.exists())
        initial = self.read()
        self.assertTrue(initial.policy_guard[0])
        refs = tuple(("scratch:" + name, ordinal) for name, ordinal in initial.incident.affected)
        witness = model._record("policy_taint_observed", 0, (initial.incident.identity, refs, "b"*64), model.ZERO)
        self.ledger(policy=(witness,))
        self.invoke("project-policy")
        final = self.read()
        self.assertEqual(final.policy_guard, (False, "-"))
        self.assertEqual(final.policy_receipts, ((witness.digest, initial.incident.identity, "owner_tool"),))
        trace = self.trace_rows()
        self.assertLess(trace.index("policy-withdraw-after-parent-sync"), trace.index("policy-sampling-state-before-file-sync"))
        self.assertLess(trace.index("clear_policy_guard-state-after-parent-sync"),
                        trace.index("clear_policy_guard-manifest-after-rename"))
        self.assert_no_close()

    def test_W23a_policy_independent_refusals_before_fixture_device_effect(self):
        for name, relative, value, reason in (
                ("swap", "proc/swaps", "some swap\n", "active swap"),
                ("resume", "sys/power/resume", "1:1\n", "resume device"),
                ("hibernation", "sys/power/state", "disk\n", "hibernation"),
                ("crash", "sys/kernel/kexec_crash_loaded", "1\n", "crash kernel"),
                ("pipe", "proc/sys/kernel/core_pattern", "|handler\n", "core pattern"),
                ("socket", "proc/sys/kernel/core_pattern", "@/socket\n", "core pattern"),
                ("unreadable", "proc/sys/kernel/core_pattern", None, "core pattern")):
            with self.subTest(name=name):
                self.setUp()
                path = self.root / relative
                if value is None:
                    path.unlink()
                else:
                    path.write_text(value)
                self.invoke("setup", status=1, reason=reason)
                self.assertFalse(self.commands.exists())
                self.assertFalse(self.ready.exists())

    def test_W04g_W09b_restore_kills_and_sync_faults_at_publisher(self):
        self.invoke("setup")
        original = self.snapshot_files()
        cuts = [
            "restore-withdraw-before-unlink", "restore-withdraw-after-unlink",
            "restore-withdraw-after-parent-sync",
            *(f"{publisher}-{cut}" for publisher in ("restore-serial", "restore-event-journal", "restore-event-state", "restore-event-manifest")
              for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync")),
        ]
        for cut in cuts:
            for fault in (False, True) if cut.endswith(("before-file-sync", "after-rename", "after-unlink")) else (False,):
                with self.subTest(cut=cut, fault=fault):
                    self.restore_files(original)
                    if fault:
                        self.invoke("restore", "instance", status=1, reason="fixture sync fault", sync_fault=cut)
                    else:
                        self.invoke("restore", "instance", status=KILLED, cut=cut)
                    committed = cut.endswith(RENAMED)
                    if cut == "restore-withdraw-before-unlink":
                        reason = None
                    elif (cut.startswith(("restore-withdraw", "restore-event-journal"))
                          or cut.startswith("restore-serial") and not committed):
                        reason = "readiness is unavailable"
                    else:
                        reason = "owner_restore_pending_provenance"
                    self.assert_torn_or_complete("open", reason, installed=True)
                    self.assertFalse(self.journal.exists())
                    events = self.read().restores
                    self.assertEqual(len(events), int(reason == "owner_restore_pending_provenance"))
        self.assert_no_close()

    def test_W04f_W02_owner_enrollment_cuts_and_independent_readback(self):
        self.stopped_live_fixture()
        switch = self.public / "gate-b-enable"
        original = self.snapshot_files()
        for store in ("journal", "state", "manifest"):
            for cut in PUBLISH_CUTS:
                for fault in (False, True) if cut in ("before-file-sync", "after-rename") else (False,):
                    with self.subTest(store=store, cut=cut, sync_error=fault):
                        self.restore_files(original)
                        switch.write_text("enabled\n")
                        label = f"authorize_first_enrollment-{store}-{cut}"
                        if fault:
                            self.invoke("authorize", "enrollment-a", status=1, reason="fixture sync fault",
                                        sync_fault=label)
                        else:
                            self.invoke("authorize", "enrollment-a", status=KILLED, cut=label)
                        switch.write_text("disabled\n")
                        committed = store == "manifest" and cut in RENAMED
                        self.assertEqual(self.invoke("status").stdout.strip(), "current")
                        self.assertEqual(self.ready.read_bytes(), original[self.ready])
                        self.assertFalse(self.journal.exists())
                        if committed:
                            self.assertEqual(self.read().enrollment[-1], "pending")
                        else:
                            self.assertIsNone(self.read().enrollment)
                            self.assertEqual(self.state.read_bytes(), original[self.state])
                            self.invoke("authorize", "enrollment-a", status=1, reason="switch")
                            switch.write_text("enabled\n")
                            self.invoke("authorize", "enrollment-a")
                            self.assertEqual(self.read().enrollment[-1], "pending")

    def test_W04h_owner_first_sampling_and_incident_publication_cuts(self):
        self.invoke("setup")
        self.pattern.write_text("|handler\n")
        original = self.snapshot_files()
        labels = [
            "policy-withdraw-before-unlink", "policy-withdraw-after-unlink", "policy-withdraw-after-parent-sync",
            *(f"{publisher}-{store}-{cut}"
              for publisher in ("policy-sampling", "policy-incident")
              for store in ("journal", "state", "manifest")
              for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync")),
        ]
        for label in labels:
            can_fail = label.endswith(("before-file-sync", "after-rename", "after-unlink"))
            for fail_sync in (False, True) if can_fail else (False,):
                with self.subTest(label=label, sync_error=fail_sync):
                    self.restore_files(original)
                    if fail_sync:
                        self.invoke("policy-check", status=1, reason="fixture sync fault", sync_fault=label)
                    else:
                        self.invoke("policy-check", status=KILLED, cut=label)
                    self.pattern.write_text("core.%p\n")
                    committed = label.endswith(("after-rename", "after-parent-sync"))
                    if label.endswith("before-unlink"):
                        reason = None
                    elif label.startswith(("policy-withdraw", "policy-sampling-journal")) or (
                            label.startswith("policy-sampling-state") and not committed):
                        reason = "readiness is unavailable"
                    elif label.startswith(("policy-sampling", "policy-incident-journal")) or (
                            label.startswith("policy-incident-state") and not committed):
                        reason = "interrupted owner policy sample"
                    else:
                        reason = "policy incident requires exact projection"
                    self.assert_torn_or_complete("open", reason, installed=True)
                    self.pattern.write_text("|handler\n")
                    self.assert_no_close()

    def test_W04i_boot_serial_reservation_intent_and_current_publication_cuts(self):
        publishers = ("serial-verify",
                      *(f"{op}-verify-{store}"
                        for op in ("reserve_generation", "record_open_intent", "publish_generation")
                        for store in ("journal", "state", "manifest")))
        for entry in ("setup", "open"):
            for publisher in publishers:
                for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync"):
                    for fault in (False, True) if cut in ("before-file-sync", "after-rename") else (False,):
                        with self.subTest(entry=entry, publisher=publisher, cut=cut, sync_error=fault):
                            self.check_boot_publication_cut(entry, publisher, cut, fault)

    def check_boot_publication_cut(self, entry, publisher, cut, fault):
        self.setUp()
        installed = entry == "open"
        if installed:
            self.invoke("setup")
            self.reboot()
        label = publisher + "-" + cut
        if fault:
            self.invoke(entry, installed=installed, status=1, reason="fixture sync fault", sync_fault=label)
        else:
            self.invoke(entry, installed=installed, status=KILLED, cut=label)
        self.assertFalse(self.ready.exists())
        renamed = cut in ("after-rename", "after-parent-sync")
        recorded = json.loads(self.state.read_text())["volumes"]["verify"]
        observed = [row for row in recorded if row["boot"] == self.boot.read_text().strip()]
        if publisher == "serial-verify" and renamed or publisher == "reserve_generation-verify-state":
            successor = json.loads(self.journal.read_text())["successor_state"]
            reserved = json.loads(successor)["volumes"]["verify"][-1]
            self.assertIn(f"generation_serial\tverify\t{reserved['number'] + 1}\n", self.serials.read_text())
            observed = [reserved]
        self.assert_torn_or_complete(entry, installed=installed)
        manifest = self.read()
        abandoned = publisher == "record_open_intent-verify-manifest" or (
            publisher == "record_open_intent-verify-state" and renamed)
        verify = next(row for row in manifest.current if row.name == "verify")
        number = verify.protection.generation
        self.assertEqual(number, 1 + installed + abandoned)
        if abandoned:
            self.assert_owner_steps("retire_interrupted_open")
            old = next(row for row in manifest.retired if row.generation == number - 1
                       and row.name == "verify")
            self.assertEqual((old.reason, old.filesystem_uuid), ("abandoned-open", observed[-1]["fs"]))
        elif observed:
            self.assertEqual(verify.filesystem_uuid, observed[-1]["fs"])
        self.assertIn(f"generation_serial\tverify\t{number + 1}\n", self.serials.read_text())
        if installed:
            self.assert_owner_steps("record_restart_retirement")
        self.assert_no_close()

    def test_W04f_active_manifest_and_private_state_publication_cuts(self):
        self.stopped_live_fixture()
        self.invoke("authorize", "enrollment-a")
        line = self.read().enrollment
        self.ledger((model._record("enrolled", 0, tuple(line[:4]), model.ZERO),))
        original = self.snapshot_files()
        for store in ("journal", "state", "manifest"):
            for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync"):
                for fail_sync in (False, True) if cut in ("before-file-sync", "after-rename") else (False,):
                    with self.subTest(store=store, cut=cut, sync_error=fail_sync):
                        self.restore_files(original)
                        label = "activate_enrollment-" + store + "-" + cut
                        if fail_sync:
                            self.invoke("activate", status=1, reason="fixture sync fault", sync_fault=label)
                        else:
                            self.invoke("activate", status=KILLED, cut=label)
                        self.assertEqual(self.ready.read_bytes(), original[self.ready])
                        if store == "manifest" and cut.endswith(("rename", "parent-sync")):
                            self.assertEqual(self.read().enrollment[-1], "active")
                            self.assertEqual(self.invoke("status").stdout.strip(), "current")
                        else:
                            self.assertEqual(self.invoke("status").stdout.strip(), "current")
                            self.assertEqual(self.read().enrollment[-1], "pending")
                            self.assertEqual(self.state.read_bytes(), original[self.state])
                            self.invoke("activate")
                            self.assertEqual(self.read().enrollment[-1], "active")
                        self.assertFalse(self.journal.exists())

    def test_W04h_policy_guard_receipt_taint_and_clear_publication_cuts(self):
        self.ledger()
        self.invoke("setup")
        affected = tuple(("scratch:" + name, 1) for name in NAMES[1:])
        witness = model._record("policy_taint_observed", 0, ("incident-a", affected, "a"*64, "supervisor"), model.ZERO)
        self.ledger(policy=(witness,))
        original = self.snapshot_files()
        labels = [
            "policy-project-withdraw-before-unlink",
            "policy-project-withdraw-after-unlink",
            "policy-project-withdraw-after-parent-sync",
            *(f"{publisher}-{store}-{cut}"
              for publisher in ("policy-project", "persist_generation_taint", "clear_policy_guard",
                                "finish_policy_invalidation")
              for store in ("journal", "state", "manifest")
              for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync")),
        ]
        for label in labels:
            can_fail = label.endswith(("before-file-sync", "after-rename", "after-unlink"))
            for fail_sync in (False, True) if can_fail else (False,):
                with self.subTest(label=label, sync_error=fail_sync):
                    self.restore_files(original)
                    if fail_sync:
                        self.invoke("project-policy", status=1, reason="fixture sync fault", sync_fault=label)
                    else:
                        self.invoke("project-policy", status=KILLED, cut=label)
                    renamed = label.endswith(("after-rename", "after-parent-sync"))
                    pending = label.startswith(("policy-project-withdraw", "policy-project-journal")) or (
                        label.startswith("policy-project-state") and not renamed)
                    finished = label.startswith("finish_policy_invalidation-manifest") and renamed
                    reason = ("supervisor_policy_incident_awaiting_owner_projection" if pending else
                              "readiness is unavailable" if finished else "policy incident requires exact projection")
                    self.invoke("open", installed=True, status=1, reason=reason)
                    self.assertFalse(self.journal.exists())
                    if label.startswith("clear_policy_guard") and not (
                            "-manifest-" in label and renamed):
                        self.assertEqual(self.read().policy_guard, (True, "incident-a"))
                        self.assertEqual(self.read().policy_receipts, ((witness.digest, "incident-a", "supervisor"),))
                    if not finished:
                        self.invoke("project-policy")
                    manifest = self.read()
                    self.assertEqual(manifest.policy_receipts, ((witness.digest, "incident-a", "supervisor"),))
                    self.assertEqual(manifest.policy_guard, (False, "-"))
                    self.assertTrue(all(row.tainted for row in manifest.current if row.name != "instance"))
                    self.assertFalse(self.ready.exists())
                    self.assert_no_close()

    def test_W04i_W03b_boot_reservation_serial_cut_recovers_exactly(self):
        self.invoke("setup", status=KILLED, cut="serial-verify-after-parent-sync")
        self.assertFalse(self.ready.exists())
        exact = self.snapshot_files()
        self.assertEqual(self.invoke("status").stdout.strip(), "absent")
        self.assertFalse(self.journal.exists())
        raw = json.loads(exact[self.journal])["successor_state"]
        reserved = json.loads(raw)["volumes"]["verify"][-1]
        for damage in ("missing journal", "wrong serial", "successor bytes", "successor serial jump"):
            with self.subTest(damage=damage):
                self.restore_files(exact)
                reason = "history missing beneath serial"
                if damage == "missing journal":
                    self.journal.unlink()
                elif damage == "wrong serial":
                    self.serials.write_bytes(exact[self.serials].replace(b"restore_serial\t0\n", b"restore_serial\t1\n"))
                else:
                    journal = json.loads(exact[self.journal])
                    successor = json.loads(raw)
                    if damage == "successor bytes":
                        successor["publication_id"] = "forged"
                        reason = "invalid owner publication journal"
                    else:
                        successor["generation_serials"]["verify"] += 1
                        reason = "owner publication journal differs"
                    altered = json.dumps(successor, sort_keys=True, separators=(",", ":")) + "\n"
                    journal["successor_state"] = altered
                    if damage == "successor serial jump":
                        journal["after_state"] = hashlib.sha256(altered.encode("ascii")).hexdigest()
                    self.journal.write_text(json.dumps(journal, sort_keys=True, separators=(",", ":")) + "\n")
                before = self.snapshot_files()
                self.invoke("status", status=1, reason=reason)
                self.assertEqual(self.snapshot_files(), before)
        for publisher in ("state", "manifest"):
            for cut in PUBLISH_CUTS:
                with self.subTest(publisher=publisher, cut=cut):
                    self.restore_files(exact)
                    self.invoke("status", status=KILLED, cut=f"publication-forward-{publisher}-{cut}")
                    self.assertEqual(self.invoke("status").stdout.strip(), "absent")
                    self.assertIn(f"opening\tverify\t{reserved['number']}\t{reserved['fs']}\t",
                                  self.manifest.read_text())
                    self.assertFalse(self.journal.exists())
        self.assert_torn_or_complete("setup")
        verify = next(row for row in self.read().current if row.name == "verify")
        self.assertEqual(verify.filesystem_uuid, reserved["fs"])
        self.assert_no_close()

    def test_W03b_owner_status_refuses_interior_generation_and_serial_loss(self):
        self.invoke("setup")
        self.reboot()
        self.invoke("open", installed=True)
        original = self.manifest.read_text()
        without_retired = "".join(row for row in original.splitlines(keepends=True)
                                  if not row.startswith("ret\tverify\t1\t"))
        self.assertNotEqual(original, without_retired)
        self.manifest.write_text(without_retired)
        self.invoke("status", status=1, reason="manifest differs from the durable owner prefix")
        self.manifest.write_text(original)
        private = self.state.read_bytes()
        lost = json.loads(private)
        lost["volumes"]["verify"].pop(0)
        self.state.write_text(json.dumps(lost, sort_keys=True, separators=(",", ":")) + "\n")
        self.manifest.write_text(without_retired)
        self.invoke("status", status=1, reason="held: generation history missing beneath serial")
        self.state.write_bytes(private)
        self.manifest.write_text(original)
        self.serials.unlink()
        self.invoke("status", status=1, reason="owner serial document missing")

    def test_W04i_initial_serials_and_setup_journal_kill_matrix(self):
        labels = (
            *(f"{publisher}-{cut}" for publisher in
              ("initial-serials", "setup-state-journal", "setup-state-state", "setup-state-manifest")
              for cut in PUBLISH_CUTS),
            "initial-serials", "publication-before-unlink", "publication-after-unlink",
            "publication-after-parent-sync",
        )
        for label in labels:
            with self.subTest(label=label):
                self.setUp()
                self.invoke("setup", status=KILLED, cut=label)
                self.assertFalse(self.key.exists())
                self.assertFalse(any(self.store.iterdir()))
                had_serials = self.serials.exists()
                self.assert_torn_or_complete("setup")
                self.assertFalse(self.journal.exists())
                if had_serials:
                    self.assertEqual(self.trace_rows().count("initial-serials-before-file-sync"), 1)
                self.assertEqual(self.commands.read_text().splitlines().count("cryptsetup luksFormat"), 1)
                self.assert_no_close()

    def test_W04i_initial_serials_do_not_override_ready_residue(self):
        self.invoke("setup", status=KILLED, cut="initial-serials-after-parent-sync")
        self.ready.symlink_to("absent")
        serials = self.serials.read_bytes()
        self.invoke("setup", status=1, reason="held: owner history missing")
        self.assertEqual(self.serials.read_bytes(), serials)
        self.assertTrue(self.ready.is_symlink())
        self.assertFalse(self.commands.exists())

    def test_W04i_W04k_replay_is_exact_and_recovery_can_itself_be_interrupted(self):
        for cut in PUBLISH_CUTS:
            with self.subTest(recovery="forward", cut=cut):
                self.setUp()
                self.invoke("setup", status=KILLED, cut="setup-state-state-after-rename")
                private = self.state.read_bytes()
                self.invoke("setup", status=KILLED, cut="publication-forward-manifest-" + cut)
                self.assertEqual(self.state.read_bytes(), private)
                self.assert_torn_or_complete("setup")
                self.assertFalse(self.journal.exists())
            with self.subTest(recovery="rollback", cut=cut):
                self.setUp()
                self.stopped_live_fixture()
                prefix = self.state.read_bytes(), self.manifest.read_bytes(), self.ready.read_bytes()
                self.invoke("authorize", "enrollment-a", status=KILLED,
                            cut="authorize_first_enrollment-state-after-rename")
                self.invoke("status", status=KILLED, cut="publication-rollback-state-" + cut)
                self.assertEqual(self.invoke("status").stdout.strip(), "current")
                self.assertEqual((self.state.read_bytes(), self.manifest.read_bytes(), self.ready.read_bytes()), prefix)
                self.assertFalse(self.journal.exists())

    def test_W04h_W04i_W04k_stale_private_and_reverted_manifest_hold(self):
        self.invoke("setup")
        original = self.snapshot_files()
        swaps = self.root / "proc/swaps"
        clean = swaps.read_text()
        swaps.write_text(clean + "/fixture-only/active.swap file 1024 0 -2\n")
        self.invoke("policy-check", status=1, reason="active swap")
        swaps.write_text(clean)
        incident = self.manifest.read_bytes()
        guarded = self.state.read_bytes()
        self.assertTrue(self.read().policy_guard[0])
        for side in ("private", "manifest"):
            with self.subTest(side=side):
                self.state.write_bytes(original[self.state] if side == "private" else guarded)
                self.manifest.write_bytes(original[self.manifest] if side == "manifest" else incident)
                before = self.snapshot_files()
                self.invoke("status", status=1, reason="manifest differs from the durable owner prefix")
                self.assertEqual(self.snapshot_files(), before)
        self.state.write_bytes(original[self.state])
        self.manifest.write_bytes(incident)
        self.reboot()
        self.invoke("open", installed=True, status=1, reason="manifest differs from the durable owner prefix")
        self.assertEqual(self.manifest.read_bytes(), incident)
        self.assertFalse(self.ready.exists())
        self.assert_no_close()

    def test_W04i_W04k_forged_or_mismatched_journal_holds(self):
        self.stopped_live_fixture()
        self.invoke("authorize", "enrollment-a", status=KILLED,
                    cut="authorize_first_enrollment-state-after-rename")
        original = self.snapshot_files()
        journal = json.loads(original[self.journal])
        for field in ("before_manifest", "after_manifest", "after_state", "before_state",
                      "rollback_state", "operation", "wrong mode", "malformed"):
            with self.subTest(field=field):
                self.journal.write_bytes(original[self.journal])
                self.journal.chmod(0o600)
                reason = "owner publication journal differs from the durable owner prefix"
                if field == "wrong mode":
                    self.journal.chmod(0o644)
                    reason = "owner publication journal unreadable or untrusted"
                elif field == "malformed":
                    self.journal.write_bytes(b'{"format":1,"format":1}\n')
                    reason = "invalid owner publication journal"
                else:
                    forged = {**journal, field: "a" * 64}
                    if field == "operation":
                        forged.update(operation="boot-intent", rollback_state=None)
                    elif field == "rollback_state":
                        predecessor = json.loads(journal["rollback_state"])
                        predecessor["publication_id"] = "different-predecessor"
                        forged[field] = json.dumps(predecessor, sort_keys=True, separators=(",", ":")) + "\n"
                        reason = "invalid owner publication journal"
                    elif field == "before_state":
                        reason = "invalid owner publication journal"
                    self.journal.write_text(json.dumps(forged,
                                                       sort_keys=True, separators=(",", ":")) + "\n")
                before = self.snapshot_files()
                self.invoke("status", status=1, reason=reason)
                self.assertEqual(self.snapshot_files(), before)
        self.journal.write_bytes(original[self.journal])
        tool, _, _ = self.fixture_tool()
        journal_info = self.journal.stat()
        fstat = os.fstat

        def wrong_owner(fd):
            info = fstat(fd)
            if (info.st_dev, info.st_ino) != (journal_info.st_dev, journal_info.st_ino):
                return info
            return SimpleNamespace(st_mode=info.st_mode, st_nlink=info.st_nlink, st_uid=info.st_uid + 1)

        before = self.snapshot_files()
        with patch.object(os, "fstat", side_effect=wrong_owner):
            with self.assertRaisesRegex(ValueError, "owner publication journal unreadable or untrusted"):
                tool.locked("status", [])
        self.assertEqual(self.snapshot_files(), before)
        self.assertEqual(self.invoke("status").stdout.strip(), "current")
        self.assertIsNone(self.read().enrollment)

    def test_W04k_stale_private_and_journal_cannot_erase_public_incident(self):
        self.invoke("setup", status=KILLED, cut="publish_generation-diag-state-after-rename")
        stale = {path: path.read_bytes() for path in (self.state, self.journal)}
        self.assert_torn_or_complete("setup")
        swaps = self.root / "proc/swaps"
        clean = swaps.read_text()
        swaps.write_text(clean + "/fixture-only/active.swap file 1024 0 -2\n")
        self.invoke("policy-check", status=1, reason="active swap")
        swaps.write_text(clean)
        manifest = self.manifest.read_bytes()
        incident = self.read().incident
        self.assertIsNotNone(incident)
        self.assertTrue(self.read().policy_guard[0])
        self.restore_files(stale)
        for entry in ("status", "open"):
            if entry == "open":
                self.reboot()
            before = self.snapshot_files()
            self.invoke(entry, installed=entry == "open", status=1,
                        reason="owner publication journal differs from the durable owner prefix")
            self.assertEqual(self.snapshot_files(), before)
            self.assertEqual(self.manifest.read_bytes(), manifest)
            self.assertEqual(self.read().incident, incident)
            self.assertTrue(self.read().policy_guard[0])
        self.assert_no_close()

    def test_W04h_private_latch_clear_requires_committed_publication(self):
        self.invoke("setup")
        self.invoke("policy-check", status=KILLED, cut="policy-sampled-manifest-after-parent-sync")
        self.assertTrue(self.journal.exists())
        self.assertNotIn("sampling", json.loads(self.state.read_bytes()))
        self.invoke("open", status=1, reason="interrupted owner policy sample", installed=True)
        self.assertTrue(json.loads(self.state.read_bytes())["sampling"])
        self.assertFalse(self.ready.exists())
        self.assertFalse(self.journal.exists())

    def test_W04i_boot_settled_private_rollback_replans_readiness(self):
        for publisher, cut in (("journal", "after-rename"), ("state", "after-rename"),
                               ("manifest", "after-file-sync")):
            with self.subTest(publisher=publisher):
                self.setUp()
                self.invoke("setup", status=KILLED, cut=f"boot-settled-{publisher}-{cut}")
                self.assertFalse(self.ready.exists())
                self.assertEqual(self.invoke("status").stdout.strip(), "absent")
                self.assertEqual(json.loads(self.state.read_bytes())["phase"], "booting")
                self.assertEqual(self.read().boot_state, (BOOT, "booting"))
                self.assert_torn_or_complete("setup")
                self.assert_owner_steps("publish_readiness")

    def test_W04i_setup_checkpoint_resume_preserves_key_header_and_backings(self):
        cuts = (
            ("setup-state-state-after-parent-sync", None),
            ("instance-key-before-publish", None), ("instance-key-synced-unnamed", None),
            ("instance-key-linked", None), ("instance-key", None), ("instance-header", None),
            *((f"backing-created-{name}", f"unadmitted backing after allocation intent: {name}") for name in NAMES),
            *((f"backing-{name}", None) for name in NAMES),
            *((f"{stage}-{name}", "unpublished_mapping_unverified")
              for name in NAMES for stage in ("mapped", "formatted")),
            ("mounted-instance", None),
            *((f"mounted-{name}", "scratch_scope_unproved") for name in scratch.SCOPES),
            ("install-script", None), ("install-unit", None), ("enable-unit", None),
        )
        for cut, reason in cuts:
            with self.subTest(cut=cut):
                self.setUp()
                self.invoke("setup", status=KILLED, cut=cut)
                key = (self.key.stat().st_ino, self.key.read_bytes()) if self.key.exists() else None
                backings = {p: p.stat().st_ino for p in self.store.glob("*.img")}
                self.assert_torn_or_complete("setup", reason)
                if key:
                    self.assertEqual((self.key.stat().st_ino, self.key.read_bytes()), key)
                self.assertEqual({p: p.stat().st_ino for p in backings}, backings)
                if self.commands.exists():
                    self.assertLessEqual(self.commands.read_text().splitlines().count("cryptsetup luksFormat"), 1)
                    self.assert_no_close()

    def test_W04i_installed_boot_reopen_cuts_keep_the_instance_key(self):
        for cut, reason in (("instance-reopen-intent", None), ("mapped-instance", "unpublished_mapping_unverified"),
                            ("mounted-instance", None),
                            ("mapped-verify", "unpublished_mapping_unverified"),
                            ("mounted-verify", "scratch_scope_unproved"),
                            ("scratch-rows-verify-state-after-parent-sync", None)):
            with self.subTest(cut=cut):
                self.setUp()
                self.invoke("setup")
                instance = self.read().current[0]
                key = self.key.stat().st_ino, self.key.read_bytes()
                self.reboot()
                self.invoke("open", installed=True, status=KILLED, cut=cut)
                before = self.snapshot_files()
                self.assert_torn_or_complete("open", reason, installed=True)
                if reason == "scratch_scope_unproved":
                    self.assertEqual(self.snapshot_files(), before)
                if reason is None:
                    reopened = self.read().current[0]
                    self.assertEqual((reopened.protection, reopened.filesystem_uuid),
                                     (instance.protection, instance.filesystem_uuid))
                self.assertEqual((self.key.stat().st_ino, self.key.read_bytes()), key)
                self.assertEqual(self.commands.read_text().splitlines().count("cryptsetup luksFormat"), 1)
                self.assert_no_close()

    def test_W04i_same_boot_instance_reopen_refuses_replaced_persistent_role(self):
        self.invoke("setup")
        self.reboot()
        self.invoke("open", installed=True, status=KILLED, cut="mounted-instance")
        role = self.root / "mnt/upms/instance/live"
        role.rename(role.with_name("old-live"))
        role.mkdir(mode=0o700)
        prefix = self.snapshot_files()
        self.invoke("open", installed=True, status=1, reason="reopened instance role identity differs")
        self.assertEqual(self.snapshot_files(), prefix)
        self.assert_no_close()

    def test_W23a_W04h_violations_without_readiness_record_exact_live_set(self):
        clean_swap = "Filename Type Size Used Priority\n"
        failed_swap = clean_swap + "/fixture-only/private.swap file 1024 0 -2\n"
        for timing in ("during-open", "after-interruption"):
            with self.subTest(timing=timing):
                self.setUp()
                self.invoke("setup")
                self.reboot()
                if timing == "during-open":
                    put(self.root / "swap-on-verify-mount", failed_swap)
                else:
                    self.invoke("open", installed=True, status=KILLED, cut="observe-open_mapping")
                    put(self.root / "proc/swaps", failed_swap)
                result = self.invoke("open", installed=True, status=1, reason="active swap")
                self.assertNotIn("private.swap", result.stderr)
                observed = self.read()
                self.assertEqual(observed.incident.affected, (("verify", 2),))
                self.assertEqual(observed.policy_guard, (True, observed.incident.identity))
                self.assertFalse(self.ready.exists())
                put(self.root / "proc/swaps", clean_swap)
                self.invoke("open", installed=True, status=1, reason="policy incident requires exact projection")
                self.assertFalse(self.ready.exists())
                self.assert_no_close()

    def test_W23a_installed_boot_entry_policy_refuses_without_leaking_swap_path(self):
        self.invoke("setup")
        self.reboot()
        put(self.root / "proc/swaps", "Filename Type Size Used Priority\n/fixture-only/private.swap file 1 0 -2\n")
        before = self.commands.read_text().splitlines().count("cryptsetup open")
        result = self.invoke("open", installed=True, status=1, reason="active swap")
        self.assertNotIn("private.swap", result.stderr)
        self.assertEqual(self.commands.read_text().splitlines().count("cryptsetup open"), before)
        self.assertFalse(self.ready.exists())

    def test_W02_owner_cli_waits_for_shared_lifecycle_lock(self):
        self.invoke("setup")
        self.invoke("open")
        before = self.trace.read_bytes(), self.commands.read_bytes()
        with self.ready.with_name("lifecycle.lock").open("rb") as held:
            fcntl.flock(held, fcntl.LOCK_SH)
            info = os.fstat(held.fileno())
            inode = f"{os.major(info.st_dev):02x}:{os.minor(info.st_dev):02x}:{info.st_ino}"
            with subprocess.Popen(self.boot_entry(), stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
                try:
                    waiter = ["->", "FLOCK", "ADVISORY", "WRITE", str(proc.pid), inode]
                    deadline = time.monotonic() + 10
                    while not any(row.split()[1:7] == waiter for row in Path("/proc/locks").read_text().splitlines()):
                        self.assertIsNone(proc.poll(), "owner exited without waiting for the lifecycle lock")
                        self.assertLess(time.monotonic(), deadline, "kernel never reported the owner as an exclusive waiter")
                        time.sleep(0.01)
                    self.assertEqual((self.trace.read_bytes(), self.commands.read_bytes()), before)
                    self.proc_sample(ref="fd")
                finally:
                    fcntl.flock(held, fcntl.LOCK_UN)
                _, stderr = proc.communicate(timeout=45)
            self.assertEqual(proc.returncode, 1, stderr)
            self.assertEqual(stderr.strip(), b"upms-luks: scratch_last_use_unproved")
        self.assertEqual(self.trace.read_bytes(), before[0])
        self.proc_sample()
        self.invoke("open")


    def test_W04j_ready_file_and_parent_sync_kill_cuts(self):
        for cut in ("before-file-sync", "after-file-sync", "after-parent-sync"):
            with self.subTest(cut=cut):
                self.setUp()
                self.invoke("setup", status=KILLED, cut="ready-" + cut)
                if cut == "after-parent-sync":
                    self.assertEqual(self.invoke("status").stdout.strip(), "current")
                else:
                    self.assertFalse(self.ready.exists())
                    self.invoke("open", installed=True, status=1, reason="readiness is unavailable")
                    self.invoke("setup", status=1, reason="readiness is unavailable")
                self.assert_no_close()

    def test_W04j_ready_rename_crash_visibility_and_observed_sync_failure(self):
        self.invoke("setup", status=KILLED, cut="ready-after-rename")
        self.assertTrue(self.ready.is_file())
        self.assertEqual(self.invoke("status").stdout.strip(), "current")
        self.assertNotIn("ready-after-parent-sync", self.trace_rows())
        self.assert_no_close()
        self.setUp()
        self.invoke("setup", status=1, reason="fixture sync fault", sync_fault="ready-after-rename")
        self.assertFalse(self.ready.exists())
        self.assertIn("ready-publication-failed", self.trace_rows())
        self.assert_no_close()

    def test_W02_W10a_withdraw_switch_after_valid_owner_plan(self):
        self.stopped_live_fixture()
        switch = self.public / "gate-b-enable"
        before = self.manifest.read_bytes(), self.ready.read_bytes(), self.state.read_bytes()
        put(self.root / "switch-off-after", "plan-authorize_first_enrollment\n")
        self.invoke("authorize", "enrollment-a", status=1, reason="switch closed")
        self.assertEqual(switch.read_bytes(), b"disabled\n")
        self.assertIn("plan-authorize_first_enrollment", self.trace_rows())
        self.assertEqual((self.manifest.read_bytes(), self.ready.read_bytes(), self.state.read_bytes()), before)

    def fixture_tool(self):
        # Execute the script's exact Python body and pin loader against the
        # same fixture data as the CLI. Fault injection starts at validation.
        self.assertEqual(self.root.parent, FIXTURE_PARENT)
        raw = self.source.read_text().split("<<'PYTHON'\n", 1)[1].rsplit("\nPYTHON", 1)[0]
        namespace = {"__name__": "owner_fixture"}
        with patch.object(sys, "argv", ["fixture", str(self.source), "--stub", str(self.root), "status"]):
            exec(compile(raw, str(self.source), "exec"), namespace)
        namespace["load_core_modules"](self.root)
        # The in-process harness bypasses the shell entry. Apply its core limit
        # to command children while preserving the test runner's hard limit.
        def run_child(command, **kwargs):
            return subprocess.run(
                ["/bin/bash", "-c", 'ulimit -Sc 0 && ulimit -Hc 0 && exec "$@"',
                 "owner-fixture", *command], **kwargs)

        namespace["subprocess"] = SimpleNamespace(run=run_child, DEVNULL=subprocess.DEVNULL, PIPE=subprocess.PIPE)
        return namespace["Tool"](self.root, None), namespace["model"], namespace["locks"]

    def test_W02_owner_revalidates_actor_state_lock_and_first_proof(self):
        self.stopped_live_fixture()
        before = self.manifest.read_bytes(), self.ready.read_bytes(), self.state.read_bytes()
        for change, reason in (("actor", "wrong owner actor"), ("state", "owner state changed after observation"),
                               ("lock", "owner acquisition changed"),
                               ("digest", "positive_owner_authorization_required"),
                               ("missing", "current_proof_required")):
            with self.subTest(change=change):
                tool, protocol, lock = self.fixture_tool()
                validate = tool.validate
                def invalidate(step, **kwargs):
                    self.assertEqual(self.trace_rows()[-1], "plan-authorize_first_enrollment")
                    if change == "actor":
                        return validate(replace(step, actor=protocol.Actor.SUPERVISOR), **kwargs)
                    if change == "state":
                        self.state.write_bytes(before[2] + b" ")
                        try:
                            return validate(step, **kwargs)
                        finally:
                            self.state.write_bytes(before[2])
                    if change == "lock":
                        previous = tool.acquisition
                        fcntl.flock(previous._legacy_child_fd(), fcntl.LOCK_UN)
                        with lock.acquire(self.root, actor="O", mode="exclusive", fixture=True,
                                          verifier=tool.verify_readiness) as fresh:
                            tool.acquisition = fresh
                            try:
                                return validate(step, **kwargs)
                            finally:
                                tool.acquisition = previous
                    evidence = kwargs.pop("evidence")
                    def withdrawn(state):
                        ev = evidence(state)
                        proofs = (replace(ev.attestations[0], digest="f"*64),) if change == "digest" else ()
                        return replace(ev, attestations=proofs)
                    return validate(step, evidence=withdrawn, **kwargs)
                tool.validate = invalidate
                with self.assertRaisesRegex(ValueError, reason):
                    tool.locked("authorize", ["enrollment-a"])
                self.assertEqual((self.manifest.read_bytes(), self.ready.read_bytes(), self.state.read_bytes()), before)
        self.invoke("authorize", "enrollment-a")
        self.assertEqual(self.read().enrollment[-1], "pending")
        self.assert_owner_steps("authorize_first_enrollment")
        line = self.read().enrollment
        enrollment = model._record("enrolled", 0, tuple(line[:4]), model.ZERO)
        self.ledger((enrollment,))
        tool, _, _ = self.fixture_tool()
        point = tool.point
        def change_ledger_tail(label):
            point(label)
            if label == "plan-activate_enrollment":
                added = model._record("attempt_probe", 1, (), enrollment.digest)
                self.ledger((enrollment, added))
        tool.point = change_ledger_tail
        with self.assertRaisesRegex(ValueError, "stale_step"):
            tool.locked("activate", [])
        self.assertEqual(self.read().enrollment, line)
        self.ledger((enrollment,))
        self.invoke("activate")
        self.assertEqual(self.read().enrollment[-1], "active")
        self.assert_owner_steps("activate_enrollment")

    def test_W02_after_plan_policy_change_records_safety_and_blocks_enrollment(self):
        self.stopped_live_fixture()
        tool, _, _ = self.fixture_tool()
        point = tool.point
        def after_plan(label):
            point(label)
            if label == "plan-authorize_first_enrollment":
                self.pattern.write_text("|fixture-handler\n")
        tool.point = after_plan
        with self.assertRaisesRegex(ValueError, "core pattern"):
            tool.locked("authorize", ["enrollment-a"])
        observed = self.read()
        self.assertIsNone(observed.enrollment)
        self.assertFalse(self.ready.exists())
        self.assertEqual(observed.incident.affected, tuple((name, 1) for name in NAMES[1:]))
        self.assertNotIn("observe-authorize_first_enrollment", self.trace_rows())

    def test_W02_policy_receipt_loss_after_taint_plan_prevents_publication(self):
        self.ledger()
        self.invoke("setup")
        affected = tuple(("scratch:" + name, 1) for name in NAMES[1:])
        witness = model._record("policy_taint_observed", 0, ("incident-a", affected, "a"*64, "supervisor"), model.ZERO)
        self.ledger(policy=(witness,))
        self.invoke("project-policy", status=KILLED, cut="policy-project-manifest-after-parent-sync")
        before = self.manifest.read_bytes(), self.state.read_bytes()
        for loss, reason in (("receipt", "owner state changed after observation"),
                             ("witness", "projected_policy_witness_missing")):
            with self.subTest(loss=loss):
                tool, _, _ = self.fixture_tool()
                point = tool.point
                def after_plan(label):
                    point(label)
                    if label != "plan-persist_generation_taint":
                        return
                    if loss == "receipt":
                        state = json.loads(before[1])
                        state.pop("policy_receipts")
                        self.state.write_text(json.dumps(state, sort_keys=True, separators=(",", ":")) + "\n")
                        self.manifest.write_bytes(b"".join(
                            row for row in before[0].splitlines(keepends=True) if not row.startswith(b"policy_receipt\t")))
                    else:
                        self.ledger()
                tool.point = after_plan
                with self.assertRaisesRegex(ValueError, reason):
                    tool.locked("project-policy", [])
                self.assertEqual(self.trace_rows()[-1], "plan-persist_generation_taint")
                self.assertFalse(any(row.tainted for row in self.read().current))
                self.manifest.write_bytes(before[0])
                self.state.write_bytes(before[1])
                self.ledger(policy=(witness,))
        self.invoke("project-policy")
        self.assertFalse(self.read().policy_guard[0])

    def test_W04h_W24a_supervisor_policy_crash_keeps_readiness_withdrawn(self):
        self.ledger()
        self.invoke("setup")
        affected = tuple(("scratch:" + name, 1) for name in NAMES[1:])
        witness = model._record("policy_taint_observed", 0, ("incident-a", affected, "a"*64, "supervisor"), model.ZERO)
        self.ledger(policy=(witness,))
        self.invoke("project-policy", status=KILLED, cut="policy-project-manifest-after-parent-sync")
        pending = self.read()
        self.assertFalse(self.ready.exists())
        self.assertEqual(pending.policy_receipts, ((witness.digest, "incident-a", "supervisor"),))
        self.assertEqual(pending.policy_guard, (True, "incident-a"))
        self.assertTrue(all(not row.tainted for row in pending.current))
        self.invoke("project-policy", status=1, reason="fixture sync fault",
                    sync_fault="persist_generation_taint-manifest-before-file-sync")
        self.assertFalse(self.ready.exists())
        self.invoke("open", installed=True, status=1, reason="policy incident requires exact projection")

    def test_RB02_W32a_P09_supplied_completion_back_check_both_directions(self):
        self.ledger()
        self.invoke("setup")
        self.ready.unlink()
        state = json.loads(self.state.read_text())
        generation = state["volumes"]["verify"][0]
        generation.update(step="retired", reason="rekey", request="req-a")
        successor = dict(generation, number=2, fs=fs_uuid(90), step="current", reason="", request="-")
        state["volumes"]["verify"].append(successor)
        state["generation_serials"]["verify"] = 3
        line = ["instance-a", "enrollment-a", "/external/ledger.json", "a"*64, "active"]
        state["enrollment"] = line
        first = model._record("enrolled", 0, tuple(line[:4]), model.ZERO)
        removal = model._record("scratch_paths_removed", 1,
                                ("scratch:verify", 1, "b"*64, "c"*64, generation["fs"]), first.digest)
        request = model._record("retirement_request", 1, (
            "scratch:verify", "req-a", line[1], 1, "scratch:verify", 1, generation["fs"], removal.digest,
        ), removal.digest)
        ack = model._record("retirement_ack", 1, ("scratch:verify", "req-a", 1, 2, BOOT), request.digest)
        fields = ["req-a", line[1], "1", "verify", "1", generation["fs"], removal.digest]
        state["requests"] = {"req-a": {"fields": fields, "boot": BOOT, "step": "completed"}}
        baseline = self.manifest.read_text().splitlines(keepends=True)
        retirement = f"ret\tverify\t1\t{generation['fs']}\t{generation['at']}\trekey\treq-a\tno\n"
        body = "".join(retirement + row.replace("cur\tverify\t1", "cur\tverify\t2").replace(generation["fs"], successor["fs"])
                       if row.startswith("cur\tverify\t") else row for row in baseline)
        policies = "policy_guard\tno\t-\n"
        done = "\t".join(("done", *fields, BOOT)) + "\n"
        body = body.replace(policies, done + policies) + "\t".join(("enrollment", *line)) + "\n"
        self.manifest.write_text(body)
        self.state.write_text(json.dumps(state, sort_keys=True, separators=(",", ":")) + "\n")
        self.serials.write_text(self.serials.read_text().replace("verify\t2", "verify\t3"))
        self.ledger((first, removal, request, ack))
        self.invoke("status")
        self.ledger((first, removal))
        self.invoke("status", status=1, reason="completed_request_authorization_missing")
        self.ledger((first, removal, request, ack))
        self.manifest.write_text(body.replace(done, "").replace("\trekey\treq-a\t", "\trestart\t-\t"))
        generation.update(reason="restart", request="-")
        state["requests"] = {}
        self.state.write_text(json.dumps(state, sort_keys=True, separators=(",", ":")) + "\n")
        self.invoke("status", status=1, reason="acknowledged owner completion missing")
        self.assert_no_close()

    def test_W34a_W04k_P10_missing_positive_disposition_proof_refuses(self):
        self.invoke("setup")
        before = self.snapshot_files()
        self.invoke("disposition", "verify", "1", status=1, reason="positive key and every-copy")
        self.assertEqual(self.snapshot_files(), before)

    def test_R13_W40_recovery_copy_names_refuse_wrong_root_and_preserve(self):
        self.invoke("setup")
        stem = "upms-b8-" + "a"*64 + "-1"
        wrong = put(self.root / "mnt/upms/diag" / f"{stem}.upmsimg", "retained\n")
        before = self.snapshot_files()
        self.invoke("teardown", status=1, reason="recovery-copy name in wrong allocation")
        self.assertEqual(self.snapshot_files(), before)
        self.assertEqual(wrong.read_text(), "retained\n")

    def test_W04k_W34a_RB02_owner_disposition_with_supplied_proof(self):
        self.ledger()
        self.invoke("setup")
        affected = tuple(("scratch:" + name, 1) for name in NAMES[1:])
        witness = model._record("policy_taint_observed", 0, ("incident-a", affected, "a"*64, "supervisor"), model.ZERO)
        self.ledger(policy=(witness,))
        self.invoke("project-policy")
        self.reboot()
        self.invoke("open", installed=True)
        marker = self.ready.read_bytes()
        retired = next(row for row in self.read().retired if row.name == "verify")
        self.assertTrue(retired.tainted)
        self.invoke("disposition", "verify", "1", status=1, reason="positive key and every-copy")
        before = self.snapshot_files()
        for field, value, reason in (("role", "scratch:diag", "current_proof_required"),
                                     ("generation", 2, "current_proof_required"),
                                     ("incident", "other-incident", "current_proof_required"),
                                     ("digest", "f"*64, "owner inputs changed after plan")):
            with self.subTest(withdrawn=field):
                tool, _, _ = self.fixture_tool()
                tool.disposition_proof = lambda *args: "b"*64
                validate = tool.validate
                def altered_scope(step, *, evidence, **kwargs):
                    self.assertEqual(self.trace_rows()[-1], "plan-owner_resolves_unbound_scratch")
                    def replaced_scope(state):
                        ev = evidence(state)
                        return replace(ev, attestations=(replace(ev.attestations[0], **{field: value}),))
                    return validate(step, evidence=replaced_scope, **kwargs)
                tool.validate = altered_scope
                with self.assertRaisesRegex(ValueError, reason):
                    tool.locked("disposition", ["verify", "1"])
                self.assertEqual((self.manifest.read_bytes(), self.state.read_bytes(), self.ready.read_bytes()),
                                 (before[self.manifest], before[self.state], marker))
        # Load the exact owner implementation in an isolated fixture interpreter.
        # Only the unavailable copy/key attestation is supplied by this harness.
        harness = r"""
import os
from pathlib import Path
import resource
import sys
root = Path(sys.argv[1])
assert os.geteuid() != 0 and root.parent == Path(os.environ.get("TMPDIR") or "/tmp").resolve()
assert root.name.startswith("upms-luks-test-")
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
source = root / "upms-luks.sh"
sys.argv = ["fixture", str(source), "--stub", str(root), "disposition"]
raw = source.read_text().split("<<'PYTHON'\n", 1)[1].rsplit("\nPYTHON", 1)[0]
ns = {"__name__": "owner_fixture"}
exec(compile(raw, str(source), "exec"), ns)
ns["load_core_modules"](root)
tool = ns["Tool"](root, None)
tool.disposition_proof = lambda state, role, number, incident: "b"*64
tool.locked("disposition", ["verify", "1"])
"""
        command = ["/usr/bin/python3", "-I", "-S", "-c", harness, self.root]
        before = self.snapshot_files()
        for store in ("journal", "state", "manifest"):
            for cut in PUBLISH_CUTS:
                with self.subTest(store=store, cut=cut):
                    self.restore_files(before)
                    put(self.root / "kill", f"owner_resolves_unbound_scratch-{store}-{cut} 1\n")
                    result = subprocess.run(command, capture_output=True, text=True, timeout=45)
                    self.assertEqual(result.returncode, KILLED, result.stderr)
                    self.assertFalse((self.root / "kill").exists())
                    self.assertEqual(self.ready.read_bytes(), marker)
                    self.assertEqual(self.invoke("status").stdout.strip(), "current")
                    self.assertFalse(self.journal.exists())
                    committed = store == "manifest" and cut in RENAMED
                    if committed:
                        self.assertEqual(self.read().dispositions, (("-", "0", "verify", "1", retired.filesystem_uuid,
                                                                   "yes", "-", "mapping-unavailable", "incident-a",
                                                                   "b"*64),))
                    else:
                        self.assertFalse(self.read().dispositions)
                        self.assertEqual(self.state.read_bytes(), before[self.state])
                        self.invoke("disposition", "verify", "1", status=1, reason="positive key and every-copy")

        self.restore_files(before)
        result = subprocess.run(command, capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, 0, result.stderr)
        (disposition,) = self.read().dispositions
        self.assertEqual(disposition, ("-", "0", "verify", "1", retired.filesystem_uuid, "yes",
                                      "-", "mapping-unavailable", "incident-a", "b"*64))
        self.assertEqual(self.ready.read_bytes(), marker)
        self.invoke("status")
        self.assert_owner_steps("owner_resolves_unbound_scratch")
        self.assert_no_close()



class SuppliedOwnerClassifier(unittest.TestCase):
    def test_P09_W04o_authorize_reregister_exact_scope_and_refusal_classifier(self):
        from tests import test_gateb_protocol as fixture

        candidate = fixture.select(fixture.enroll(fixture.owner_selected()))
        for role in model.PROFILE_SCRATCH:
            candidate = fixture.complete_role(candidate, role)
        released = fixture.release(candidate)
        changed = fixture.changed_directory(released, "custody", object_id="changed", inode=999, final="")
        with self.assertRaisesRegex(model.Refused, "current_proof_required"):
            fixture.plan(changed, model.Action.AUTHORIZE_REREGISTER, omit=model.Check.REREGISTER)
        authorized = fixture.act(changed, model.Action.AUTHORIZE_REREGISTER)
        self.assertEqual(authorized.replacement_authorization[0][1][0].object_id, "changed")
        swapped = fixture.changed_directory(authorized, "custody", inode=1000)
        with self.assertRaisesRegex(model.Refused, "owner_replacement_authorization_missing"):
            fixture.plan(swapped, model.Action.REREGISTER)
        unenrolled = fixture.act(released, model.Action.DEENROLL)
        omitted = fixture.evidence(unenrolled, omit=model.Check.TERMINAL, lock=model.LockMode.EXCLUSIVE)
        self.assertEqual(model.reconcile(unenrolled, omitted).reason, "de_enrollment_proof_required")

    def test_W04k_W34a_RB02_P10_supplied_disposition_and_before_ready_projection(self):
        from dataclasses import replace
        from tests import test_gateb_protocol as fixture

        role = model.PROFILE_SCRATCH[0]
        prepared = fixture.prepare(fixture.enroll(fixture.initial()))
        retired = fixture.settle(model.host_restart(prepared, 1))
        with self.assertRaisesRegex(model.Refused, "current_proof_required"):
            fixture.plan(retired, model.Action.DISPOSE, role, omit=model.Check.DISPOSE)
        disposed = fixture.act(retired, model.Action.DISPOSE, role)
        before_ready = model.host_restart(disposed, 2)
        step = fixture.classify(before_ready).step
        self.assertEqual(step.operation, model.Operation.PROJECT_OWNER_DISPOSITION)
        self.assertIsNone(before_ready.readiness)
        appended = fixture.assert_edge(before_ready, step)
        row = fixture.fact(appended, "owner_disposition", role)
        self.assertEqual((row.attempt, *row.data), disposed.owner_dispositions[0])
        lost = replace(appended, owner_dispositions=())
        self.assertEqual(fixture.classify(lost).reason, "owner_disposition_record_missing")

        unbound = fixture.settle(model.host_restart(fixture.settle(model.sampled_policy_violation(
            fixture.enroll(fixture.initial()))), 1))
        with self.assertRaisesRegex(model.Refused, "current_proof_required"):
            fixture.plan(unbound, model.Action.RESOLVE_UNBOUND, role, generation=1, omit=model.Check.DISPOSE)
        resolved = fixture.act(unbound, model.Action.RESOLVE_UNBOUND, role, generation=1)
        self.assertEqual(resolved.owner_dispositions[0][:3], (0, role, 1))
        self.assertFalse(any(row.kind == "owner_disposition" for row in resolved.ledger.records))
