"""B-0b witnesses through the isolated owner entry and command shims."""

import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import tempfile
import unittest

from upms import gateb_host as host
from upms import gateb_protocol as model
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
elif program in {"mkfs.ext4", "e2fsck"}:
    path = Path(args[-1])
    fs = (sys_devices / path.read_text()) / "fs"
    if program == "mkfs.ext4":
        value = args[args.index("-U") + 1]
        assert not fs.exists()
        put(fs, value)
        if path.name == "upms-instance":
            backing = (sys_block / "loop0/loop/backing_file").read_text().rstrip("\n")
            os.setxattr(backing, "user.stub_fs", value.encode())
    else:
        assert fs.exists()
elif program == "mount":
    source, target = args[-2:]
    assert not any(row["target"] == target for row in rows)
    rows.append({"target": target, "source": source, "fsroot": "/", "fstype": "ext4",
                 "maj:min": Path(source).read_text()})
    mounts.write_text(json.dumps(rows))
    (Path(target) / "lost+found").mkdir(mode=0o700)
    if Path(target).name == "instance":
        offline = Path(target).with_suffix(".offline")
        if offline.exists():
            for role in ("live", "stage", "custody"):
                (offline / role).rename(Path(target) / role)
            offline.rmdir()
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
printf '%s %s\n' "$program" "$1" >> "$root/commands"
case "$program" in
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
            features='extents metadata_csum'
            [[ ! -f "$root/no-metadata-csum" ]] || features=extents
            printf 'Filesystem UUID: %s\nFilesystem features: %s\n' "$uuid" "$features"
        fi
        ;;
    *) exit 3 ;;
