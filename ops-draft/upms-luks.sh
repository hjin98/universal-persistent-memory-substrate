#!/bin/bash
# Gate B owner tool, revision 7. Disposable allocations only.
# Owner setup procedure for a systemd Linux host:
#   Allow about 24 GiB free on / (or on the filesystem for /var/lib/upms-luks).
#   Required commands come from bash, Python 3.10+, libc-bin (getent),
#   cryptsetup, util-linux, e2fsprogs and systemd.
#   Run swapoff -a and disable the swap line in /etc/fstab.
#   Set a file kernel.core_pattern or disable apport. Verify the effective pattern.
#   Boot with nohibernate or otherwise disable hibernation and disable resume.
#   Disable crash-kernel loading. Keep these settings for every key's lifetime.
#   sudo install -o root -g root -m 0700 ops-draft/upms-luks.sh /root/upms-luks.sh
#   sudo bash /root/upms-luks.sh setup --expect-sha256 <reviewed hash> --owner-user <name>
#   Use the hash supplied by review. Setup installs exactly those verified bytes
#   at /usr/local/sbin/upms-luks and enables the boot unit for the named account.
# Other operations (root):
#   upms-luks open --owner-user NAME
#   upms-luks rekey REQUEST_ID --owner-user NAME
#   upms-luks status | restore ALLOCATION
#   bash /root/upms-luks.sh teardown --owner-user NAME
# NAME is a non-root account resolved through getent. Its request directory is
# ~/.local/state/upms/retire-requests, under that account's recorded home.
# A recorded restore requires independent owner provenance.
# A supervisor-first incident needs the supervisor's incident projection.
#
# For a never-enrolled disposable setup, teardown checks the owner manifest
# and request history and verifies the roots contain only setup's empty
# lost+found, with no registration nonce, under lifecycle exclusion.
# Otherwise teardown requires the existing supervisor permit. The supervisor
# must measure the disposable scope, retained copies and binding history
# under lifecycle exclusion and
# provide a mode-0600 request file teardown.tsv, owned by NAME.
# Its single tab-separated row is unbound-disposable, challenge ID and manifest
# SHA-256 from that exact challenge. The tool checks file ownership, challenge,
# manifest and absence of other requests. The challenge fields are public.
# Live supervisor measurement and permit production are pending. A hand-written
# echo of the challenge is only for disposable stub tests. Open can cancel a
# pending challenge before a permit is accepted. Keep the staged root copy for
# retries after removal of the installed binary.
#
# Successful teardown removes backing files, key, state, published records,
# installed binary and unit. It leaves the staged source, user-side requests,
# /run/upms-luks and its lifecycle.lock, and the reusable directories
# /var/lib/upms-luks, /etc/upms-luks, /etc/upms-luks.d, /mnt/upms and the four
# allocation mountpoints. It preserves unrelated contents in those directories.
# The request custodian removes the consumed user-side permit. Setup can then
# start afresh with a reviewed digest.
#
# If setup dies after exclusive backing creation and before saving its inode
# anchor, retry reports an unadmitted backing. With lifecycle operations stopped,
# the owner must inspect the saved allocation intent, backing and live mappings.
# Only after proving the unanchored file belongs to that interrupted disposable
# setup and has no mapping or needed contents, move it aside out of the store
# (or remove it), sync the store directory, and retry setup. Otherwise hold it.
set -euo pipefail
ulimit -Sc 0
ulimit -Hc 0
exec /usr/bin/python3 -I - "$0" "$@" <<'PYTHON'
import ctypes
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import signal
import stat
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
import uuid

SIZES = {"instance": 8, "verify": 8, "decompress": 4, "diag": 4}
NAMES = tuple(SIZES)
SCRATCH = NAMES[1:]
PATH = "/usr/sbin:/usr/bin:/sbin:/bin"
SOURCE, *ARGS = sys.argv[1:]
STUB = bool(ARGS and ARGS[0] == "--stub")
GIB = 4096 if STUB else 1024**3
ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}")
OWNER_NAME = re.compile(r"[a-zA-Z0-9_.][a-zA-Z0-9_.-]*")
DIGEST = re.compile(r"[0-9a-f]{64}")
RETIREMENTS = {"restart", "abandoned-open", "rekey"}
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
CORE_FILE = re.compile(r"/?(?:[A-Za-z0-9_.+-]|%[%cCdDeEfFgGhHiIpPstu])+(?:/(?:[A-Za-z0-9_.+-]|%[%cCdDeEfFgGhHiIpPstu])+)*")
UNIT_NAME = "upms-luks.service"
UNIT_TEMPLATE = """[Unit]
Description=UPMS Gate B test allocations (host-managed unlock)
After=local-fs.target
RequiresMountsFor=/var/lib/upms-luks
[Service]
Type=oneshot
{timeout}RemainAfterExit=yes
ExecStart=/usr/local/sbin/upms-luks open{owner}
[Install]
WantedBy=multi-user.target
"""
LEGACY_UNIT = UNIT_TEMPLATE.format(timeout="", owner="").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical_uuid(value):
    require(str(uuid.UUID(value)) == value, "noncanonical UUID")
    return value


def directory(path, mode):
    path.mkdir(parents=True, exist_ok=True, mode=mode)
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
            and stat.S_IMODE(info.st_mode) == mode, f"unexpected owner, type or mode: {path}")


def trusted_dir(root, path, *, create_last=False):
    """Open the entire ancestor chain without following links."""
    fd = os.open(root, DIR_FLAGS)
    try:
        parts = path.relative_to(root).parts
        for index, name in enumerate((None, *parts)):
            if name is not None:
                if create_last and index == len(parts):
                    try:
                        os.mkdir(name, 0o700, dir_fd=fd)
                        os.fsync(fd)
                    except FileExistsError:
                        pass
                child = os.open(name, DIR_FLAGS, dir_fd=fd)
                os.close(fd)
                fd = child
            info = os.fstat(fd)
            require(info.st_uid == os.geteuid() and not info.st_mode & 0o022,
                    "untrusted directory in owner path")
        result, fd = fd, None
        return result
    finally:
        if fd is not None:
            os.close(fd)


def identity(info):
    return [info.st_dev, info.st_ino]


def canonical(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def create_key(path, point):
    # The unnamed inode leaves no named key on interruption before publication.
    fd = os.open(path.parent, os.O_WRONLY | os.O_TMPFILE | os.O_CLOEXEC, 0o400)
    parent = os.open(path.parent, DIR_FLAGS)
    try:
        data = bytes(64) if STUB else os.urandom(64)
        require(os.write(fd, data) == len(data), "incomplete instance key write")
        os.fsync(fd)
        point("instance-key-synced-unnamed")
        linkat = ctypes.CDLL(None, use_errno=True).linkat
        result = linkat(-100, os.fsencode(f"/proc/self/fd/{fd}"), parent, os.fsencode(path.name), 0x400)
        if result != 0:
            raise OSError(ctypes.get_errno(), "cannot publish instance key")
        point("instance-key-linked")
        os.fsync(parent)
    finally:
        os.close(fd)
        os.close(parent)


def sync_dir(path):
    fd = os.open(path, os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic(path, data, mode=0o644):
    # A stable, root-only work area is used for metadata. Never resume from
    # a temporary file. An acknowledged replacement includes the parent sync.
    fd, temp = tempfile.mkstemp(prefix="." + path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            os.fchmod(stream.fileno(), mode)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
        sync_dir(path.parent)
    finally:
        Path(temp).unlink(missing_ok=True)


def remove_owner_file(path):
    if path.parent.is_dir():
        for temp in path.parent.glob(f".{path.name}.*"):
            info = temp.lstat()
            if stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid():
                temp.unlink()
        path.unlink(missing_ok=True)
        sync_dir(path.parent)


def read_regular(path, uid, mode=None, *, parent=None):
    fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_uid == uid and info.st_nlink == 1
                and not info.st_mode & 0o022, f"untrusted file: {path}")
        if mode is not None:
            require(stat.S_IMODE(info.st_mode) == mode, f"unexpected mode: {path}")
        data = stream.read(1024 * 1024 + 1)
        require(len(data) <= 1024 * 1024, f"oversized metadata: {path}")
        return data


def core_file_pattern(pattern):
    return (CORE_FILE.fullmatch(pattern) is not None
            and (pattern.startswith("/") or "/" not in pattern)
            and pattern.rsplit("/", 1)[-1] not in (".", ".."))


def owner_account(name):
    require(OWNER_NAME.fullmatch(name), "invalid --owner-user name")
    result = subprocess.run(["/usr/bin/getent", "passwd", name], env={"PATH": PATH, "LC_ALL": "C"},
                            stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False)
    fields = result.stdout.rstrip("\n").split(":")
    require(result.returncode == 0 and len(result.stdout.splitlines()) == 1 and len(fields) == 7
            and fields[0] == name and fields[2].isascii() and fields[2].isdigit()
            and fields[3].isascii() and fields[3].isdigit() and int(fields[2]) > 0
            and Path(fields[5]).is_absolute() and Path(fields[5]) != Path("/"),
            "getent did not resolve a non-root owner account with an absolute home")
    return [name, int(fields[2]), int(fields[3]), fields[5]]


def boot_unit(name):
    return UNIT_TEMPLATE.format(timeout="TimeoutStartSec=10min\n", owner=f" --owner-user {name}").encode()


class Tool:
    def __init__(self, root, account):
        self.root = root
        self.account = account
        if account is not None:
            _, self.owner, self.group, home = account
            self.requests = (root / "requests" if STUB else
                             Path(home) / ".local/state/upms/retire-requests")
        self.store = root / "var/lib/upms-luks"
        self.mounts = root / "mnt/upms"
        self.keys = root / "etc/upms-luks"
        self.pub = root / "etc/upms-luks.d"
        self.run = root / "run/upms-luks"
        self.dev = root / "dev/mapper"
        self.sys = root / "sys"
        self.manifest = self.pub / "manifest.tsv"
        self.state_file = self.keys / "owner-v7.json"
        self.ready = self.run / "ready"
        self.key = self.keys / "instance.key"
        self.installed = root / "usr/local/sbin/upms-luks"
        self.unit = root / "etc/systemd/system" / UNIT_NAME
        self.boot = canonical_uuid((root / "proc/sys/kernel/random/boot_id").read_text().strip())

    def cmd(self, program, *args, allowed=(0,)):
        for name in NAMES:
            if self.backing(name) in args or self.mapper(name) in args or (
                program == "cryptsetup" and args[-1] == "upms-" + name
            ):
                self.backing_stat(name)
        if STUB:
            executable = self.root / "shims" / program
            require(executable.is_file(), f"missing required stub: {program}")
            env = {"PATH": PATH, "LC_ALL": "C", "UPMS_STUB_ROOT": str(self.root)}
        else:
            executable = program
            env = {"PATH": PATH, "LC_ALL": "C"}
        # Do not relay child output, including error output, to owner logs.
        # Children inherit the lock so the next owner cannot race a surviving
        # child if this process is killed during a command.
        result = subprocess.run([executable, *map(str, args)], env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                pass_fds=(self.lock_fd,), check=False)
        require(result.returncode in allowed, f"{program} failed ({result.returncode})")
        return result.returncode, result.stdout.decode("utf-8")

    def point(self, label):
        if STUB:
            with (self.root / "trace").open("a") as trace:
                trace.write(label + "\n")
            trigger = self.root / "kill"
            if trigger.exists():
                target, remaining = trigger.read_text().split()
                if target == label:
                    if remaining == "1":
                        trigger.unlink()
                        os.kill(os.getpid(), signal.SIGKILL)
                    trigger.write_text(f"{target} {int(remaining) - 1}\n")

    def locked(self, action, args):
        directory(self.run, 0o755)
        self.lock_fd = os.open(self.run / "lifecycle.lock",
                               os.O_CREAT | os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, 0o644)
        try:
            info = os.fstat(self.lock_fd)
            require(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid()
                    and stat.S_IMODE(info.st_mode) == 0o644, "untrusted lifecycle lock")
            fcntl.flock(self.lock_fd, fcntl.LOCK_EX)
            if action in ("close", "destroy"):
                raise ValueError("held: use a request for retirement or the host restart procedure")
            if action == "status":
                print("readiness marker present" if self.ready.is_file() else "readiness marker absent")
                return
            if STUB and action == "setup":
                self.store.parent.mkdir(parents=True, exist_ok=True)
            if action == "teardown" and not self.state_file.exists() and not self.manifest.exists():
                raise ValueError("no owner manifest; no disposable setup to tear down")
            self.store_fd = trusted_dir(self.root, self.store, create_last=action == "setup")
            require(stat.S_IMODE(os.fstat(self.store_fd).st_mode) == 0o700, "unexpected backing store mode")
            for path, mode in ((self.keys, 0o700), (self.pub, 0o755), (self.mounts, 0o755)):
                if action == "setup":
                    directory(path, mode)
                else:
                    require(path.is_dir(), "setup has not initialized the owner directories")
                    directory(path, mode)
            require(all(path.name in ("instance.key", self.state_file.name)
                        or path.name.startswith("." + self.state_file.name + ".") for path in self.keys.iterdir()),
                    "held: earlier key custody needs explicit owner disposition")
            self.load(action)
            if self.account is not None:
                require(self.state.get("owner_account", self.account) == self.account,
                        "owner account differs from setup state")
            if action == "setup":
                require(self.state.get("install_sha256", args[1]) == args[1], "setup SHA-256 differs from owner state")
                if self.state.get("install_sha256") is None:
                    self.state["install_sha256"] = args[1]
                    self.save("install-digest")
            if action == "restore":
                require(not self.state.get("teardown"), "held: disposable teardown is latched")
                self.restore(args[0])
                return
            require(not self.state["restores"], "held: a restore event requires owner provenance")
            if action == "teardown":
                self.teardown()
                return
            self.check_manifest_custody()
            require(not self.state.get("teardown"), "held: disposable teardown is latched")
            if self.state.get("teardown_pending"):
                require(action == "open", "held: teardown is awaiting the supervisor")
                # Opening explicitly cancels a pending challenge before a permit
                # was accepted. A later teardown gets a different challenge.
                (self.pub / "teardown.tsv").unlink(missing_ok=True)
                sync_dir(self.pub)
                del self.state["teardown_pending"]
                self.save("teardown-canceled")
            self.resume_policy()
            if self.state["boot"] == self.boot:
                require(not any(gen["tainted"] for name in SCRATCH if (gen := self.active(name))),
                        "held: tainted current or opening generation requires owner resolution")
            if action in ("setup", "open"):
                self.open_all(setup=action == "setup")
            else:
                self.rekey(args[0])
        finally:
            if hasattr(self, "store_fd"):
                os.close(self.store_fd)
            os.close(self.lock_fd)

    def load(self, action):
        if self.state_file.exists():
            self.state = json.loads(read_regular(self.state_file, os.geteuid(), 0o600))
            require(self.state["version"] == 7 and self.state["restore_serial"] == len(self.state["restores"]),
                    "owner state or restore history is incomplete")
            self.check_store()
            return
        require(action == "setup", "owner state absent; run setup first")
        require(not self.ready.exists(), "held: withdraw earlier-version readiness with the owner")
        self.state = {"version": 7, "boot": None, "phase": "setup", "installed": False,
                      "disposable": not self.manifest.exists(),
                      "store_identity": identity(os.fstat(self.store_fd)), "backings": {},
                      "preallocated": [], "volumes": {name: [] for name in NAMES},
                      "requests": {}, "restores": [], "restore_serial": 0,
                      "owner_account": self.account}
        if self.manifest.exists():
            self.import_instance()
        else:
            require(not self.backing("instance").exists() and not self.key.exists(),
                    "held: existing instance or key without an admitted manifest")
        self.save("setup-state")

    def import_instance(self):
        lines = read_regular(self.manifest, os.geteuid()).decode().splitlines()
        require(len(lines) == 1, "held: earlier scratch or key custody needs explicit owner disposition")
        tag, name, gen, kind, luks, fs, backing, size, opened = lines[0].split("\t")
        require((tag, name, kind, backing, size) ==
                ("cur", "instance", "luks2", str(self.backing("instance")), "8G")
                and re.fullmatch(r"[1-9][0-9]{0,18}", gen), "invalid admitted instance row")
        require(datetime.strptime(opened, "%Y-%m-%dT%H:%M:%SZ").year > 0, "invalid admission date")
        self.state["backings"]["instance"] = identity(self.backing_stat("instance", pinned=False))
        self.state["volumes"]["instance"].append({
            "number": int(gen), "fs": canonical_uuid(fs), "luks": canonical_uuid(luks),
            "step": "current", "at": opened, "tainted": False,
        })

    def save(self, label):
        atomic(self.state_file, (json.dumps(self.state, sort_keys=True) + "\n").encode(), 0o600)
        self.point(label)

    def withdraw(self, label):
        self.ready.unlink(missing_ok=True)
        sync_dir(self.run)
        self.point(label)

    def policy(self):
        self.resume_policy()
        self.withdraw("policy-withdraw")
        affected = [[f"scratch:{name}", gen["number"]] for name in SCRATCH
                    if (gen := self.active(name)) is not None and gen["step"] in ("opening", "current")]
        self.state["policy_sample"] = [uuid.uuid4().hex, affected]
        self.save("policy-sampling")
        proc = self.root / "proc"

        def check(path, predicate):
            try:
                return predicate(path.read_text())
            except (OSError, UnicodeError):
                return False

        failures = []
        for name, path, predicate in (
            ("active swap", proc / "swaps", lambda text: text.split() ==
             ["Filename", "Type", "Size", "Used", "Priority"]),
            ("resume device", self.sys / "power/resume", lambda text: text == "0:0\n"),
            ("hibernation", self.sys / "power/state", lambda text: bool(text.split())
             and set(text.split()) <= {"freeze", "standby", "mem", "disk"} and ("disk" not in text.split()
             or check(self.sys / "power/disk", lambda value: value == "[disabled]\n"))),
            ("crash kernel", self.sys / "kernel/kexec_crash_loaded", lambda text: text == "0\n"),
            ("core pattern", proc / "sys/kernel/core_pattern",
             lambda text: text.endswith("\n") and core_file_pattern(text[:-1])),
        ):
            if not check(path, predicate):
                failures.append(name)
        if failures:
            print("held: host memory policy violated or unknown (" + ", ".join(failures) + ")", file=sys.stderr)
            self.resume_policy()
            raise ValueError("held: correct the failing host memory policy items")
        del self.state["policy_sample"]
        self.save("policy-checked")

    def resume_policy(self):
        incident = self.state.get("policy_sample")
        if incident is None:
            return
        incident_id, affected = incident
        self.withdraw("policy-hold-withdraw")
        if affected:
            self.publish_manifest()
            path = self.requests / ("policy-" + incident_id + ".json")
            try:
                raw = read_regular(path, self.owner, 0o600)
            except FileNotFoundError:
                raise ValueError("held: interrupted or failed policy sample requires a supervisor witness") from None
            record = json.loads(raw)
            previous = self.state.get("policy_tail", "0" * 64)
            require(isinstance(record, list) and len(record) == 6
                    and record[:3] == ["gateb-record-4", "policy_taint_observed", 0]
                    and isinstance(record[3], list) and len(record[3]) == 3
                    and record[3][:2] == incident and isinstance(record[3][2], str)
                    and DIGEST.fullmatch(record[3][2]) and record[4] == previous
                    and record[5] == hashlib.sha256(canonical(record[:-1])).hexdigest()
                    and raw == canonical(record), "held: policy witness binding differs")
            for role, number in affected:
                name = role.removeprefix("scratch:")
                gen = next(gen for gen in self.state["volumes"][name] if gen["number"] == number)
                if not gen["tainted"]:
                    gen["tainted"] = True
                    self.save("taint-" + name)
                    self.publish_manifest()
            self.state["policy_tail"] = record[5]
        del self.state["policy_sample"]
        self.save("policy-guard-clear")
        self.publish_manifest()

    def check_store(self):
        fd = trusted_dir(self.root, self.store)
        try:
            info = os.fstat(fd)
            require(stat.S_IMODE(info.st_mode) == 0o700 and identity(info) == self.state["store_identity"]
                    and identity(os.fstat(self.store_fd)) == identity(info), "backing store identity differs")
        finally:
            os.close(fd)

    def backing_stat(self, name, *, pinned=True):
        self.check_store()
        info = os.stat(name + ".img", dir_fd=self.store_fd, follow_symlinks=False)
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid() and info.st_nlink == 1
                and stat.S_IMODE(info.st_mode) == 0o600, f"untrusted backing: {name}")
        require(not pinned or identity(info) == self.state["backings"].get(name), f"backing identity differs: {name}")
        return info

    def backing(self, name):
        return self.store / (name + ".img")

    def mapper(self, name):
        return self.dev / ("upms-" + name)

    def active(self, name):
        records = self.state["volumes"][name]
        return records[-1] if records and records[-1]["step"] != "retired" else None

    def reserve(self, name):
        records = self.state["volumes"][name]
        generation = {"number": records[-1]["number"] + 1 if records else 1,
                      "fs": str(uuid.uuid4()), "luks": str(uuid.uuid4()) if name == "instance" else "-",
                      "step": "reserved", "at": utc(), "tainted": False}
        records.append(generation)
        self.save("reserve-" + name)
        if name in SCRATCH:
            self.publish_manifest()
        return generation

    def preallocation(self, name):
        info = self.backing_stat(name)
        size = SIZES[name] * GIB
        require(info.st_size == size and info.st_blocks * 512 >= size,
                f"backing is not exclusively owned and preallocated: {name}")

    def setup_backing(self, name):
        if name in self.state["preallocated"]:
            self.preallocation(name)
            return
        path = self.backing(name)
        if name == "instance" and self.active(name) and self.active(name)["step"] == "current":
            self.preallocation(name)
        else:
            # An interrupted fallocate may be repeated only on a file created
            # under this setup's durable absence check.
            if "allocating" not in self.state:
                require(not path.exists(), f"unadmitted backing already exists: {name}")
                self.state["allocating"] = name
                self.save("allocate-intent-" + name)
            require(self.state["allocating"] == name, "backing allocation order differs")
            self.check_store()
            flags = os.O_RDWR | os.O_NOFOLLOW | os.O_CLOEXEC
            new = name not in self.state["backings"]
            if new:
                flags |= os.O_CREAT | os.O_EXCL
            try:
                fd = os.open(path.name, flags, 0o600, dir_fd=self.store_fd)
            except FileExistsError:
                raise ValueError(f"held: unadmitted backing after allocation intent: {name}") from None
            try:
                if new:
                    self.point("backing-created-" + name)
                    self.state["backings"][name] = identity(os.fstat(fd))
                    os.fsync(self.store_fd)
                    self.save("backing-identity-" + name)
                require(identity(os.fstat(fd)) == identity(self.backing_stat(name)),
                        f"opened backing identity differs: {name}")
                self.cmd("fallocate", "-l", str(SIZES[name]) + "G", path)
                os.fsync(fd)
            finally:
                os.close(fd)
            os.fsync(self.store_fd)
            self.point("backing-" + name)
            self.preallocation(name)
            del self.state["allocating"]
        self.state["preallocated"].append(name)
        self.save("preallocation-" + name)

    def check_key(self):
        info = self.key.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid()
                and stat.S_IMODE(info.st_mode) == 0o400 and info.st_nlink == 1 and info.st_size == 64,
                "held: existing instance key custody differs")

    def instance_header(self, generation):
        if generation["step"] == "reserved":
            if not generation.get("key_ready"):
                if not self.key.exists():
                    self.point("instance-key-before-publish")
                    create_key(self.key, self.point)
                self.check_key()
                self.sync_file(self.key)
                sync_dir(self.keys)
                self.point("instance-key")
                generation["key_ready"] = True
                self.save("instance-key-ready")
            self.check_key()
            status, _ = self.cmd("cryptsetup", "isLuks", "--type", "luks2", self.backing("instance"),
                                 allowed=(0, 1))
            if status != 0:
                require(not self.mapper("instance").exists(), "unidentified instance mapping before format")
                self.cmd("cryptsetup", "luksFormat", "--batch-mode", "--type", "luks2",
                         "--label", "upms-instance", "--uuid", generation["luks"],
                         "--key-file", self.key, self.backing("instance"))
                self.sync_file(self.backing("instance"))
                self.point("instance-header")
        self.check_key()
        _, luks = self.cmd("cryptsetup", "luksUUID", self.backing("instance"))
        require(luks.strip() == generation["luks"], "instance LUKS UUID differs")

    def sync_file(self, path):
        for name in NAMES:
            if path in (self.backing(name), self.mapper(name)):
                self.backing_stat(name)
        fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def mount_rows(self):
        _, raw = self.cmd("findmnt", "--kernel", "--list", "--json",
                          "--output", "TARGET,SOURCE,FSROOT,FSTYPE,MAJ:MIN")
        return json.loads(raw)["filesystems"]

    def mount_state(self, name, device=None):
        target = str(self.mounts / name)
        rows = [row for row in self.mount_rows()
                if row["target"] == target or row["target"].startswith(target + "/")
                or (device is not None and row["maj:min"] == device)]
        if not rows:
            return False
        require(len(rows) == 1 and device is not None
                and (rows[0]["target"], rows[0]["fsroot"], rows[0]["fstype"], rows[0]["maj:min"])
                == (target, "/", "ext4", device), f"wrong, stacked or shared mount: {name}")
        require(self.dev_number(Path(rows[0]["source"])) == device, f"wrong mount source: {name}")
        return True

    def dev_number(self, path):
        if STUB:
            return path.read_text().strip()
        info = path.stat()
        require(stat.S_ISBLK(info.st_mode), "mapper source is not a block device")
        return f"{os.major(info.st_rdev)}:{os.minor(info.st_rdev)}"

    def mapped(self, name, generation):
        self.backing_stat(name)
        path = self.mapper(name)
        # A missing devnode is not absence if the kernel still lists the name.
        matches = [dm for dm in (self.sys / "block").glob("dm-*")
                   if (dm / "dm/name").read_text().strip() == "upms-" + name]
        if not matches and not path.exists() and not path.is_symlink():
            self.mount_state(name)
            return None
        require(len(matches) == 1 and path.exists() and generation is not None, f"unidentified mapping: {name}")
        dm = matches[0].resolve(strict=True)
        device = self.dev_number(path)
        require((self.sys / "dev/block" / device).resolve(strict=True) == dm
                and (dm / "dev").read_text().strip() == device, f"wrong mapper device: {name}")
        luks = generation["luks"]
        prefix = "CRYPT-LUKS2-" + luks.replace("-", "") if name == "instance" else "CRYPT-PLAIN"
        require((dm / "dm/uuid").read_text().strip() == prefix + "-upms-" + name, f"wrong mapper UUID: {name}")
        slaves = list((dm / "slaves").iterdir())
        require(len(slaves) == 1, f"wrong slave count: {name}")
        loop = slaves[0].resolve(strict=True)
        loop_device = (loop / "dev").read_text().strip()
        require((self.sys / "dev/block" / loop_device).resolve(strict=True) == loop
                and (loop / "loop/backing_file").read_text().removesuffix("\n") == str(self.backing(name))
                and (loop / "loop/offset").read_text().strip() == "0"
                and (loop / "loop/sizelimit").read_text().strip() == "0", f"wrong backing chain: {name}")
        return device

    def probe_fs(self, name):
        status, raw = self.cmd("blkid", "-p", "-o", "export", self.mapper(name), allowed=(0, 2))
        if status == 2:
            return None
        facts = dict(line.split("=", 1) for line in raw.splitlines())
        require(facts.get("TYPE") == "ext4", f"unexpected filesystem type: {name}")
        return facts["UUID"]

    def open_generation(self, name, generation):
        require(not generation["tainted"], f"held: {name} has an unqualified key history")
        path = self.mapper(name)
        current = generation["step"] == "current"
        if name == "instance":
            self.instance_header(generation)
        device = self.mapped(name, generation)
        if device is None:
            if not current:
                if name in SCRATCH and generation["step"] == "opening":
                    self.retire(generation, "abandoned-open")
                    self.save("abandoned-open-" + name)
                    generation = self.reserve(name)
                generation.update(step="opening", opening_boot=self.boot)
                self.save("open-intent-" + name)
                if name in SCRATCH:
                    self.publish_manifest()
                    self.point("open-intent-visible-" + name)
            else:
                require(name == "instance", f"held: current scratch mapper absent for {name}")
            self.policy()
            if name == "instance":
                options = ["--type", "luks2", "--key-file", self.key]
            else:
                options = ["--type", "plain", "--cipher", "aes-xts-plain64", "--key-size", "512",
                           "--key-file", "/dev/urandom", "--keyfile-size", "64"]
            self.cmd("cryptsetup", "open", *options, self.backing(name), "upms-" + name)
            self.point("mapped-" + name)
            device = self.mapped(name, generation)
            require(device is not None, f"mapping did not appear: {name}")
        mounted = self.mount_state(name, device)
        fs = self.probe_fs(name)
        if fs is None:
            require(generation["step"] == "opening" and generation["opening_boot"] == self.boot
                    and not mounted, f"held: unrecognized filesystem on {name}")
            self.cmd("mkfs.ext4", "-q", "-L", "upms-" + name, "-U", generation["fs"], "-m", "0", path)
            self.sync_file(path)
            self.point("formatted-" + name)
        require(self.probe_fs(name) == generation["fs"], f"wrong filesystem UUID: {name}")
        self.qualify_fs(name, generation)
        if not mounted:
            if not current:
                self.cmd("e2fsck", "-fn", path)
            target = self.mounts / name
            directory(target, 0o755)
            require(not any(target.iterdir()), f"nonempty mount slot: {name}")
            if not current and not generation.get("mount_intent"):
                generation["mount_intent"] = True
                self.save("mount-intent-" + name)
            self.cmd("mount", "-o", "nodev,nosuid", path, target)
            self.point("mounted-" + name)
        require(self.mount_state(name, device), f"mount did not appear: {name}")
        if not current:
            target = self.mounts / name
            os.chown(target, self.owner, self.group)
            target.chmod(0o700)
            self.sync_file(target)
            self.point("mount-root-" + name)
            generation.update(step="current", at=utc(), metadata_csum=True)
            self.save("current-" + name)
        elif not generation.get("metadata_csum"):
            generation["metadata_csum"] = True
            self.save("metadata-csum-" + name)

    def qualify_fs(self, name, generation):
        _, features = self.cmd("dumpe2fs", "-h", self.mapper(name))
        headers = [line.partition(":") for line in features.splitlines()]
        require([value.strip() for key, _, value in headers if key == "Filesystem UUID"] == [generation["fs"]],
                f"ext4 feature measurement UUID differs: {name}")
        measured = [value.split() for key, _, value in headers if key == "Filesystem features"]
        require(len(measured) == 1 and "metadata_csum" in measured[0], f"ext4 metadata_csum is absent: {name}")

    def close_generation(self, name, generation, label):
        device = self.mapped(name, generation)
        if device is None:
            return False
        mounted = self.mount_state(name, device)
        observed = self.probe_fs(name)
        require(observed == generation["fs"] or (
            observed is None and not mounted and generation["step"] == "opening"
            and generation.get("opening_boot") == self.boot
        ), f"held: actual generation differs before close: {name}")
        if mounted:
            self.cmd("umount", self.mounts / name)
            self.point(label + "-unmounted")
        require(self.mapped(name, generation) == device and not self.mount_state(name, device),
                f"held: mapping or mount changed before close: {name}")
        self.cmd("cryptsetup", "close", "upms-" + name)
        require(self.mapped(name, generation) is None, f"mapping remains after close: {name}")
        self.point(label + "-closed")
        return True

    def retire(self, generation, reason, request="-"):
        require(reason in RETIREMENTS and (reason == "rekey") == (request != "-"),
                "unknown retirement reason or request")
        generation.update(step="retired", reason=reason, request=request, at=utc())

    def boot_reconcile(self):
        if self.state["boot"] != self.boot:
            self.withdraw("boot-withdraw")
            self.state.update(boot=self.boot, phase="retiring")
            self.save("boot-intent")
        if self.state["phase"] != "retiring":
            return
        for name in NAMES:
            generation = self.active(name)
            self.close_generation(name, generation, "boot-" + name)
            if name in SCRATCH and generation is not None:
                self.retire(generation, "restart")
                self.save("boot-retire-" + name)
        self.state["phase"] = "opening"
        self.save("boot-retired")

    def open_all(self, *, setup):
        if not setup:
            require(self.state["installed"], "setup has not installed the boot unit")
        if self.state["boot"] == self.boot and self.state["phase"] == "ready":
            require(not any(record["step"] != "reported" and record["boot"] == self.boot
                            for record in self.state["requests"].values()),
                    "held: retry the exact pending retirement request")
            self.publish_ready()
            return
        self.policy()
        for name in NAMES:
            if setup:
                self.setup_backing(name)
            else:
                self.preallocation(name)
        self.boot_reconcile()
        for name in NAMES:
            if self.active(name) is None:
                self.reserve(name)
        for name in NAMES:
            self.open_generation(name, self.active(name))
        if not self.state["installed"]:
            # Preserve exact disposable custody if installation is interrupted.
            self.publish_manifest()
            self.install()
        self.state["phase"] = "ready"
        self.save("boot-settled")
        self.publish_ready()

    def request(self, request_id):
        require(ID.fullmatch(request_id) is not None, "invalid request ID")
        try:
            data = read_regular(self.requests / (request_id + ".tsv"), self.owner)
        except FileNotFoundError:
            return None
        fields = data.decode("ascii").removesuffix("\n").split("\t")
        require(data.endswith(b"\n") and len(fields) == 7, "invalid retirement request row")
        identity, enrollment, attempt, name, number, fs, ledger = fields
        require(identity == request_id and ID.fullmatch(enrollment) and ID.fullmatch(attempt)
                and name in SCRATCH and all(re.fullmatch(r"[1-9][0-9]{0,18}", item) for item in (attempt, number))
                and DIGEST.fullmatch(ledger), "invalid retirement request binding")
        canonical_uuid(fs)
        return fields

    def rekey(self, request_id):
        fields = self.request(request_id)
        saved = self.state["requests"].get(request_id)
        if saved:
            require(fields == saved["fields"] or (fields is None and saved["step"] == "reported"),
                    "held: absent or changed request after close intent")
            if saved["step"] == "reported" or (saved["step"] == "completed" and saved["boot"] != self.boot):
                print(json.dumps(saved, sort_keys=True))
                return
        require(self.state["boot"] == self.boot and self.state["phase"] == "ready",
                "held: current boot needs reconciliation")
        require(fields is not None, "no such retirement request")
        _, _, _, name, number, fs, _ = fields
        if not saved:
            require(not any(item["step"] != "reported" and item["boot"] == self.boot
                            for item in self.state["requests"].values()), "held: another request owns retirement")
            require(not any(item["fields"][3] == name and item["step"] == "reported"
                            and self.request(item["fields"][0]) is not None
                            for item in self.state["requests"].values()), "held: earlier successor has not been acknowledged")
            generation = self.active(name)
            require(generation is not None and generation["step"] == "current" and not generation["tainted"]
                    and (str(generation["number"]), generation["fs"]) == (number, fs),
                    "request does not name the actual current generation")
            device = self.mapped(name, generation)
            require(device is not None and self.mount_state(name, device) and self.probe_fs(name) == fs,
                    "requested current mapping and mount are unverified")
            self.withdraw("request-withdraw")
            saved = {"fields": fields, "boot": self.boot, "step": "intent"}
            self.state["requests"][request_id] = saved
            self.save("close-intent")
            self.publish_manifest()
            self.point("close-intent-visible")
        require(saved["boot"] == self.boot, "held: request interrupted by restart; owner disposition required")
        self.policy()
        if saved["step"] == "intent":
            generation = self.active(name)
            require(generation is not None and (str(generation["number"]), generation["fs"]) == (number, fs)
                    and not generation["tainted"], "held: close intent no longer matches current generation")
            require(self.close_generation(name, generation, "request"),
                    "held: mapping absent without fresh request-specific closure attribution")
            saved["step"] = "closed"
            self.save("close-receipt")
        if saved["step"] == "closed":
            generation = self.active(name)
            require(generation is not None and (str(generation["number"]), generation["fs"]) == (number, fs)
                    and not generation["tainted"] and self.mapped(name, generation) is None,
                    "held: request-bound closure no longer matches")
            self.retire(generation, "rekey", request_id)
            saved["step"] = "completed"
            self.save("request-completion")
        self.publish_manifest()
        if self.active(name) is None:
            self.reserve(name)
        self.open_generation(name, self.active(name))
        saved["step"] = "reported"
        self.save("request-reportable")
        self.publish_ready()
        print(json.dumps(saved, sort_keys=True))

    def manifest_bytes(self):
        rows = [("format", "7")]
        for name in NAMES:
            for gen in self.state["volumes"][name]:
                number = gen["number"]
                if gen["step"] == "current":
                    rows.append(("cur", name, number, "luks2" if name == "instance" else "plain-ephemeral",
                                 gen["luks"], gen["fs"], self.backing(name), str(SIZES[name]) + "G", gen["at"],
                                 "yes" if name in self.state["preallocated"] else "no",
                                 "yes" if gen["tainted"] else "no",
                                 "yes" if gen.get("metadata_csum") else "no"))
                elif gen["step"] in ("reserved", "opening") and name in SCRATCH:
                    rows.append(("opening", name, number, gen["fs"],
                                 gen.get("opening_boot", self.state["boot"]),
                                 "yes" if gen["step"] == "opening" else "no",
                                 "yes" if gen["tainted"] else "no"))
                elif gen["step"] == "retired":
                    rows.append(("ret", name, number, gen["fs"], gen["at"], gen["reason"], gen["request"],
                                 "yes" if gen["tainted"] else "no"))
        for saved in self.state["requests"].values():
            if saved["step"] in ("completed", "reported"):
                rows.append(("done", *saved["fields"], saved["boot"]))
            else:
                rows.append(("intent", *saved["fields"], saved["boot"]))
        rows.extend(("restore", serial, name, boot) for serial, name, boot in self.state["restores"])
        incident = self.state.get("policy_sample")
        if incident and incident[1]:
            rows.append(("incident", incident[0], *(item.removeprefix("scratch:") if isinstance(item, str) else item
                                                   for ref in incident[1] for item in ref)))
        return "".join("\t".join(map(str, row)) + "\n" for row in rows).encode()

    def check_manifest_custody(self):
        try:
            raw = read_regular(self.manifest, os.geteuid())
        except FileNotFoundError:
            return
        tags = {line.partition(b"\t")[0] for line in raw.splitlines()}
        require(not tags.intersection({b"enrollment", b"bound"}),
                "held: manifest enrollment or bound generation requires its lifecycle owner")

    def publish_manifest(self):
        self.check_manifest_custody()
        data = self.manifest_bytes()
        atomic(self.manifest, data)
        self.point("manifest")
        return data

    def publish_ready(self):
        self.policy()
        rows = [self.boot]
        for name in NAMES:
            generation = self.active(name)
            self.preallocation(name)
            require(generation is not None and generation["step"] == "current" and not generation["tainted"],
                    f"held: incomplete or tainted generation: {name}")
            device = self.mapped(name, generation)
            require(device is not None and self.mount_state(name, device) and self.probe_fs(name) == generation["fs"],
                    f"held: current mapper, mount or UUID differs: {name}")
            self.qualify_fs(name, generation)
            require(generation.get("metadata_csum"), f"held: missing owner feature measurement: {name}")
            rows.append(f"{name} {generation['number']} {generation['fs']}")
        data = self.publish_manifest()
        rows.insert(1, "manifest-sha256 " + hashlib.sha256(data).hexdigest())
        atomic(self.ready, ("\n".join(rows) + "\n").encode())
        self.point("ready")

    def restore(self, name):
        self.withdraw("restore-withdraw")
        prior = self.state["restores"]
        if not prior or prior[-1][1] != name:
            self.state["restore_serial"] += 1
            prior.append([self.state["restore_serial"], name, self.boot])
            self.save("restore-event")
        self.publish_manifest()
        print("held: restore event recorded; positive independent owner provenance required")

    def setup_roots_only(self):
        for name, records in self.state["volumes"].items():
            # A prior generation may have held registrations we can no longer inspect.
            if len(records) > 1 or records and records[0]["step"] == "retired":
                return False
            generation = self.active(name)
            if name not in self.state["backings"]:
                require(not self.mapper(name).exists() and not self.mount_state(name),
                        f"held: unanchored mapper or mount: {name}")
                continue
            device = self.mapped(name, generation)
            mounted = device is not None and self.mount_state(name, device)
            if not mounted:
                if generation and (generation["step"] == "current" or generation.get("mount_intent")):
                    return False
                continue
            if self.probe_fs(name) != generation["fs"]:
                return False
            root = os.open(self.mounts / name, DIR_FLAGS)
            try:
                info = os.fstat(root)
                if not STUB and f"{os.major(info.st_dev)}:{os.minor(info.st_dev)}" != device:
                    return False
                if os.listdir(root) != ["lost+found"]:
                    return False
                entry = os.stat("lost+found", dir_fd=root, follow_symlinks=False)
                if not stat.S_ISDIR(entry.st_mode) or entry.st_uid != os.geteuid() or entry.st_mode & 0o077:
                    return False
                lost = os.open("lost+found", DIR_FLAGS, dir_fd=root)
                try:
                    if identity(os.fstat(lost)) != identity(entry) or os.listdir(lost):
                        return False
                finally:
                    os.close(lost)
            finally:
                os.close(root)
        return True

    def teardown(self):
        require(self.state["disposable"] and not self.state.get("policy_sample"),
                "held: teardown requires an unheld disposable setup")
        # A unit can exist before the installed flag is durable.
        unit = self.unit.exists() or self.unit.is_symlink()
        if unit:
            require(read_regular(self.unit, os.geteuid(), 0o644) in (
                LEGACY_UNIT, boot_unit(self.account[0])), "held: boot unit differs from owner tool")
        if self.installed.exists() or self.installed.is_symlink():
            require(hashlib.sha256(read_regular(self.installed, os.geteuid(), 0o755)).hexdigest()
                    == self.state["install_sha256"], "held: installed binary differs from owner state")
        if not self.state.get("teardown"):
            try:
                manifest = read_regular(self.manifest, os.geteuid())
            except FileNotFoundError:
                raise ValueError("no owner manifest; resume setup before disposable teardown") from None
            lines = manifest.splitlines()
            tags = {line.partition(b"\t")[0] for line in lines}
            require(lines and lines[0] == b"format\t7"
                    and tags <= {b"format", b"cur", b"opening", b"ret", b"done", b"intent",
                                 b"restore", b"incident", b"enrollment", b"bound"},
                    "held: unrecognized owner manifest")
            require(not tags.intersection({b"bound", b"restore", b"incident", b"intent"}),
                    "held: manifest has bound generation, restore, policy, or close intent")
            requests = set(self.requests.glob("*.tsv"))
            pending = self.state.get("teardown_pending")
            if not tags.intersection({b"enrollment", b"done", b"ret"}) and pending is None:
                # A kill after the state sync may leave only the preceding projection.
                manifest = self.publish_manifest()
            never_enrolled = (manifest == self.manifest_bytes()
                              and b"enrollment" not in tags and b"done" not in tags
                              and not self.state["requests"] and not requests and pending is None
                              and not any(self.requests.glob("policy-*.json"))
                              and not any(gen["tainted"] for volume in self.state["volumes"].values()
                                          for gen in volume)
                              and self.setup_roots_only())
            if never_enrolled:
                self.withdraw("teardown-withdraw")
            else:
                digest = hashlib.sha256(manifest).hexdigest()
                if pending is None:
                    self.withdraw("teardown-withdraw")
                    pending = [uuid.uuid4().hex, digest]
                    self.state["teardown_pending"] = pending
                    self.save("teardown-pending")
                require(pending[1] == digest, "held: manifest differs since teardown fencing")
                challenge = self.pub / "teardown.tsv"
                atomic(challenge, ("teardown-challenge\t" + "\t".join(pending) + "\n").encode())
                try:
                    permit = read_regular(self.requests / "teardown.tsv", self.owner, 0o600)
                except FileNotFoundError:
                    raise ValueError("held: waiting for supervisor unbound disposable authorization") from None
                require(permit == ("unbound-disposable\t" + "\t".join(pending) + "\n").encode(),
                        "held: missing current unbound disposable authorization")
                require(not requests - {self.requests / "teardown.tsv"}, "held: outstanding requests")
            self.state["teardown"] = True
            self.state["teardown_unit"] = unit or self.state["installed"]
            self.save("teardown-intent")
        for name in NAMES:
            self.check_store()
            try:
                self.backing_stat(name)
            except FileNotFoundError:
                require(not self.mapper(name).exists(), f"held: missing backing for mapper: {name}")
                self.mount_state(name)
                continue
            self.close_generation(name, self.active(name), "teardown-" + name)
            self.backing_stat(name)
            os.unlink(self.backing(name).name, dir_fd=self.store_fd)
            os.fsync(self.store_fd)
            self.point("teardown-remove-" + name)
        os.fsync(self.store_fd)
        if unit:
            self.cmd("systemctl", "stop", UNIT_NAME)
            self.cmd("systemctl", "disable", UNIT_NAME)
        remove_owner_file(self.unit)
        self.point("teardown-unit-removed")
        if unit or self.state.get("teardown_unit", self.state["installed"]):
            self.cmd("systemctl", "daemon-reload")
        for path in (self.installed, self.key, self.ready, self.manifest, self.pub / "teardown.tsv"):
            remove_owner_file(path)
        # Clear the latch last so each earlier cleanup step can retry.
        remove_owner_file(self.state_file)
        self.point("teardown-complete")

    def install(self):
        if STUB:
            self.installed.parent.mkdir(parents=True, exist_ok=True)
            self.unit.parent.mkdir(parents=True, exist_ok=True)
        atomic(self.installed, self.install_bytes, 0o755)
        self.point("install-script")
        atomic(self.unit, boot_unit(self.account[0]))
        self.point("install-unit")
        self.cmd("systemctl", "daemon-reload")
        self.cmd("systemctl", "enable", UNIT_NAME)
        self.point("enable-unit")
        self.state["installed"] = True
        self.save("unit-installed")