esac
"""


R = Path(__file__).resolve().parents[1]
NAMES = ("instance", "verify", "decompress", "diag")
COMMANDS = ("cryptsetup", "findmnt", "fallocate", "blkid", "mkfs.ext4", "e2fsck",
            "dumpe2fs", "mount", "umount", "systemctl")
KILLED = -signal.SIGKILL


@unittest.skipIf(os.geteuid() == 0, "owner fixture must run unprivileged")
class Owner(unittest.TestCase):
    def setUp(self):
        self.addCleanup(os.umask, os.umask(0o022))
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="upms-luks-test-", dir="/tmp")))
        self.source = self.root / "upms-luks.sh"
        shutil.copyfile(R / "ops-draft/upms-luks.sh", self.source)
        self.source.chmod(0o700)
        self.owner = "fixture-owner"
        self.code = self.root / "usr/local/lib/upms-gateb"
        self.code.mkdir(parents=True)
        for name in ("gateb_protocol.py", "gateb_lock.py"):
            shutil.copyfile(R / "src/upms" / name, self.code / name)
        shim = put(self.root / "shims/driver", OWNER_SHIM)
        shim.chmod(0o700)
        query = put(self.root / "shims/query", OWNER_QUERY_SHIM)
        query.chmod(0o700)
        for command in COMMANDS:
            target = query if command in ("findmnt", "blkid", "dumpe2fs") else shim
            (shim.parent / command).symlink_to(target.name)
        (self.root / "sys/block").mkdir(parents=True)
        (self.root / "dev/mapper").mkdir(parents=True)
        put(self.root / "dev/urandom", "")
        self.boot = put(self.root / "proc/sys/kernel/random/boot_id", BOOT + "\n")
        self.pattern = put(self.root / "proc/sys/kernel/core_pattern", "core.%p\n")
        put(self.root / "proc/swaps", "Filename Type Size Used Priority\n")
        put(self.root / "sys/power/state", "freeze mem\n")
        put(self.root / "sys/power/resume", "0:0\n")
        put(self.root / "sys/kernel/kexec_crash_loaded", "0\n")
        self.ready = self.root / "run/upms-luks/ready"
        self.public = self.root / "etc/upms-luks.d"
        self.manifest = self.public / "manifest.tsv"
        self.serials = self.public / "serials.tsv"
        self.state = self.root / "etc/upms-luks/owner-v8.json"
        self.trace = self.root / "trace"
        self.commands = self.root / "commands"

    def invoke(self, *args, status=0, reason="", cut=None, installed=False, sync_fault=None):
        if cut:
            put(self.root / "kill", f"{cut} 1\n")
        if sync_fault:
            put(self.root / "sync-fault", sync_fault + "\n")
        if args == ("setup",):
            digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
            args = (*args, "--expect-sha256", digest)
        if installed:
            unit = self.root / "etc/systemd/system/upms-luks.service"
            path, *entry = shlex.split(next(row.removeprefix("ExecStart=") for row in unit.read_text().splitlines()
                                           if row.startswith("ExecStart=")))
            self.assertEqual(args, ("open",))
            source, args = self.root / path.lstrip("/"), entry
        else:
            source = self.source
            if args[0] in {"setup", "open", "teardown", "authorize"}:
                args = (*args, "--owner-user", self.owner)
        result = subprocess.run(["/bin/bash", source, "--stub", self.root, *args],
                                capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, status, (args, cut, result.stdout, result.stderr))
        self.assertIn(reason, result.stderr)
        if cut or sync_fault:
            self.assertFalse((self.root / ("kill" if cut else "sync-fault")).exists())
        return result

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
        return item["fs"]

    def snapshot_files(self):
        return {path: path.read_bytes() for path in (self.manifest, self.serials, self.ready, self.state, self.trace)
                if path.exists()}

    def assert_no_close(self):
        self.assertFalse(any(row.startswith(("cryptsetup close", "umount "))
                             for row in self.commands.read_text().splitlines()))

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

    def test_W04i_W04j_W32b_setup_plan_validate_observe_and_ready_last(self):
        self.invoke("setup")
        events = self.trace_rows()
        for operation in ("reserve_generation", "record_open_intent", "open_mapping", "publish_generation",
                          "publish_readiness"):
            plan, validate, observe = (events.index(f"{phase}-{operation}")
                                       for phase in ("plan", "validate", "observe"))
            self.assertLess(plan, validate)
            self.assertLess(validate, observe)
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
        self.assertFalse(self.state.exists())
        self.assertFalse(self.manifest.exists())
        self.assertFalse(self.ready.exists())
        self.assertFalse(any((self.root / "var/lib/upms-luks").iterdir()))

    def test_W40b_unobservable_mount_intent_refuses(self):
        self.invoke("setup")
        self.unmount_observation("verify")
        before = self.snapshot_files()
        self.invoke("teardown", status=1, reason="setup-only mount or generation scope unverified")
        self.assertEqual(self.snapshot_files(), before)
        self.assert_no_close()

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
        before = self.snapshot_files()
        self.invoke("teardown", status=1, reason="setup-only mount or generation scope unverified")
        self.assertEqual(self.snapshot_files(), before)

    def test_W04f_W10a_first_enrollment_and_activation_classifier(self):
        self.ledger()
        self.invoke("setup")
        marker = self.ready.read_bytes()
        self.invoke("authorize", "enrollment-a", status=1, reason="switch closed")
        put(self.public / "gate-b-enable", "enabled\n")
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
            *(f"{publisher}-{cut}" for publisher in ("restore-serial", "restore-event-state", "restore-event-manifest")
              for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync")),
        ]
        for cut in cuts:
            for fault in (False, True) if cut.endswith(("before-file-sync", "after-rename", "after-unlink")) else (False,):
                with self.subTest(cut=cut, fault=fault):
                    for path, content in original.items():
                        path.write_bytes(content)
                    if fault:
                        self.invoke("restore", "instance", status=1, reason="fixture sync fault", sync_fault=cut)
                    else:
                        self.invoke("restore", "instance", status=KILLED, cut=cut)
                    if cut != "restore-withdraw-before-unlink":
                        self.assertFalse(self.ready.exists())
                        self.invoke("open", installed=True, status=1)
        self.assert_no_close()

    def test_W04f_W02_owner_enrollment_cuts_and_independent_readback(self):
        self.ledger()
        self.invoke("setup")
        put(self.public / "gate-b-enable", "enabled\n")
        original = self.snapshot_files()
        for store in ("state", "manifest"):
            for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync"):
                for fault in (False, True) if cut in ("before-file-sync", "after-rename") else (False,):
                    with self.subTest(store=store, cut=cut, fault=fault):
                        for path, data in original.items():
                            path.write_bytes(data)
                        label = "authorize_first_enrollment-" + store + "-" + cut
                        if fault:
                            self.invoke("authorize", "enrollment-a", status=1, reason="fixture sync fault", sync_fault=label)
                        else:
                            self.invoke("authorize", "enrollment-a", status=KILLED, cut=label)
                        self.assertEqual(self.ready.read_bytes(), original[self.ready])
                        if store == "manifest" and cut in ("before-file-sync", "after-file-sync"):
                            self.invoke("status", status=1, reason="manifest differs")
                        elif store == "state":
                            self.assertIsNone(self.read().enrollment)
                            if cut in ("after-rename", "after-parent-sync"):
                                self.invoke("status", status=1, reason="manifest differs")
                            else:
                                self.invoke("status")
                        else:
                            self.assertEqual(self.read().enrollment[-1], "pending")
                            self.assertEqual(self.invoke("status").stdout.strip(), "current")

    def test_W04h_owner_first_sampling_and_incident_publication_cuts(self):
        self.invoke("setup")
        self.pattern.write_text("|handler\n")
        original = self.snapshot_files()
        labels = [
            "policy-withdraw-before-unlink", "policy-withdraw-after-unlink", "policy-withdraw-after-parent-sync",
            *(f"{publisher}-{store}-{cut}"
              for publisher in ("policy-sampling", "policy-incident")
              for store in ("state", "manifest")
              for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync")),
        ]
        for label in labels:
            can_fail = label.endswith(("before-file-sync", "after-rename", "after-unlink"))
            for fail_sync in (False, True) if can_fail else (False,):
                with self.subTest(label=label, sync_error=fail_sync):
                    for path, body in original.items():
                        path.write_bytes(body)
                    if fail_sync:
                        self.invoke("policy-check", status=1, reason="fixture sync fault", sync_fault=label)
                    else:
                        self.invoke("policy-check", status=KILLED, cut=label)
                    if not label.endswith("before-unlink"):
                        self.assertFalse(self.ready.exists())
                    self.assert_no_close()

    def test_W04i_boot_serial_reservation_intent_and_current_publication_cuts(self):
        publishers = ("serial-verify",
                      *(f"{op}-verify-{store}"
                        for op in ("reserve_generation", "record_open_intent", "publish_generation")
                        for store in ("state", "manifest")))
        for publisher in publishers:
            for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync"):
                for fail_sync in (False, True) if cut in ("before-file-sync", "after-rename") else (False,):
                    with self.subTest(publisher=publisher, cut=cut, sync_error=fail_sync):
                        self.setUp()
                        label = publisher + "-" + cut
                        if fail_sync:
                            self.invoke("setup", status=1, reason="fixture sync fault", sync_fault=label)
                        else:
                            self.invoke("setup", status=KILLED, cut=label)
                        self.assertFalse(self.ready.exists())
                        self.assert_no_close()

    def test_W04f_active_manifest_and_private_state_publication_cuts(self):
        self.ledger()
        self.invoke("setup")
        put(self.public / "gate-b-enable", "enabled\n")
        self.invoke("authorize", "enrollment-a")
        line = self.read().enrollment
        self.ledger((model._record("enrolled", 0, tuple(line[:4]), model.ZERO),))
        original = self.snapshot_files()
        for store in ("state", "manifest"):
            for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync"):
                for fail_sync in (False, True) if cut in ("before-file-sync", "after-rename") else (False,):
                    with self.subTest(store=store, cut=cut, sync_error=fail_sync):
                        for path, data in original.items():
                            path.write_bytes(data)
                        label = "activate_enrollment-" + store + "-" + cut
                        if fail_sync:
                            self.invoke("activate", status=1, reason="fixture sync fault", sync_fault=label)
                        else:
                            self.invoke("activate", status=KILLED, cut=label)
                        self.assertEqual(self.ready.read_bytes(), original[self.ready])
                        if store == "manifest" and cut.endswith(("rename", "parent-sync")):
                            self.assertEqual(self.read().enrollment[-1], "active")
                            self.assertEqual(self.invoke("status").stdout.strip(), "current")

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
              for store in ("state", "manifest")
              for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync")),
        ]
        for label in labels:
            can_fail = label.endswith(("before-file-sync", "after-rename", "after-unlink"))
            for fail_sync in (False, True) if can_fail else (False,):
                with self.subTest(label=label, sync_error=fail_sync):
                    for path, body in original.items():
                        path.write_bytes(body)
                    if fail_sync:
                        self.invoke("project-policy", status=1, reason="fixture sync fault", sync_fault=label)
                    else:
                        self.invoke("project-policy", status=KILLED, cut=label)
                    if not label.endswith("before-unlink"):
                        self.assertFalse(self.ready.exists())
                    self.assert_no_close()

    def test_W04i_W03b_boot_reservation_serial_cut_blocks_open(self):
        self.invoke("setup", status=KILLED, cut="serial-verify-after-parent-sync")
        self.assertFalse(self.ready.exists())
        self.invoke("setup", status=1, reason="history missing beneath serial")
        self.assertEqual(self.commands.read_text().splitlines().count("cryptsetup open"), 1)
        self.assert_no_close()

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
        self.ledger()
        self.invoke("setup")
        switch = put(self.public / "gate-b-enable", "enabled\n")
        before = self.manifest.read_bytes(), self.ready.read_bytes(), self.state.read_bytes()
        put(self.root / "switch-off-after", "plan-authorize_first_enrollment\n")
        self.invoke("authorize", "enrollment-a", status=1, reason="switch closed")
        self.assertEqual(switch.read_bytes(), b"disabled\n")
        self.assertIn("plan-authorize_first_enrollment", self.trace_rows())
        self.assertEqual((self.manifest.read_bytes(), self.ready.read_bytes(), self.state.read_bytes()), before)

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
        self.invoke("open", installed=True, status=1, reason="manifest differs")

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
        # Load the exact owner implementation in an isolated fixture interpreter.
        # Only the unavailable copy/key attestation is supplied by this harness.
        harness = r"""
import os
from pathlib import Path
import resource
import sys
root = Path(sys.argv[1])
assert os.geteuid() != 0 and root.parent == Path("/tmp") and root.name.startswith("upms-luks-test-")
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
source = root / "upms-luks.sh"
sys.argv = ["fixture", str(source), "--stub", str(root), "disposition"]
raw = source.read_text().split("<<'PYTHON'\n", 1)[1].rsplit("\nPYTHON", 1)[0]
ns = {"__name__": "owner_fixture"}
exec(compile(raw, str(source), "exec"), ns)
pinned = ns["pinned_module"]
ns["model"] = pinned(root, "gateb_protocol", ns["MODEL_SHA256"])
ns["locks"] = pinned(root, "gateb_lock", ns["LOCK_SHA256"])
ns["OWNER"] = ns["model"].Actor.OWNER_TOOL
tool = ns["Tool"](root, None)
tool.disposition_proof = lambda state, role, number, incident: "b"*64
tool.locked("disposition", ["verify", "1"])
"""
        command = ["/usr/bin/python3", "-I", "-c", harness, self.root]
        before = self.snapshot_files()
        for store in ("state", "manifest"):
            for cut in ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync"):
                with self.subTest(store=store, cut=cut):
                    for path, data in before.items():
                        path.write_bytes(data)
                    put(self.root / "kill", f"owner_resolves_unbound_scratch-{store}-{cut} 1\n")
                    result = subprocess.run(command, capture_output=True, text=True, timeout=45)
                    self.assertEqual(result.returncode, KILLED, result.stderr)
                    self.assertEqual(self.ready.read_bytes(), marker)
        for path, data in before.items():
            path.write_bytes(data)
        result = subprocess.run(command, capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, 0, result.stderr)
        (disposition,) = self.read().dispositions
        self.assertEqual(disposition, ("-", "0", "verify", "1", retired.filesystem_uuid, "yes",
                                      "-", "mapping-unavailable", "incident-a", "b"*64))
        self.assertEqual(self.ready.read_bytes(), marker)
        self.invoke("status")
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