def main():
    require(resource.getrlimit(resource.RLIMIT_CORE) == (0, 0), "core limits must both be zero")
    prctl = ctypes.CDLL(None, use_errno=True).prctl
    prctl.argtypes = (ctypes.c_int,) + (ctypes.c_ulong,) * 4
    prctl.restype = ctypes.c_int
    require(prctl(4, 0, 0, 0, 0) == 0 and prctl(3, 0, 0, 0, 0) == 0, "cannot disable dumpability")
    os.umask(0o022)
    if STUB:
        require(os.geteuid() != 0 and len(ARGS) >= 3, "stub requires an unprivileged test user and fixture")
        root = Path(ARGS[1]).resolve(strict=True)
        require(root.parent == Path("/tmp") and root.name.startswith("upms-luks-test-")
                and root.stat().st_uid == os.getuid() and stat.S_IMODE(root.stat().st_mode) == 0o700,
                "stub root must be a private test directory in /tmp")
        action, *args = ARGS[2:]
    else:
        require(os.geteuid() == 0, "owner tool requires root")
        root = Path("/")
        require(bool(ARGS), "missing owner operation")
        action, *args = ARGS
    commands = {"setup": 2, "open": 0, "status": 0, "rekey": 1, "restore": 1,
                "teardown": 0, "close": 0, "destroy": 0}
    account = None
    if action in ("setup", "open", "rekey", "teardown"):
        require(len(args) >= 2 and args[-2] == "--owner-user", f"{action} requires --owner-user NAME")
        account = owner_account(args[-1])
        args = args[:-2]
    require(action in commands and len(args) == commands[action], "invalid owner operation or argument count")
    if action == "restore":
        require(args[0] in NAMES, "unknown restore allocation")
    tool = Tool(root, account)
    if action == "setup":
        require(args[0] == "--expect-sha256" and DIGEST.fullmatch(args[1]), "setup requires --expect-sha256 HEX")
        source = Path(os.path.abspath(SOURCE))
        parent = trusted_dir(root, source.parent)
        try:
            tool.install_bytes = read_regular(source.name, os.geteuid(), parent=parent)
        finally:
            os.close(parent)
        require(hashlib.sha256(tool.install_bytes).hexdigest() == args[1], "setup source SHA-256 mismatch")
    tool.locked(action, args)


try:
    main()
except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
    sys.exit("upms-luks: " + str(error))
PYTHON
