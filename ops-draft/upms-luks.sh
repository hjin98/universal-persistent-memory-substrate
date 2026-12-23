#!/bin/bash
# Gate B owner tool, format 8 (B-0b implementation revision 6).
# Before setup, stage the reviewed gateb_protocol, gateb_lock, gateb_policy,
# gateb_storage, gateb_scratch, gateb_project_quota, gateb_b0d_lock, gateb_b0d_launch,
# gateb_b0d_close, gateb_proc and gateb_host modules as root-owned mode 0644
# in R/usr/local/lib/upms-gateb. The interpreter loads
# exactly the verified bytes. Setup installs the exact reviewed script bytes.
# The boot entry is "open". Enrolled close, replacement and teardown are held.
set -euo pipefail
ulimit -Sc 0
ulimit -Hc 0
exec /usr/bin/python3 -I -S - "$0" "$@" <<'PYTHON'
import ctypes
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import signal
import stat
import struct
import subprocess
import sys
import tempfile
from contextlib import ExitStack
from dataclasses import replace
from types import ModuleType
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
LEGACY_COPY = re.compile(r"upgrade-[a-z2-7]{26}\.upmsimg(?:\.partial)?")
SCRATCH_ROLES = tuple("scratch:" + name for name in SCRATCH)
ROLL_BACK = frozenset((
    "authorize_first_enrollment", "activate_enrollment", "clear_policy_guard",
    "finish_policy_invalidation", "owner_disposes_unavailable_scratch",
    "owner_resolves_unbound_scratch", "boot-settled", "policy-sampled",
))
ROLL_FORWARD = frozenset((
    "setup-state", "boot-intent", "instance-current", "restore-event",
    "policy-sampling", "policy-incident", "policy-project", "persist_generation_taint",
    *(f"{op}-{name}" for name in SCRATCH for op in (
        "reserve_generation", "record_open_intent", "publish_generation",
        "record_restart_retirement", "retire_interrupted_open")),
))
PREFIX_HOLD = "held: manifest differs from the durable owner prefix"
JOURNAL_HOLD = "held: owner publication journal differs from the durable owner prefix"
SERIAL_HOLD = "held: generation or restore history missing beneath serial"
SERIAL_PUBLICATIONS = {"restore-event": "restore-serial",
                       **{f"reserve_generation-{name}": f"serial-{name}" for name in SCRATCH}}
GATED = frozenset(("rekey", "retire", "close", "destroy", "withdraw-retirement-readiness",
                   "close-requested-mapping", "record-request-completion", "retirement-completion",
                   "remove-acknowledged-request", "publish-retirement-request", "adopt",
                   "close-dependent-successor", "remove-partial-nonce-temporary"))
DEFERRED = frozenset(("authorize-reregister", "terminal", "reregister"))
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
FS_IOC_GETVERSION = 0x80087601  # ext4 on Linux x86-64 returns a native u32
MODEL_SHA256 = "7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2"
LOCK_SHA256 = "f0a88fb437734c700c6b04c7489ea87f984a3ebf10f378499d5cb97d29eae13e"
B0D_LOCK_SHA256 = "5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51"
PROC_SHA256 = "d84cdf6cc4c3bfc6ad2ab84507510b3efbd4b0a8a736cafb9334c89d1271f046"
HOST_SHA256 = "b64ddfdcbf3ccd6e8c4e035e462e2cfb0fa3ae33c4b4744d625660a9892d8d50"
B0D_LAUNCH_SHA256 = "e3203f1f6372b867b9dc3196c57ac36f2354a6ba77d3d33fe72db0059bdfd36d"
B0D_CLOSE_SHA256 = "c11aaecb43bb15363363f07104b306e441f350b990951728d2381c92a5da718d"
OWNER_STUB_SHA256 = "77a32c463c1da9f06de63d499ef62a1b09ac03a1cd3eb3d6e852cc1b4afc8c4b"
POLICY_SHA256 = "421375281302b221d0980125a5d3af46b9255259f3a55589d61cdd75e1327706"
STORAGE_SHA256 = "a79337229a726f569946e66498330e52dc847430605d89c39283f877e1537d36"
SCRATCH_SHA256 = "5e61c1e5d202b27f3df7fb724a188fe49a12f1b62ebbb733721f2c758f9ae62f"
QUOTA_SHA256 = "b6571324f1cad8a4a9f4d5e0f3a01119eba6f89f92001960923f4b96706cbab4"
QUOTA_STUB_SHA256 = "ddbdef6d509bc30b205763d321935aee1cef1bd0dcf7a0d5c74aa8b989df9b1d"
LAYOUT_SHA256 = "b8e4026a78920f37b563ab29a1e2e3a939cd57c0315524d02828fbc9b12b7a8c"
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


def digest(raw):
    return hashlib.sha256(raw).hexdigest() if raw is not None else None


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


def atomic(path, data, mode=0o644, *, point=lambda label: None):
    # A stable, root-only work area is used for metadata. Never resume from
    # a temporary file. An acknowledged replacement includes the parent sync.
    fd, temp = tempfile.mkstemp(prefix="." + path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            os.fchmod(stream.fileno(), mode)
            stream.write(data)
            stream.flush()
            point("before-file-sync")
            os.fsync(stream.fileno())
            point("after-file-sync")
        os.replace(temp, path)
        point("after-rename")
        sync_dir(path.parent)
        point("after-parent-sync")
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


def directory_generation(fd):
    value = bytearray(4)
    try:
        require(fcntl.ioctl(fd, FS_IOC_GETVERSION, value) == 0,
                "held: invalid role inode generation reply")
    except OSError as error:
        if STUB and error.errno in (errno.ENOTTY, errno.EOPNOTSUPP, errno.ENOSYS):
            return None
        raise ValueError("held: role inode generation unavailable") from error
    return struct.unpack("=I", value)[0]


def own_formatter_directory(fd, uid, gid):
    if STUB:
        os.setxattr(fd, "user.stub_uid_gid", f"{uid}:{gid}".encode())
    else:
        os.fchown(fd, uid, gid)


def stopped_source_file(parent, name, owner, size):
    def stamp(info):
        return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_nlink,
                info.st_size, info.st_mtime_ns, info.st_ctime_ns)

    try:
        with os.fdopen(os.open(name, FILE_FLAGS, dir_fd=parent), "rb") as stream:
            info = os.fstat(stream.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_dev == os.fstat(parent).st_dev
                    and info.st_uid == owner and info.st_nlink == 1
                    and info.st_mode & stat.S_IRUSR and not info.st_mode & 0o022,
                    f"held: unreadable stopped-source {name}")
            raw = stream.read(size + 1)
            require(stamp(info) == stamp(os.fstat(stream.fileno()))
                    == stamp(os.stat(name, dir_fd=parent, follow_symlinks=False)),
                    f"held: ambiguous stopped-source {name}")
    except OSError:
        raise ValueError(f"held: unreadable stopped-source {name}") from None
    return raw


def crc32c(raw):
    checksum = 0xffffffff
    for byte in raw:
        checksum ^= byte
        for _ in range(8):
            checksum = (checksum >> 1) ^ (0x82f63b78 if checksum & 1 else 0)
    return checksum ^ 0xffffffff


def stopped_source(live, owner, names):
    require("postmaster.pid" not in names, "held: stopped source unproved: postmaster.pid present")
    require(stopped_source_file(live, "PG_VERSION", owner, 3) == b"16\n",
            "held: stopped-source PostgreSQL version differs")
    try:
        global_fd = os.open("global", DIR_FLAGS, dir_fd=live)
    except OSError:
        raise ValueError("held: unreadable stopped-source global directory") from None
    try:
        info = os.fstat(global_fd)
        require(info.st_dev == os.fstat(live).st_dev, "held: ambiguous stopped-source global directory")
        control = stopped_source_file(global_fd, "pg_control", owner, 8192)
        require(identity(info) == identity(os.stat("global", dir_fd=live, follow_symlinks=False)),
                "held: ambiguous stopped-source global directory")
    finally:
        os.close(global_fd)
    # PostgreSQL 16, native 64-bit ControlFileData layout. Refuse an
    # incompatible ABI before interpreting the system identifier or DBState.
    require(len(control) == 8192, "held: unreadable stopped-source pg_control size")
    system_id, control_version, catalog_version, state = struct.unpack_from("=QIII", control)
    require((control_version, catalog_version) == (1300, 202307071)
            and struct.unpack_from("=d", control, 208)[0] == 1234567.0,
            "held: stopped-source pg_control version or layout differs")
    require(crc32c(control[:288]) == struct.unpack_from("=I", control, 288)[0] and system_id > 0,
            "held: ambiguous stopped-source pg_control checksum or system identifier")
    require(state == 1, "held: stopped-source pg_control is not DB_SHUTDOWNED")
    require(set(os.listdir(live)) == set(names), "held: stopped-source directory changed during observation")
    return str(system_id)


def owner_account(name, root):
    require(OWNER_NAME.fullmatch(name), "invalid --owner-user name")
    if STUB:
        return [name, os.getuid(), os.getgid(), str(root)]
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
        self.owner_uid = os.geteuid()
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
        self.journal = self.pub / locks.OWNER_PUBLICATION
        self.state_file = self.keys / "owner-v8.json"
        self.serials = self.pub / "serials.tsv"
        self.storage_record = self.pub / storage.RECORD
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
            if program == "mke2fs":
                env["MKE2FS_CONFIG"] = str(self.root / "shims/mke2fs.conf")
        else:
            executable = program
            env = {"PATH": PATH, "LC_ALL": "C"}
        # Do not relay child output, including error output, to owner logs.
        # Children inherit the lock so the next owner cannot race a surviving
        # child if this process is killed during a command.
        if self.b0d is not None:
            require(program in {"findmnt", "blkid", "dumpe2fs"}
                    or (program == "cryptsetup" and args[0] == "status"),
                    "held: B-0d owner helper is read-only")
            self.acquisition.check()
            inherited = ()
        else:
            inherited = (self.acquisition._legacy_child_fd(),)
        result = subprocess.run([executable, *map(str, args)], env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                pass_fds=inherited, check=False)
        require(result.returncode in allowed, f"{program} failed ({result.returncode})")
        return result.returncode, result.stdout.decode("utf-8")

    def point(self, label):
        if STUB:
            with (self.root / "trace").open("a") as trace:
                trace.write(label + "\n")
            transition = self.root / "switch-off-after"
            if transition.exists() and transition.read_text().strip() == label:
                transition.unlink()
                (self.pub / "gate-b-enable").write_bytes(b"disabled\n")
            fault = self.root / "sync-fault"
            if fault.exists() and fault.read_text().strip() == label:
                fault.unlink()
                raise OSError("fixture sync fault at " + label)
            trigger = self.root / "kill"
            if trigger.exists():
                target, remaining = trigger.read_text().split()
                if target == label:
                    if remaining == "1":
                        trigger.unlink()
                        os.kill(os.getpid(), signal.SIGKILL)
                    trigger.write_text(f"{target} {int(remaining) - 1}\n")

    def locked(self, action, args):
        legacy = self.run / "lifecycle.lock"
        try:
            sealed = stat.S_IMODE(legacy.lstat().st_mode) == 0
        except FileNotFoundError:
            sealed = False
        if not sealed and action in ("setup", "open"):
            self.preflight_boot()
            self.bind_scratch()
        self.b0d = load_b0d_lock(self.root) if sealed or action == "provision-b0d" else None
        if sealed:
            namespace = self.b0d.Namespace.observe(self.root, owner_uid=os.geteuid(), owner_gid=os.getegid())
            require(namespace is not None, "held: B-0d seal changed")
            context = self.b0d.acquire(namespace, actor="O", mode="exclusive", scope="lifecycle",
                                       verifier=self.verify_readiness)
        else:
            context = locks.acquire(self.root, actor="O", mode="exclusive", fixture=STUB,
                                    verifier=self.verify_readiness)
        with context as acquisition, ExitStack() as exclusions:
            self.acquisition = acquisition
            if action == "provision-b0d":
                require(STUB and not sealed and self.account is not None, "held: fixture provisioning only")
                require(not locks.read_gate_b_switch(acquisition), "held: fixture provisioning requires closure")
                namespace = self.b0d.Namespace(self.root, service_uid=self.owner, service_gid=self.group,
                                                owner_uid=os.geteuid(), owner_gid=os.getegid())
                namespace.provision()
                return
            if sealed:
                require(action in {"status", "authorize", "activate"}, "held: B-0d owner operation deferred")
            self.plan_session = acquisition.identity
            self.fresh_intents = set()
            self.dir_pins = {}
            self.exclusions = exclusions
            try:
                self.run_locked(action, args)
            finally:
                for fd in self.dir_pins.values():
                    os.close(fd)
                if hasattr(self, "store_fd"):
                    os.close(self.store_fd)

    def run_locked(self, action, args):
        if action in GATED:
            raise ValueError("B-0d: protected owner transaction")
        if action in DEFERRED:
            raise ValueError("deferred: owner authorization or transition is pending")
        self.check_legacy_and_public_gate(action)
        if action == "setup":
            self.check_setup_gate()
        incident_only = action in ("setup", "open") and self.preflight_boot(locked=True)
        if incident_only:
            require(self.read_publication() is None, "held: owner publication unresolved")
        if STUB and action == "setup" and not incident_only:
            self.store.parent.mkdir(parents=True, exist_ok=True)
        self.store_fd = trusted_dir(self.root, self.store, create_last=action == "setup" and not incident_only)
        require(stat.S_IMODE(os.fstat(self.store_fd).st_mode) == 0o700, "unexpected backing store mode")
        if action == "setup" and not incident_only:
            for path, mode in ((self.keys, 0o700), (self.pub, 0o755), (self.mounts, 0o755)):
                directory(path, mode)
        for path, mode in ((self.keys, 0o700), (self.pub, 0o755), (self.mounts, 0o755)):
            fd = trusted_dir(self.root, path)
            try:
                require(stat.S_IMODE(os.fstat(fd).st_mode) == mode, "unexpected owner directory mode")
            finally:
                os.close(fd)
        if action == "setup" and not incident_only:
            # Persist the names of both metadata directories before relying on
            # a journal in one to order a rename in the other.
            sync_dir(self.pub.parent)
        self.load(action, args)
        self.read_config()
        self.check_history()
        if action == "status":
            readiness = self.observe_readiness()
            if readiness.status != "unproved":
                self.back_check_owner_records(readiness=readiness)
            print(readiness.status)
            require(readiness.status != "unproved", readiness.reason)
            return
        self.inner_gate(action)
        if incident_only:
            self.policy(failures=incident_only)
        if action == "teardown":
            self.teardown()
        elif action == "restore":
            self.restore(args[0])
        elif action == "policy-check":
            self.policy(check_only=False)
        elif action == "project-policy":
            self.project_policy()
        elif action in ("authorize", "activate"):
            self.enroll(action, args)
        elif action == "disposition":
            self.disposition(*args)
        elif action in ("setup", "open"):
            self.open_all(setup=action == "setup")

    def check_legacy_and_public_gate(self, action):
        if self.account is None:
            self.requests = self.root / "requests" if STUB else None
        try:
            raw = locks.read_owner_file(self.acquisition, self.manifest)
        except FileNotFoundError:
            raw = None
        self.public_before = raw
        if raw is not None:
            tags = {line.partition(b"\t")[0] for line in raw.splitlines()}
            require(raw.startswith(b"format\t8\n") and b"bound" not in tags,
                    "held: legacy manifest or bound custody")
            if action in ("setup", "open", "teardown", "authorize", "activate", "disposition"):
                require(b"intent" not in tags, "held: interrupted_close_requires_owner_reconciliation")
                require(b"done" not in tags, "B-0d: close completion or successor")
            if action in ("setup", "teardown"):
                require(b"enrollment" not in tags, "B-0d: enrolled setup or teardown")
        require(not os.path.lexists(self.keys / "owner-v7.json"), "held: revision 7 owner history")

    def check_setup_gate(self):
        try:
            raw = locks.read_owner_file(self.acquisition, self.state_file, mode=0o600)
        except FileNotFoundError:
            self.state = {"requests": {}, "restores": []}
        else:
            self.state = json.loads(raw, object_pairs_hook=unique_object)
            require(self.state["version"] == 8, "held: unsupported owner state")
            require(self.state["owner_account"] == self.account, "owner account differs from setup state")
        self.read_config()
        self.ledger, _ = self.chains()
        self.inner_gate("setup")

    def load(self, action, args):
        raw = self.read_optional(self.state_file, mode=0o600)
        journal = self.read_publication()
        if raw is None:
            require(action == "setup" and self.public_before is None and not os.path.lexists(self.ready),
                    "held: owner history missing")
            self.state = {
                "version": 8, "boot": self.boot, "phase": "booting", "installed": False,
                "store_identity": identity(os.fstat(self.store_fd)), "backings": {}, "preallocated": [],
                "volumes": {name: [] for name in NAMES}, "requests": {}, "restores": [],
                "restore_serial": 0, "generation_serials": dict.fromkeys(SCRATCH, 1),
                "owner_account": self.account, "install_sha256": args[1], "formatter": self.formatter,
            }
            serial = self.read_optional(self.serials)
            private_residue = list(self.keys.iterdir())
            # A killed initial state write may leave a named tempfile. It is
            # never evidence and is removable only with the exact initial journal.
            initial_temps = journal is not None and all(
                re.fullmatch(r"\.owner-v8\.json\.[a-z0-9_]{8}", path.name)
                and stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid()
                and info.st_nlink == 1 and stat.S_IMODE(info.st_mode) == 0o600
                for path in private_residue for info in (path.lstat(),))
            require((not private_residue or initial_temps) and not any(self.store.iterdir())
                    and serial in (None, self.serial_bytes()), "held: earlier backing, key or serial custody")
            if journal is not None:
                require(journal["operation"] == "setup-state"
                        and journal["before_manifest"] is None and journal["before_state"] is None
                        and serial == self.serial_bytes(), JOURNAL_HOLD)
                if private_residue:
                    remove_owner_file(self.state_file)
                self.clear_publication()
            self.read_config()
            if self.ledger_path:
                self.state["identity_config"] = [self.instance, self.ledger_path]
                self.check_history()
            if serial is None:
                self.publish_serials("initial-serials")
            else:
                sync_dir(self.pub)
            self.publish("setup-state")
            return
        self.state = json.loads(raw, object_pairs_hook=unique_object)
        require(self.state["version"] == 8, "held: unsupported owner state")
        if self.account is None:
            self.account = self.state["owner_account"]
            _, self.owner, self.group, home = self.account
            self.requests = (self.root / "requests" if STUB else
                             Path(home) / ".local/state/upms/retire-requests")
        require(self.state["owner_account"] == self.account, "owner account differs from setup state")
        if action == "setup":
            require(self.state["install_sha256"] == args[1], "setup SHA-256 differs from owner state")
        self.check_store()
        if action in ("setup", "open"):
            require(all(item["step"] != "current" or "storage" in item
                        for item in self.state["volumes"]["instance"]),
                    "held: legacy generation storage unbound")
            require(self.state.get("formatter") == self.formatter, "held: formatter binding differs from setup")
        if self.state.get("teardown") and action == "teardown":
            require(self.state["teardown_boot"] == self.boot, "held: later-boot teardown")
            require(journal is None, JOURNAL_HOLD)
            return
        if journal is not None:
            self.recover_publication(raw, journal)
        self.check_public()

    def read_serials(self):
        try:
            return locks.read_owner_file(self.acquisition, self.serials)
        except FileNotFoundError:
            raise ValueError("held: owner serial document missing") from None

    def check_serials(self, *, state=None, serials=None):
        state = self.state if state is None else state
        serials = self.read_serials() if serials is None else serials
        require(serials == self.serial_bytes(state) and state["restore_serial"] == len(state["restores"]),
                SERIAL_HOLD)
        for name in SCRATCH:
            require([item["number"] for item in state["volumes"][name]]
                    == list(range(1, state["generation_serials"][name])),
                    "held: generation history missing beneath serial")

    def check_public(self):
        self.check_serials()
        try:
            manifest = locks.read_owner_file(self.acquisition, self.manifest)
        except FileNotFoundError:
            raise ValueError("held: owner manifest missing") from None
        require(manifest == self.manifest_bytes(), PREFIX_HOLD)

    def read_optional(self, path, *, mode=0o644, limit=None):
        try:
            return locks.read_owner_file(self.acquisition, path, mode=mode, limit=limit)
        except FileNotFoundError:
            return None

    def read_publication(self):
        try:
            raw = self.read_optional(self.journal, mode=0o600)
        except (OSError, ValueError):
            raise ValueError("held: owner publication journal unreadable or untrusted") from None
        if raw is None:
            return None
        try:
            journal = json.loads(raw, object_pairs_hook=unique_object)
            operation = journal["operation"]
            require(set(journal) == {"format", "operation", "before_manifest", "before_state",
                                     "after_manifest", "after_state", "rollback_state", "successor_state"}
                    and type(journal["format"]) is int and journal["format"] == 2
                    and raw == canonical(journal) + b"\n"
                    and operation in ROLL_FORWARD | ROLL_BACK, "journal format")
            for name in ("before_manifest", "before_state", "after_manifest", "after_state"):
                value = journal[name]
                if operation != "setup-state" or not name.startswith("before_"):
                    require(isinstance(value, str) and DIGEST.fullmatch(value), "journal digest")
                else:
                    require(value is None, "journal initial predecessor")
            rollback = journal["rollback_state"]
            if operation in ROLL_BACK:
                require(isinstance(rollback, str) and digest(rollback.encode("ascii")) == journal["before_state"],
                        "journal predecessor bytes")
            else:
                require(rollback is None, "journal unexpected rollback")
            successor = journal["successor_state"]
            if operation in SERIAL_PUBLICATIONS:
                require(isinstance(successor, str) and digest(successor.encode("ascii")) == journal["after_state"],
                        "journal successor bytes")
            else:
                require(successor is None, "journal unexpected successor")
        except (ValueError, KeyError, TypeError):
            raise ValueError("held: invalid owner publication journal") from None
        return journal

    def clear_publication(self):
        self.acquisition.check()
        self.point("publication-before-unlink")
        self.journal.unlink()
        self.point("publication-after-unlink")
        sync_dir(self.pub)
        self.point("publication-after-parent-sync")
        locks.check_owner_publication(self.acquisition, self.pub)

    def check_publication_successor(self, state, journal):
        operation = journal["operation"]
        classification = "rollback" if operation in ROLL_BACK else "forward"
        require(state.get("publication_operation") == [operation, classification], JOURNAL_HOLD)
        projection = self.manifest_bytes(state)
        require(digest(projection) == journal["after_manifest"], JOURNAL_HOLD)
        return projection

    def recover_serial_publication(self, journal, serials):
        successor = journal["successor_state"].encode("ascii")
        state = json.loads(successor, object_pairs_hook=unique_object)
        projection = self.check_publication_successor(state, journal)
        previous_serials = self.serial_bytes()
        self.check_serials(serials=previous_serials)
        next_serials = self.serial_bytes(state)
        # Only the named serial can advance, exactly once. The journal's
        # private successor is usable only beside that independently read prefix.
        expected = dict(self.state, generation_serials=self.state["generation_serials"].copy())
        operation = journal["operation"]
        if operation == "restore-event":
            expected["restore_serial"] += 1
        else:
            expected["generation_serials"][operation.removeprefix("reserve_generation-")] += 1
        require(next_serials == self.serial_bytes(expected), JOURNAL_HOLD)
        self.check_serials(state=state, serials=next_serials)
        require(serials in (previous_serials, next_serials), SERIAL_HOLD)
        if serials == next_serials:
            sync_dir(self.pub)
            self.replace_file(self.state_file, successor, "publication-forward-state", mode=0o600)
            self.state = state
            self.replace_file(self.manifest, projection, "publication-forward-manifest")

    def recover_publication(self, raw, journal):
        manifest = self.public_before
        current = digest(manifest)
        before, after = journal["before_manifest"], journal["after_manifest"]
        projection = self.manifest_bytes()
        rollback = journal["rollback_state"]
        if digest(raw) == journal["before_state"]:
            # Unapplied publication, or retry after the rollback rename.
            require(current == before and manifest == projection, JOURNAL_HOLD)
            if journal["successor_state"] is not None:
                self.recover_serial_publication(journal, self.read_serials())
            else:
                self.check_serials()
        else:
            require(digest(raw) == journal["after_state"]
                    and current in (before, after), JOURNAL_HOLD)
            projection = self.check_publication_successor(self.state, journal)
            self.check_serials()
            if rollback is not None and (current != after or before == after):
                predecessor = rollback.encode("ascii")
                self.state = json.loads(predecessor, object_pairs_hook=unique_object)
                self.check_serials()
                require(digest(self.manifest_bytes()) == before, JOURNAL_HOLD)
                self.replace_file(self.state_file, predecessor, "publication-rollback-state", mode=0o600)
            elif manifest != projection:
                # The state rename may have been visible before its parent sync.
                sync_dir(self.keys)
                self.replace_file(self.manifest, projection, "publication-forward-manifest")
        self.check_public()
        sync_dir(self.keys)
        sync_dir(self.pub)
        self.clear_publication()

    def save(self, label):
        self.acquisition.check()
        raw = canonical(self.state) + b"\n"
        self.replace_file(self.state_file, raw, label + "-state", mode=0o600)
        self.point(label)

    def replace_file(self, path, raw, label, *, mode=0o644, limit=None):
        self.acquisition.check()
        atomic(path, raw, mode, point=lambda cut: self.point(label + "-" + cut))
        require(locks.read_owner_file(self.acquisition, path, mode=mode, limit=limit) == raw,
                "held: publication readback differs")
        self.point(label)

    def publish(self, label):
        require(label in ROLL_FORWARD | ROLL_BACK, "held: unclassified owner publication")
        locks.check_owner_publication(self.acquisition, self.pub)
        manifest = self.read_optional(self.manifest)
        predecessor = self.read_optional(self.state_file, mode=0o600)
        if label == "setup-state":
            require(manifest is None and predecessor is None, PREFIX_HOLD)
        else:
            require(predecessor is not None and manifest is not None, PREFIX_HOLD)
            previous = json.loads(predecessor, object_pairs_hook=unique_object)
            require(manifest == self.manifest_bytes(previous), PREFIX_HOLD)
        # Distinguish repeated attempts even when their public projection is identical.
        self.state["publication_id"] = uuid.uuid4().hex
        classification = "rollback" if label in ROLL_BACK else "forward"
        self.state["publication_operation"] = [label, classification]
        projection = self.manifest_bytes()
        successor = canonical(self.state) + b"\n"
        journal = {"format": 2, "operation": label,
                   "before_manifest": digest(manifest), "after_manifest": digest(projection),
                   "before_state": digest(predecessor), "after_state": digest(successor),
                   "rollback_state": predecessor.decode("ascii") if label in ROLL_BACK else None,
                   "successor_state": successor.decode("ascii") if label in SERIAL_PUBLICATIONS else None}
        self.replace_file(self.journal, canonical(journal) + b"\n", label + "-journal", mode=0o600)
        if label in SERIAL_PUBLICATIONS:
            self.publish_serials(SERIAL_PUBLICATIONS[label])
        self.save(label)
        self.replace_file(self.manifest, projection, label + "-manifest")
        self.clear_publication()

    def withdraw(self, label):
        self.acquisition.check()
        self.point(label + "-before-unlink")
        self.ready.unlink(missing_ok=True)
        self.point(label + "-after-unlink")
        sync_dir(self.run)
        self.point(label + "-after-parent-sync")
        require(self.observe_readiness().status == "absent",
                "held: readiness withdrawal unverified")
        self.point(label)

    def serial_bytes(self, state=None):
        state = self.state if state is None else state
        return encode_rows([("format", 8),
                            *(("generation_serial", name, number) for name, number in
                              ((name, state["generation_serials"][name]) for name in SCRATCH)),
                            ("restore_serial", state["restore_serial"])])

    def publish_serials(self, label):
        self.replace_file(self.serials, self.serial_bytes(), label)

    def read_config(self):
        # Root-provisioned stable identity and external slot. The slot is never
        # created or inferred by this tool.
        config = self.pub / "instance.tsv"
        try:
            raw = locks.read_owner_file(self.acquisition, config)
        except FileNotFoundError:
            require(not self.state.get("enrollment") and not self.state.get("identity_config"),
                    "held: configured instance or ledger locator missing")
            self.instance, self.ledger_path = "", ""
            return
        self.instance, self.ledger_path = raw.decode("utf-8").removesuffix("\n").split("\t")
        require(raw == encode_rows([(self.instance, self.ledger_path)]) and ID.fullmatch(self.instance),
                "held: invalid owner instance configuration")
        path = Path(self.ledger_path)
        require(path.is_absolute() and str(path) == self.ledger_path and ".." not in path.parts
                and path != Path("/") and not path.is_relative_to("/mnt/upms"),
                "held: external ledger locator required")
        known = self.state.get("identity_config")
        require(known is None or known == [self.instance, self.ledger_path], "held: stable owner scope changed")

    def chains(self):
        if not self.ledger_path:
            return model.Ledger(), model.Ledger()
        try:
            raw = locks.read_supervisor_file(self.acquisition, self.root / self.ledger_path.lstrip("/"), self.owner)
        except (OSError, locks.LockUnavailable):
            raise ValueError("held: configured external ledger slot unreadable") from None
        doc = json.loads(raw, object_pairs_hook=unique_object)
        require(set(doc) == {"ledger", "policy", "ledger_expected_tail", "policy_expected_tail"},
                "held: incomplete ledger document")
        def chain(name):
            require(type(doc[name]) is list, "held: invalid chain")
            rows = tuple(model.decode_record(canonical(row)) for row in doc[name])
            result = model.Ledger(rows, doc[name + "_expected_tail"])
            require(model._valid_chain(result), "held: broken " + name + " chain")
            return result
        return chain("ledger"), chain("policy")

    def check_history(self):
        self.ledger, self.policy_log = self.chains()
        line = self.state.get("enrollment")
        rows = self.ledger.records
        require(not rows or line is not None, "held: owner enrollment line missing")
        if line is not None:
            require(line[:3:2] == [self.instance, self.ledger_path]
                    and (not rows and line[4] == "pending"
                         or rows and rows[0].kind == "enrolled" and rows[0].data == tuple(line[:4])),
                    "held: enrollment or ledger binding differs")
        for row in self.policy_log.records:
            fields = row.data
            require(row.kind == "policy_taint_observed" and row.attempt == 0
                    and len(fields) in (3, 4) and ID.fullmatch(fields[0])
                    and DIGEST.fullmatch(fields[2])
                    and (len(fields) == 3 or fields[3] == "supervisor")
                    and bool(fields[1]) and len(fields[1]) == len(set(fields[1]))
                    and all(role in SCRATCH_ROLES and type(number) is int and number > 0
                            for role, number in fields[1]), "held: invalid policy witness")
        require(len({row.data[0] for row in self.policy_log.records}) == len(self.policy_log.records),
                "held: duplicate policy witness")
        for digest, incident, origin in self.state.get("policy_receipts", []):
            require(any(row.digest == digest and row.data[0] == incident
                        and origin == ("owner_tool" if len(row.data) == 3 else "supervisor")
                        for row in self.policy_log.records), "held: projected_policy_witness_missing")

    def owner_dispositions(self):
        tuples = []
        line = self.state.get("enrollment")
        for enrolled, attempt, name, number, fs, taint, request, removal, incident, proof in self.state.get(
                "dispositions", ()):
            require(enrolled == (line[1] if line else "-") and name in SCRATCH
                    and type(attempt) is int and attempt >= 0 and type(number) is int and number > 0
                    and taint in ("yes", "no") and DIGEST.fullmatch(proof)
                    and (request == "-" or DIGEST.fullmatch(request))
                    and (removal == "mapping-unavailable" or DIGEST.fullmatch(removal))
                    and (incident == "-" or ID.fullmatch(incident)), "held: disposition scope differs")
            gen = next((item for item in self.state["volumes"][name] if item["number"] == number), None)
            require(gen and gen["step"] == "retired" and gen["fs"] == fs
                    and gen["tainted"] == (taint == "yes"), "held: disposition generation differs")
            require(attempt or (taint, request, removal) == ("yes", "-", "mapping-unavailable"),
                    "held: unbound disposition scope differs")
            tuples.append((attempt, "scratch:" + name, number, taint == "yes",
                           "" if request == "-" else request, removal, "" if incident == "-" else incident, proof))
        require(len({row[:3] for row in tuples}) == len(tuples), "held: duplicate owner disposition")
        return tuple(tuples)

    def back_check_owner_records(self, *, readiness=None):
        view = self.snapshot(physical=False, readiness=readiness)
        reason = model._loss_or_restore(view)
        require(reason is None, reason)
        by_digest = {row.digest: row for row in self.ledger.records}
        for slot in view.scratches:
            for completion in slot.completions:
                request = completion.request
                removal = by_digest.get(request.removal_digest)
                require(view.enrollment is not None and request.enrollment == view.enrollment.identity
                        and removal is not None and removal.kind == "scratch_paths_removed"
                        and removal.attempt == request.attempt
                        and removal.data[:2] == (request.role, request.generation)
                        and removal.data[4] == request.filesystem, "held: completion removal scope missing or differs")
        for attempt, role, number, _, request_digest, removal_digest, _, _ in view.owner_dispositions:
            fs = model._generation(model._slot(view, role), number).filesystem
            if request_digest:
                require(model._request(by_digest[request_digest]).filesystem == fs,
                        "held: disposition request filesystem differs")
            if attempt and removal_digest != "mapping-unavailable":
                require(by_digest[removal_digest].data[4] == fs, "held: disposition removal filesystem differs")
        for row in self.ledger.records:
            if row.kind == "retirement_ack":
                role, request_id, number, successor, boot = row.data
                slot = model._slot(view, role)
                require(successor > number and model._generation(slot, successor) is not None
                        and any((record.request.identity, record.request.generation, record.boot)
                                == (request_id, number, boot) and record.request.attempt == row.attempt
                                for record in slot.completions), "held: acknowledged owner completion missing")

    def disposition_proof(self, state, role, number, incident):
        # Positive every-copy/key provenance has no available real producer at
        # this exit. In particular a retired UUID or absent mapper is insufficient.
        return None

    def disposition(self, name, generation):
        require(name in SCRATCH and re.fullmatch(r"[1-9][0-9]{0,18}", generation),
                "held: invalid disposition generation")
        role, number = "scratch:" + name, int(generation)
        state = self.snapshot()
        history = model._history(state.ledger)
        is_bound = dict(model._bound(history)).get(role) == number
        action = model.Action.DISPOSE if is_bound else model.Action.RESOLVE_UNBOUND
        scope = {} if is_bound else {"generation": number}
        def evidence(current):
            incident = model._taint_incident(current, role, number)
            proof = self.disposition_proof(current, role, number, incident)
            require(isinstance(proof, str) and DIGEST.fullmatch(proof),
                    "current_proof_required: positive key and every-copy observation unavailable")
            return self.evidence(current, attestations=(
                model.Attestation(model.Check.DISPOSE, OWNER, proof, role, number, incident),))
        def plan(current, measured):
            return model.begin(current, action, measured, actor=OWNER, role=role, **scope)
        step = plan(state, evidence(state))
        self.point("plan-" + step.operation.value)
        after = self.validate(step, evidence=evidence, replan=plan)
        attempt, _, number, taint, request, removal, incident, proof = after.owner_dispositions[-1]
        item = model._generation(model._slot(after, role), number)
        self.state.setdefault("dispositions", []).append([
            state.enrollment.identity if state.enrollment else "-", attempt, name, number, item.filesystem,
            "yes" if taint else "no", request or "-", removal, incident or "-", proof])
        self.publish(step.operation.value)
        require(self.snapshot().owner_dispositions == after.owner_dispositions,
                "held: disposition readback differs")
        self.back_check_owner_records()
        self.point("observe-" + step.operation.value)

    def request_names(self):
        # An absent supervisor request directory can be established by the
        # anchored home walk. Unreadability and unsafe paths are held.
        if STUB:
            anchor, uid = self.root, os.geteuid()
        else:
            anchor, uid = Path(self.account[3]), self.owner
        try:
            with locks.trusted_directory(anchor, self.requests, uid) as parent:
                return set(os.listdir(parent))
        except FileNotFoundError:
            return set()

    def inner_gate(self, action):
        records = self.state["requests"]
        if action in ("setup", "open", "teardown", "authorize", "activate", "disposition"):
            if any(item["step"] in ("intent", "closed") for item in records.values()):
                raise ValueError("held: interrupted_close_requires_owner_reconciliation")
            if (records or any(row.kind == "retirement_request" for row in self.ledger.records)
                    or action != "teardown" and any(name.endswith(".tsv") for name in self.request_names())):
                raise ValueError("B-0d: retirement or close-dependent successor")
        if self.state.get("teardown_pending") or os.path.lexists(self.pub / "teardown.tsv"):
            raise ValueError("B-0d: resumed teardown")
        if action in ("setup", "teardown"):
            require(not self.state.get("enrollment") and not self.ledger.records,
                    "B-0d: enrolled setup or teardown")
        if self.state.get("teardown"):
            require(action == "teardown", "B-0d: resumed teardown")
        if action not in ("status", "restore", "teardown"):
            require(not self.state["restores"], "held: owner_restore_pending_provenance")

    def policy_failures(self):
        labels = {"swap": "active swap", "resume": "resume device", "hibernation": "hibernation",
                  "crash_kernel": "crash kernel", "core_pattern": "core pattern"}
        return [labels[name] for name, status in
                memory_policy.sample_memory_policy(self.root / "proc", self.sys).items()
                if status is not memory_policy.Status.OK]

    def preflight_boot(self, *, locked=False):
        failures = self.policy_failures()
        if failures:
            # A previously exposed prefix must follow the existing incident
            # route under O. A fresh refusal may not reach that route.
            prior = None
            try:
                if locked:
                    prior = locks.read_owner_file(self.acquisition, self.state_file, mode=0o600)
                else:
                    parent = trusted_dir(self.root, self.keys)
                    try:
                        prior = read_regular(self.state_file.name, os.geteuid(), 0o600, parent=parent)
                    finally:
                        os.close(parent)
            except FileNotFoundError:
                pass
            self.check_exposure(prior, failures)
        self.pin_formatter()
        return failures

    def check_exposure(self, prior, failures):
        if prior is None:
            self.refuse_policy(failures)
        state = json.loads(prior, object_pairs_hook=unique_object)
        # Project the same current/open-intent states that snapshot passes to
        # _policy_affected. An opening step records intent before the mount.
        active = (self.active(name, state=state) for name in SCRATCH)
        if not (self.ready.exists() or any(
            item is not None and item["step"] in ("current", "opening") for item in active
        )):
            self.refuse_policy(failures)

    def pin_formatter(self):
        # A fixture pin is never accepted as an installed formatter binding.
        require(STUB, "held: installed formatter and project scope binding absent")
        directory = self.root / "shims"
        binary, profile = directory / "mke2fs", directory / "mke2fs.conf"
        manifest = read_regular(directory / "formatter.json", os.geteuid(), 0o644)
        facts = json.loads(manifest, object_pairs_hook=unique_object)
        require(set(facts) == {"binary", "sha256", "config_sha256", "version"}
                and facts["binary"] == "/fixture/mke2fs"
                and facts["sha256"] == digest(binary.read_bytes())
                and facts["config_sha256"] == digest(read_regular(profile, os.geteuid(), 0o644))
                and facts["version"] == "fixture-e2fsprogs-1.46.5"
                and manifest == storage.encode(facts), "held: fixture formatter binding mismatch")
        require(getattr(self, "formatter", facts) == facts, "held: formatter binding changed")
        self.formatter = facts

    def policy(self, *, check_only=True, failures=None):
        require(not self.state.get("sampling"), "held: interrupted owner policy sample")
        require(not self.state.get("policy_sample"), "held: policy incident requires exact projection")
        require(not model._pending_supervisor_incident(self.snapshot(physical=False)),
                "held: supervisor_policy_incident_awaiting_owner_projection")
        if check_only:
            if failures is None:
                failures = self.policy_failures()
            if not failures:
                return
            if not self.ready.exists() and not model._policy_affected(self.snapshot(physical=False)):
                self.refuse_policy(failures)
        if self.ready.exists():
            state = self.snapshot()
            step = model.withdraw_policy_readiness(state, actor=OWNER)
            self.point("plan-" + step.operation.value)
            self.validate(step)
            self.withdraw("policy-withdraw")
            self.observed(step, self.snapshot())
        require(not self.ready.exists(), "held: readiness still visible before sampling")
        self.state["sampling"] = True
        self.publish("policy-sampling")
        if failures is None:
            failures = self.policy_failures()
        state = self.snapshot(physical=False)
        affected = model._policy_affected(state)
        if failures and affected:
            step = model.record_policy_incident(state, uuid.uuid4().hex, affected, actor=OWNER)
            self.point("plan-" + step.operation.value)
            after = self.validate(step, physical=False)
            self.state.pop("sampling")
            self.state["policy_sample"] = [after.policy_incident, [list(pair) for pair in after.policy_uncertain]]
            self.state["policy_guard"] = True
            self.publish("policy-incident")
            self.observed(step, self.snapshot(physical=False))
        else:
            self.state.pop("sampling")
            self.publish("policy-sampled")
        if failures:
            self.refuse_policy(failures)

    @staticmethod
    def refuse_policy(failures):
        raise ValueError("held: host memory policy violated or unknown (" + ", ".join(failures) + ")")

    def project_policy(self):
        require(not self.state.get("sampling"), "held: interrupted owner policy sample")
        state = self.snapshot(physical=False)
        if not self.state.get("policy_sample"):
            step = model.begin(state, model.Action.PROJECT_POLICY, self.evidence(state), actor=OWNER)
            witness = next(row for row in state.policy_log.records if row.digest == step.after.policy_projected[-1])
            require(witness.data[1] == model._policy_affected(state), "held: policy witness affected set differs")
            self.point("plan-" + step.operation.value)
            after = self.validate(step, physical=False)
            self.withdraw("policy-project-withdraw")
            self.state["policy_sample"] = [after.policy_incident, [list(ref) for ref in after.policy_uncertain]]
            self.state["policy_guard"] = True
            self.add_policy_receipt(witness)
            self.publish("policy-project")
            self.observed(step, self.snapshot(physical=False))
        while self.state.get("policy_sample"):
            state = self.snapshot(physical=False)
            decision = model.reconcile(state, self.evidence(state))
            step = decision.step
            require(step is not None and step.actor is OWNER, decision.reason)
            self.point("plan-" + step.operation.value)
            after = self.validate(step, physical=False)
            op = step.operation.value
            if op == "persist_generation_taint":
                before_slot = model._slot(state, step.role)
                for old, new in zip(before_slot.generations, model._slot(after, step.role).generations):
                    if not old.tainted and new.tainted:
                        gen = next(gen for gen in self.state["volumes"][step.role.split(":")[1]]
                                   if gen["number"] == new.number)
                        gen["tainted"] = True
            elif op == "clear_policy_guard":
                witness = next(row for row in state.policy_log.records if row.data[0] == state.policy_incident)
                self.add_policy_receipt(witness)
                self.state["policy_guard"] = False
            elif op == "finish_policy_invalidation":
                del self.state["policy_sample"]
            else:
                raise ValueError("held: unexpected policy operation")
            self.publish(op)
            self.observed(step, self.snapshot(physical=False))

    def add_policy_receipt(self, witness):
        receipts = self.state.setdefault("policy_receipts", [])
        origin = "owner_tool" if len(witness.data) == 3 else "supervisor"
        receipt = [witness.digest, witness.data[0], origin]
        if receipt not in receipts:
            receipts.append(receipt)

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

    def active(self, name, *, state=None):
        records = (self.state if state is None else state)["volumes"][name]
        return records[-1] if records and records[-1]["step"] != "retired" else None

    def reserve_instance(self):
        generation = {"number": 1, "fs": str(uuid.uuid4()), "luks": str(uuid.uuid4()),
                      "step": "reserved", "at": utc(), "tainted": False, "boot": self.boot}
        self.state["volumes"]["instance"].append(generation)
        self.save("reserve-instance")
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
                    self.policy()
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
                self.policy()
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

    def mount_id(self, fd):
        if STUB:
            return owner_stub.mount_id(self.root, fd)
        try:
            return self.host._mount_id(fd, self.host.HostPaths(proc=self.root / "proc"))
        except self.host.HostUnknown as error:
            raise ValueError("scratch_scope_unproved") from error

    def scratch_slot(self, target, stack):
        host = self.host
        mounts = self.root / "proc/self/mountinfo"
        parent = os.open(self.root if STUB else "/", DIR_FLAGS)
        stack.callback(os.close, parent)
        chain = []
        for name in target.relative_to(self.root).parts:
            before = os.fstat(parent)
            require(before.st_uid == os.geteuid() and not before.st_mode & 0o022,
                    "held: untrusted directory in owner path")
            child = os.open(name, DIR_FLAGS, dir_fd=parent)
            stack.callback(os.close, child)
            chain.append((parent, name, child))
            parent = child
        reason = "scratch_slot_second_view: prepare a private mount containing the scratch slots"
        try:
            mount_id = self.mount_id(parent)
            row = host._mounts(mounts, mount_id, None, None)[mount_id]
            require(not row.shared, reason)
        except (OSError, KeyError, ValueError, host.HostUnknown) as error:
            raise ValueError(reason) from error
        for ancestor, name, child in chain:
            try:
                swapped = name.swapcase()
                if swapped == name:
                    # Linux x86-64 FS_IOC_GETFLAGS, ext4 returns a native u32.
                    attrs = bytearray(8)
                    if not STUB:
                        fcntl.ioctl(ancestor, 0x80086601, attrs)
                    require(not struct.unpack_from("=I", attrs)[0] & 0x40000000,
                            "scratch_slot_second_name")
                else:
                    try:
                        other = os.stat(swapped, dir_fd=ancestor)
                    except FileNotFoundError:
                        pass
                    else:
                        require(not os.path.samestat(other, os.fstat(child)), "scratch_slot_second_name")
                if not STUB:
                    ancestor_id = self.mount_id(ancestor)
                    row = host._mounts(mounts, ancestor_id, None, None)[ancestor_id]
                    require(row.filesystem == "ext4" and name.isascii(), "scratch_slot_second_name")
            except (OSError, KeyError, ValueError, host.HostUnknown) as error:
                raise ValueError("scratch_slot_second_name") from error
        require(not os.listdir(parent), f"nonempty mount slot: {target.name}; stop the service before emptying it")

    def dev_number(self, path):
        if STUB:
            return path.read_text().strip()
        info = path.stat()
        require(stat.S_ISBLK(info.st_mode), "mapper source is not a block device")
        return f"{os.major(info.st_rdev)}:{os.minor(info.st_rdev)}"

    def mapped(self, name, generation, *, allow_removed_backing=False):
        try:
            self.backing_stat(name)
            backed = True
        except FileNotFoundError:
            if not allow_removed_backing:
                raise
            backed = False
        path = self.mapper(name)
        require((self.sys / "block").is_dir() and self.dev.is_dir(),
                "held: mapper namespace unavailable")
        # A missing devnode is not absence if the kernel still lists the name.
        matches = [dm for dm in (self.sys / "block").iterdir()
                   if dm.name.startswith("dm-") and (dm / "dm/name").read_text().strip() == "upms-" + name]
        try:
            path.lstat()
            node_present = True
        except FileNotFoundError:
            node_present = False
        if not matches and not node_present:
            self.mount_state(name)
            return None
        require(backed, f"held: missing backing for mapper: {name}")
        require(len(matches) == 1 and node_present and generation is not None, f"unidentified mapping: {name}")
        dm = matches[0].resolve(strict=True)
        require(dm.is_relative_to(self.sys.resolve(strict=True)), f"mapper escapes sysfs: {name}")
        device = self.dev_number(path)
        require((self.sys / "dev/block" / device).resolve(strict=True) == dm
                and (dm / "dev").read_text().strip() == device, f"wrong mapper device: {name}")
        luks = generation["luks"]
        prefix = "CRYPT-LUKS2-" + luks.replace("-", "") if name == "instance" else "CRYPT-PLAIN"
        require((dm / "dm/uuid").read_text().strip() == prefix + "-upms-" + name, f"wrong mapper UUID: {name}")
        slaves = list((dm / "slaves").iterdir())
        require(len(slaves) == 1, f"wrong slave count: {name}")
        loop = slaves[0].resolve(strict=True)
        require(loop.is_relative_to(self.sys.resolve(strict=True)), f"slave escapes sysfs: {name}")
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

    def check_mount_slot(self, name, held):
        target = self.mounts / name
        directory(target, 0o755)
        if name in SCRATCH:
            self.scratch_slot(target, held)
        else:
            require(not any(target.iterdir()), f"nonempty mount slot: {name}")

    def make_mapping(self, name, generation, *, format_fs):
        self.policy()
        path = self.mapper(name)
        require(self.mapped(name, generation) is None, "held: device appeared before open")
        if name == "instance":
            options = ["--type", "luks2", "--key-file", self.key]
        else:
            random_path = self.root / "dev/urandom"
            options = ["--type", "plain", "--cipher", "aes-xts-plain64", "--key-size", "512",
                       "--key-file", random_path, "--keyfile-size", "64"]
        self.cmd("cryptsetup", "open", *options, self.backing(name), "upms-" + name)
        self.point("mapped-" + name)
        device = self.mapped(name, generation)
        require(device is not None and not self.mount_state(name, device), "unverified new mapping")
        self.verify_mapping_geometry(name)
        fs = self.probe_fs(name)
        if format_fs and fs is None:
            failures = self.policy_failures()
            if failures:
                self.refuse_policy(failures)
            self.pin_formatter()
            self.cmd("mke2fs", *storage.format_args(name, generation["fs"], path))
            self.sync_file(path)
            self.point("formatted-" + name)
        require(self.probe_fs(name) == generation["fs"], f"wrong filesystem UUID: {name}")
        self.qualify_fs(name, generation)
        if format_fs:
            self.cmd("e2fsck", "-fn", path)
        target = self.mounts / name
        with ExitStack() as held:
            self.check_mount_slot(name, held)
            if not generation.get("mount_intent"):
                generation["mount_intent"] = True
                self.save("mount-intent-" + name)
            self.cmd("mount", "-o", "nodev,nosuid,prjquota", path, target)
            if name in SCRATCH:
                require(self.mount_state(name, device), f"held: new scratch mount absent: {name}")
        if format_fs and name in SCRATCH:
            mounted_fd = os.open(target, DIR_FLAGS)
            try:
                lost = os.open("lost+found", DIR_FLAGS, dir_fd=mounted_fd)
                try:
                    require(not os.listdir(lost), f"held: nonempty formatter lost+found: {name}")
                    own_formatter_directory(lost, self.owner, self.group)
                    os.fchmod(lost, 0o700)
                    os.fsync(lost)
                finally:
                    os.close(lost)
            finally:
                os.close(mounted_fd)
        os.chown(target, self.owner, self.group)
        target.chmod(0o700)
        self.sync_file(target)
        self.point("mounted-" + name)

    def verify_mapping_geometry(self, name):
        _, raw = self.cmd("cryptsetup", "status", "upms-" + name)
        bound = storage.mapping(name)
        fields = {}
        for line in raw.splitlines()[1:]:
            field, separator, value = line.strip().partition(":")
            if separator and field in {"type", "sector size", "offset", "size"}:
                require(field not in fields, "held: ambiguous mapping geometry")
                fields[field] = value.strip()
        require(fields == {"type": bound["kind"].upper(), "sector size": str(bound["sector_size"]),
                           "offset": str(bound["offset"] // 512) + " sectors",
                           "size": str(bound["length"] // 512) + " sectors"},
                "held: mapping kind, offset, sector size or length differs")

    def qualify_fs(self, name, generation, *, mounted=False):
        _, raw = self.cmd("dumpe2fs", "-h", self.mapper(name))
        headers = [line.partition(":") for line in raw.splitlines()]

        def value(field):
            matches = [text.strip() for key, _, text in headers if key == field]
            require(len(matches) == 1, "held: ambiguous ext4 field " + field)
            return matches[0]

        require(value("Filesystem UUID") == generation["fs"], f"ext4 feature measurement UUID differs: {name}")
        features = value("Filesystem features").split()
        if mounted and "needs_recovery" in features:
            features.remove("needs_recovery")
        require("metadata_csum" in features, f"ext4 metadata_csum is absent: {name}")
        require(sorted(features) == list(storage.FEATURES), f"held: ext4 feature binding differs: {name}")
        blocks, inodes = int(value("Block count")), int(value("Inode count"))
        require(blocks == storage.mapping(name)["length"] // storage.BLOCK_SIZE
                and inodes > 0 and value("Block size") == str(storage.BLOCK_SIZE)
                and value("Inode size") == str(storage.INODE_SIZE) and value("Reserved block count") == "0"
                and value("Total journal blocks") == str(storage.JOURNAL_BYTES // storage.BLOCK_SIZE)
                and int(value("Project quota inode")) > 0, f"held: ext4 superblock geometry differs: {name}")
        return [blocks, inodes, storage.JOURNAL_BYTES]

    def measure_storage(self, name, generation, *, fresh=False, verify_limits=False):
        device = self.mapped(name, generation)
        require(device is not None and self.mount_state(name, device), "held: storage mount absent")
        self.verify_mapping_geometry(name)
        superblock = self.qualify_fs(name, generation, mounted=True)
        fd = os.open(self.mounts / name, DIR_FLAGS)
        try:
            # STUB mapper files are regular files. Keep their geometry in the
            # kernel double and still use held directories for inode evidence.
            info = os.fstat(fd)
            require(STUB or f"{os.major(info.st_dev)}:{os.minor(info.st_dev)}" == device,
                    "held: storage mount descriptor differs")
            if STUB:
                kernel = quota_stub.Kernel(fd)
                quota = project_quota.ProjectQuota(fd, ioctl=kernel.ioctl, control=kernel.control)
                measured = json.loads(os.getxattr(fd, "user.stub_geometry"))
            else:
                quota = project_quota.ProjectQuota(fd)
                counts = os.fstatvfs(fd)
                measured = [counts.f_blocks, counts.f_files, counts.f_frsize]
            quota.check_mount()
            storage.validate_geometry(name, measured)
            require(measured[1] == superblock[1], "held: mounted and formatted inode counts differ")
            saved = generation.get("storage")
            require(fresh == (saved is None), "held: missing or unexpected generation storage evidence")
            projects = {}
            if name == "instance":
                for role, (project, mib, inodes) in storage.INSTANCE_PROJECTS.items():
                    role_error = f"held: unaccounted setup role content or identity: {role}"
                    try:
                        child = os.open(role, DIR_FLAGS, dir_fd=fd)
                    except OSError:
                        raise ValueError(role_error) from None
                    try:
                        if not fresh:
                            require(os.fstat(child).st_ino == saved["projects"][role]["inode"], role_error)
                        if fresh:
                            failures = self.policy_failures()
                            if failures:
                                self.refuse_policy(failures)
                        if fresh or verify_limits:
                            projects[role] = quota.apply(child, project, mib * 256, inodes,
                                                         fresh=fresh, stage=role == "stage")
                        else:
                            quota.check_tag(child, project)
                            projects[role] = saved["projects"][role]
                    finally:
                        os.close(child)
            elif not fresh:
                projects = self.private_scopes(name, generation, device)
            evidence = {"name": name, "generation": generation["number"], "filesystem": generation["fs"],
                        "mapping": storage.mapping(name), "formatter": self.formatter, "geometry": measured,
                        "format_argv": list(storage.format_args(name, generation["fs"], "/dev/mapper/upms-" + name)),
                        "superblock": superblock, "projects": projects, "root_inode": info.st_ino}
            if not fresh:
                require(all(evidence[field] == saved[field] for field in evidence if field != "projects"),
                        "held: mounted generation geometry or formatter differs")
            return evidence
        finally:
            os.close(fd)

    def private_scopes(self, name, generation, device):
        require(generation is not None and generation.get("mount_intent")
                and generation.get("scope_binding") == [self.boot, generation["number"], generation["fs"], device]
                and "storage" in generation, "scratch_scope_unproved")
        row = generation["storage"]
        require((row.get("name"), row.get("generation"), row.get("filesystem"))
                == (name, generation["number"], generation["fs"]), "scratch_scope_unproved")
        try:
            storage.validate_projects(name, row.get("projects"), account=(self.owner, self.group))
        except ValueError as error:
            raise ValueError("scratch_scope_unproved") from error
        return row["projects"]

    def scratch_quota(self, fd):
        if STUB:
            kernel = quota_stub.Kernel(fd)
            return project_quota.ProjectQuota(fd, ioctl=kernel.ioctl, control=kernel.control)
        return project_quota.ProjectQuota(fd)

    def scope_inode_generation(self, fd):
        if STUB:
            return int(quota_stub.read(fd, "user.stub_inode_generation", b"0"))
        return directory_generation(fd)

    def sync_scratch(self, fd):
        if STUB:
            os.fsync(fd)
        else:
            project_quota.syncfs(fd)

    def provision_scratch(self, name, generation):
        root = self.dir_pins[self.mounts / name]
        device = self.mapped(name, generation)
        evidence = self.measure_storage(name, generation, fresh=True)
        require(evidence["root_inode"] == os.fstat(root).st_ino, "scratch_scope_unproved")
        quota = self.scratch_quota(root)
        quota.check_scratch_mount()
        require(set(os.listdir(root)) == {"lost+found"}, "scratch_scope_unproved")
        root_blocks = os.fstat(root).st_blocks
        pins = {}

        def policy():
            self.acquisition.check()
            failures = self.policy_failures()
            if failures:
                self.policy(failures=failures)

        with ExitStack() as held:
            for scope in scratch.SCOPES[name]:
                def cut(label):
                    self.point(f"scratch-{name}-{scope.name}-{label}")

                cut("before-mkdir")
                self.acquisition.check()
                os.mkdir(scope.name, 0o700, dir_fd=root)
                cut("after-mkdir")
                fd = os.open(scope.name, DIR_FLAGS, dir_fd=root)
                held.callback(os.close, fd)
                cut("before-chown")
                self.acquisition.check()
                os.fchown(fd, self.owner, self.group)
                cut("after-chown")
                charge = quota.apply(fd, scope.project, scope.hard_kib // 4, scope.hard_inodes, fresh=True,
                                     before_effect=policy, point=cut)
                pins[scope] = fd, charge["used_bytes"]
            for scope, (fd, _) in pins.items():
                self.point(f"scratch-{name}-{scope.name}-before-fsync")
                os.fsync(fd)
                self.point(f"scratch-{name}-{scope.name}-after-fsync")
            self.point(f"scratch-{name}-before-root-fsync")
            os.fsync(root)
            self.point(f"scratch-{name}-after-root-fsync")
            self.point(f"scratch-{name}-before-quota-sync")
            quota.sync_quota()
            self.point(f"scratch-{name}-after-quota-sync")
            self.point(f"scratch-{name}-before-syncfs")
            self.sync_scratch(root)
            self.point(f"scratch-{name}-after-syncfs")
            quota.check_scratch_mount()
            # Any growth stays in project 0. The later mount-root statvfs
            # sample includes it in physical occupancy.
            root_growth = (os.fstat(root).st_blocks - root_blocks) * 512
            require(0 <= root_growth <= evidence["geometry"][0] * evidence["geometry"][2],
                    "scratch_scope_unproved")
            projects = evidence["projects"]
            for scope, (fd, charged_bytes) in pins.items():
                info = os.fstat(fd)
                require(info.st_blocks * 512 == charged_bytes, "scratch_scope_unproved")
                row = {"id": scope.project, "hard_kib": scope.hard_kib, "hard_inodes": scope.hard_inodes,
                       "root_bytes": charged_bytes, "root_inodes": 1, "inode": info.st_ino,
                       "inode_generation": self.scope_inode_generation(fd),
                       "uid": info.st_uid, "gid": info.st_gid, "mode": stat.S_IMODE(info.st_mode)}
                opened = quota.open_scope(scope.name, row, mount_id=self.mount_id,
                                          inode_generation=self.scope_inode_generation)
                os.close(opened)
                self.check_empty_scope(quota, fd, row, evidence["geometry"], privileged=True)
                self.point(f"scratch-{name}-{scope.name}-durable-readback")
                projects[scope.name] = row
            storage.validate_projects(name, projects, account=(self.owner, self.group))
            generation["storage"] = evidence
            generation["scope_binding"] = [self.boot, generation["number"], generation["fs"], device]
            self.save("scratch-rows-" + name)

    def check_empty_scope(self, quota, fd, row, physical, *, privileged):
        require(not os.listdir(fd), "scratch_scope_unproved")
        if privileged:
            value = quota.check_limits(row["id"], (row["hard_kib"], 0, row["hard_inodes"], 0))
            usage = value.used_bytes, value.used_inodes
        else:
            usage = self.scratch_view(quota.mount_fd, fd, row, physical)
        require(usage == (row["root_bytes"], 1), "scratch_scope_unproved")

    def scratch_view(self, root, fd, row, physical):
        counts = quota_stub.Kernel(root).project_view(fd) if STUB else os.fstatvfs(fd)
        return project_quota.scope_view(counts, physical, row)

    def scratch_root(self, name, generation):
        device = self.mapped(name, generation)
        require(device is not None and self.mount_state(name, device)
                and self.probe_fs(name) == generation["fs"], "scratch_scope_unproved")
        self.observe_directory(name, generation, device)
        fd = self.dir_pins[self.mounts / name]
        rows = self.private_scopes(name, generation, device)
        require(os.fstat(fd).st_ino == generation["storage"]["root_inode"], "scratch_scope_unproved")
        quota = self.scratch_quota(fd)
        quota.check_scratch_mount()
        if STUB:
            physical = json.loads(os.getxattr(fd, "user.stub_geometry"))
        else:
            require(self.scratch_uuid(fd) == generation["fs"], "scratch_scope_unproved")
            info = os.fstatvfs(fd)
            physical = [info.f_blocks, info.f_files, info.f_frsize]
        require(physical == generation["storage"]["geometry"], "held: mounted generation geometry or formatter differs")
        return quota, rows, physical

    def scratch_uuid(self, fd):
        load_b0d_lock(self.root)
        self.host = owner_extension(self.root, "gateb_host", HOST_SHA256)
        try:
            return self.host._ext4_uuid(fd)
        except self.host.HostUnknown as error:
            raise ValueError("scratch_scope_unproved") from error

    def check_scratch_root_names(self, root, rows, reason, *, adopting=False):
        required = {"lost+found", *rows}
        names = set(os.listdir(root))
        nonces = names - required
        require(required <= names, reason)
        require(not nonces or adopting and nonces <= {".upms-nonce", ".upms-nonce.tmp"}, reason)
        lost = os.open("lost+found", DIR_FLAGS, dir_fd=root)
        try:
            require(self.mount_id(lost) == self.mount_id(root) and not os.listdir(lost), reason)
        finally:
            os.close(lost)
        for name in nonces:
            info = os.stat(name, dir_fd=root, follow_symlinks=False)
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, reason)
            # An interrupted write can leave a partial temporary.
            if name == ".upms-nonce":
                require(info.st_size == 32, reason)
            else:
                require(info.st_size <= 32, reason)

    def open_scratch_scopes(self, quota, name, rows, held):
        for scope in scratch.SCOPES[name]:
            row = rows[scope.name]
            fd = quota.open_scope(scope.name, row, mount_id=self.mount_id,
                                  inode_generation=self.scope_inode_generation)
            held.callback(os.close, fd)
            yield scope, fd, row

    def replay_scratch(self):
        try:
            for name in SCRATCH:
                quota, rows, physical = self.scratch_root(name, self.active(name))
                self.check_scratch_root_names(quota.mount_fd, rows, "scratch_scope_unproved")
                with ExitStack() as held:
                    for _, fd, row in self.open_scratch_scopes(quota, name, rows, held):
                        self.check_empty_scope(quota, fd, row, physical, privileged=True)
        except (OSError, ValueError) as error:
            raise ValueError("scratch_scope_unproved") from error

    def storage_bytes(self, boot, items):
        return storage.encode({"version": storage.VERSION, "boot": boot, "fixture": STUB,
                               "generations": [item["storage"] for item in items]})

    def current_storage(self):
        return self.storage_bytes(self.boot, [self.active(name) for name in NAMES])

    def read_storage_record(self):
        return self.read_optional(self.storage_record, limit=storage.RECORD_MAX_BYTES)

    def classify_storage_predecessor(self, record):
        reason = "held: generation storage predecessor unproved"
        try:
            raw = self.read_storage_record()
            if raw is None or raw == record:
                return
            boot = canonical_uuid(json.loads(raw)["boot"])
            require(boot != self.boot, reason)
            predecessors = [self.active("instance")]
            for name in SCRATCH:
                matches = [item for item in self.state["volumes"][name]
                           if item["boot"] == boot and item.get("metadata_csum") and "storage" in item]
                require(len(matches) == 1, reason)
                predecessors.extend(matches)
            require(raw == self.storage_bytes(boot, predecessors), reason)
            storage.load_record(raw, boot, [(name, item["number"], item["fs"])
                                           for name, item in zip(NAMES, predecessors)],
                                fixture=STUB, account=(self.owner, self.group))
        except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError) as error:
            raise ValueError(reason) from error

    def close_generation(self, name, generation, label):
        device = self.mapped(name, generation)
        if device is None:
            return False
        mounted = self.mount_state(name, device)
        observed = self.probe_fs(name)
        require(observed == generation["fs"] or (
            observed is None and not mounted and generation["step"] == "opening"
            and generation.get("boot") == self.boot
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

    def mapping_observation(self, name, generation):
        """Verify physical absence as well as the positive usable mapping."""
        try:
            device = self.mapped(name, generation)
            if device is None:
                return "absent", None
            if not self.mount_state(name, device) or self.probe_fs(name) != generation["fs"]:
                return "incomplete", None
            self.qualify_fs(name, generation, mounted=True)
            return "usable", self.observe_directory(name, generation, device)
        except (OSError, ValueError, KeyError):
            return "ambiguous", None

    def observe_directory(self, name, generation, device, *, role=None, beneath=None):
        target = self.mounts / name
        if beneath:
            target /= beneath
        try:
            fd = os.open(target, DIR_FLAGS)
        except OSError:
            if beneath is None:
                raise
            raise ValueError(f"held: unaccounted setup role content or identity: {beneath}") from None
        try:
            info = os.fstat(fd)
            if not STUB:
                require(f"{os.major(info.st_dev)}:{os.minor(info.st_dev)}" == device,
                        "held: mount descriptor device differs")
            before = self.dir_pins.get(target)
            if before is not None:
                require(identity(info) == identity(os.fstat(before)), "held: pinned directory changed")
            else:
                self.dir_pins[target] = os.dup(fd)
            protection = "luks2" if name == "instance" else "plain-ephemeral"
            protection_id = generation["luks"] if name == "instance" else generation["fs"]
            fs = generation["fs"]
            # These boot/enrollment observations carry no capture-continuity claim.
            witness = locks.directory_object_id(fs, protection, protection_id, info.st_ino, -1, "")
            return model.Directory(role or ("scratch:" + name), witness, info.st_ino, fs, protection,
                                   protection_identity=protection_id)
        finally:
            os.close(fd)

    def scratch_devices(self):
        devices = {}
        for name in SCRATCH:
            if name in self.state["backings"]:
                device = self.mapped(name, self.active(name), allow_removed_backing=self.state.get("teardown", False))
                if device is not None:
                    devices[name] = device
        return devices

    @property
    def uid(self):
        return self.owner

    def bind_scratch(self):
        load_b0d_lock(self.root)
        self.proc = owner_extension(self.root, "gateb_proc", PROC_SHA256)
        self.host = owner_extension(self.root, "gateb_host", HOST_SHA256)
        self.launch = owner_extension(self.root, "gateb_b0d_launch", B0D_LAUNCH_SHA256)
        self.close = owner_extension(self.root, "gateb_b0d_close", B0D_CLOSE_SHA256)

    def legacy_last_use(self):
        reason = "scratch_last_use_unproved"
        try:
            acquire = self.acquisition
            acquire.check()
            require((acquire.protocol, acquire.actor, acquire.mode)
                    == (locks.PROTOCOL, "O", "exclusive"), reason)
        except (OSError, ValueError) as error:
            raise ValueError(reason) from error
        # An installed permit must bind the delegated cgroup work parent.
        require(STUB, "scratch_work_parent_unbound")
        try:
            with locks.trusted_directory(self.root, self.root, os.geteuid()) as base, ExitStack() as held:
                try:
                    os.stat("upms-alloc", dir_fd=base, follow_symlinks=False)
                except FileNotFoundError:
                    pass
                else:
                    parent = self.launch.Parent(self)
                    held.callback(parent.close)
                    self.launch.empty_parent(parent)
                devices = self.scratch_devices()
                pins = []
                for name, device in devices.items():
                    if self.mount_state(name, device):
                        self.observe_directory(name, self.active(name), device)
                        pins.append(self.dir_pins[self.mounts / name])
                refs = self.scratch_references(self, devices, match_root=True)(tuple(pins))
                allowed = {self.proc.Reference(os.getpid(), "fd", fd) for fd in pins}
                require(all(ref in allowed for ref in refs), reason)
        except (OSError, ValueError) as error:
            raise ValueError(reason) from error

    def scratch_references(self, scope, devices, *, match_root=False):
        numbers = {os.makedev(*map(int, value.split(":"))) for value in devices.values()}
        if STUB:
            return owner_stub.references(self.proc.ProcView, scope, self.owner, numbers, match_root)
        return self.proc.ProcView(scope, service_uid=self.owner, devices=numbers,
                                  match_root=match_root).references

    def sealed_last_use(self):
        scope = self.acquisition.fixture
        devices = self.scratch_devices()
        pins = tuple(self.enrollment_pins.values())
        parent = self.launch.Parent(scope)
        try:
            self.close.last_use(scope, self.acquisition, self.use_locks, parent, pins,
                                self.scratch_references(scope, devices))
        finally:
            parent.close()

    def boot_observations(self):
        observations = {}
        for name in NAMES:
            item = self.active(name)
            physical, directory = self.mapping_observation(name, item)
            reopening = (name == "instance" and item and item["step"] == "current"
                         and item.get("reopen_boot") == self.boot and self.state["boot"] == self.boot)
            if reopening and physical == "usable":
                self.check_key()
                info = os.fstat(self.dir_pins[self.mounts / name])
                require((info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)) == (self.owner, self.group, 0o700),
                        "unpublished_mapping_unverified")
                try:
                    roots = self.persistent(item, (physical, directory))
                except (OSError, ValueError):
                    raise ValueError("unpublished_mapping_unverified") from None
                require({root.role: root.inode for root in roots} == self.state.get("setup_roles"),
                        "held: reopened instance role identity differs")
            earlier = item is not None and item["boot"] != self.boot and not reopening
            if earlier and physical != "absent":
                raise ValueError("earlier_boot_mapping_present_or_ambiguous")
            if physical in ("incomplete", "ambiguous"):
                raise ValueError("unpublished_mapping_unverified")
            if item and item["step"] == "current" and name in SCRATCH and not earlier:
                require(physical == "usable", "held: current scratch mapper absent in this boot")
            if item and item["step"] == "reserved":
                require(physical == "absent", "unpublished_mapping_unverified")
            observations[name] = physical, directory
        return observations

    def persistent(self, instance, observed):
        if not instance or observed[0] != "usable":
            return ()
        device = self.mapped("instance", instance)
        return tuple(self.observe_directory("instance", instance, device, role=role, beneath=role)
                     for role in model.PERSISTENT_ROLES)

    def snapshot(self, *, physical=True, readiness=None):
        self.acquisition.check()
        require(canonical_uuid((self.root / "proc/sys/kernel/random/boot_id").read_text().strip()) == self.boot,
                "held: kernel boot identity changed")
        self.read_config()
        if self.state_file.exists() and not self.state.get("teardown"):
            require(locks.read_owner_file(self.acquisition, self.state_file, mode=0o600)
                    == canonical(self.state) + b"\n", "held: owner state changed after observation")
            self.check_public()
        self.check_history()
        obs = self.boot_observations() if physical else {}
        persistent = self.persistent(self.active("instance"), obs["instance"]) if obs else ()
        slots = []
        for name in SCRATCH:
            role = "scratch:" + name
            generation = self.active(name)
            current = opening = None
            intent = interrupted = False
            if generation:
                number = generation["number"]
                if generation["step"] == "current":
                    current = number
                else:
                    opening = number, generation["boot"]
                    intent = generation["step"] == "opening"
                    interrupted = (intent and name not in self.fresh_intents
                                   and obs.get(name, ("unknown",))[0] == "absent")
            directory = obs[name][1] if obs else None
            records = tuple(model.Generation(item["number"], item.get("reason", ""),
                                             "" if item.get("request", "-") == "-" else item["request"],
                                             item["tainted"], item["fs"])
                            for item in self.state["volumes"][name])
            completions, close_intents = [], []
            for saved in self.state["requests"].values():
                identity_value, enrolled, attempt, target, ordinal, fs, removal = saved["fields"]
                if target != name:
                    continue
                require(ID.fullmatch(identity_value) and ID.fullmatch(enrolled)
                        and re.fullmatch(r"[1-9][0-9]{0,18}", attempt)
                        and re.fullmatch(r"[1-9][0-9]{0,18}", ordinal) and DIGEST.fullmatch(removal),
                        "held: invalid close record")
                request = model.Request(identity_value, enrolled, int(attempt), role, int(ordinal),
                                        canonical_uuid(fs), removal)
                close_intents.append((request.generation, request.identity))
                if saved["step"] in ("completed", "reported"):
                    completions.append(model.Completion(request, canonical_uuid(saved["boot"])))
                records = tuple(replace(item, close_request=request.identity)
                                if item.number == request.generation else item for item in records)
            slots.append(model.Scratch(role, records, current, generation["number"] if directory else None,
                                       directory, self.state["generation_serials"][name], opening, intent,
                                       interrupted, completions=tuple(completions), close_intents=tuple(close_intents)))
        marker = self.observe_readiness() if readiness is None else readiness
        incident, refs = self.state.get("policy_sample", ("", ()))
        line = self.state.get("enrollment")
        return model.State(
            self.instance, self.ledger_path, model.RestoreRule.VIA_TOOL,
            model.Enrollment(*line) if line else None, self.ledger, model.Container(directories=persistent),
            tuple(slots), SCRATCH_ROLES, self.boot, marker.projection,
            self.state["phase"] != "ready" or self.state["boot"] != self.boot,
            restore_events=tuple(str(row[0]) for row in self.state["restores"]),
            restore_serial=self.state["restore_serial"], policy_uncertain=tuple(tuple(ref) for ref in refs),
            policy_guard=self.state.get("policy_guard", False), policy_incident=incident,
            owner_dispositions=self.owner_dispositions(),
            policy_log=self.policy_log, policy_projected=tuple(row[0] for row in self.state.get("policy_receipts", [])),
            resume_interrupted_nonce_registration=True,
        )

    def evidence(self, state, **kwargs):
        return model.Evidence(state, lifecycle_lock=model.LockMode.EXCLUSIVE,
                              lifecycle_session=self.acquisition.identity, **{"attestations": (), **kwargs})

    def boot_evidence(self, state, filesystems):
        self.policy()
        proof = hashlib.sha256(canonical([self.boot, self.state["store_identity"], "boot"])).hexdigest()
        return self.evidence(state, attestations=(model.Attestation(model.Check.OWNER_CLOSE, OWNER, proof),),
                             filesystem_ids=filesystems, policy_sample_clean=True)

    def validate(self, step, *, physical=True, evidence=None, replan=None):
        self.check_owner_plan(step)
        fresh = self.snapshot(physical=physical)
        ev = self.evidence(fresh) if evidence is None else evidence(fresh)
        after = model.apply(fresh, step, actor=OWNER, evidence=ev)
        if replan is not None:
            # apply rechecks recorded proof identities. A fresh proof still
            # has to authorize this same step on the fresh observation.
            require(replan(fresh, ev) == step, "held: owner inputs changed after plan")
        self.point("validate-" + step.operation.value)
        return after

    def check_owner_plan(self, step):
        require(step.actor is OWNER and self.acquisition.actor == "O", "held: wrong owner actor")
        require(self.plan_session == self.acquisition.identity, "held: owner acquisition changed")
        self.acquisition.check()

    def observed(self, step, fresh):
        self.acquisition.check()
        # Compare the durable effect's projection at the actual store boundary.
        op = step.operation.value
        want = step.after
        if op == "publish_readiness":
            require(fresh.readiness == want.readiness and not fresh.booting, "readiness readback differs")
        elif op in {"authorize_first_enrollment", "activate_enrollment"}:
            require(fresh.enrollment == want.enrollment, "enrollment readback differs")
        elif op == "record_owner_restore":
            require((fresh.restore_events, fresh.restore_serial) == (want.restore_events, want.restore_serial)
                    and fresh.readiness is None, "restore readback differs")
        elif op in {"project_supervisor_policy_incident", "persist_generation_taint", "clear_policy_guard",
                    "finish_policy_invalidation", "record_policy_incident", "withdraw_policy_readiness"}:
            require((fresh.readiness, fresh.policy_uncertain, fresh.policy_guard, fresh.policy_projected)
                    == (want.readiness, want.policy_uncertain, want.policy_guard, want.policy_projected),
                    "policy readback differs")
            require(tuple(slot.generations for slot in fresh.scratches)
                    == tuple(slot.generations for slot in want.scratches), "taint readback differs")
        elif step.role and op != "open_mapping":
            old = model._slot(want, step.role)
            new = model._slot(fresh, step.role)
            require((new.generations, new.generation_serial, new.current, new.opening, new.open_intent)
                    == (old.generations, old.generation_serial, old.current, old.opening, old.open_intent),
                    "generation readback differs")
        self.point("observe-" + op)

    def begin_boot(self, setup):
        self.policy()
        # Classify every allocation before withdrawing anything or reserving a
        # successor. The earlier-boot and close gates precede this function.
        observed = self.boot_observations()
        if self.state["boot"] != self.boot:
            # The installed profile uses a boot-local R/run. A surviving
            # earlier-boot marker is unproved and policy() has already held.
            self.state.update(boot=self.boot, phase="booting")
            self.publish("boot-intent")
        instance = self.active("instance")
        if not instance:
            require(setup and observed["instance"][0] == "absent", "instance provisioning is absent")
            instance = self.reserve_instance()
        if observed["instance"][0] == "absent":
            with ExitStack() as held:
                self.check_mount_slot("instance", held)
            new = instance["step"] != "current"
            self.instance_header(instance)
            if new:
                instance.update(step="opening", boot=self.boot)
                self.save("instance-open-intent")
            else:
                instance["reopen_boot"] = self.boot
                self.save("instance-reopen-intent")
            self.make_mapping("instance", instance, format_fs=new)
        elif instance.get("reopen_boot") == self.boot:
            self.sync_file(self.mounts / "instance")
            self.boot_observations()
        if instance["step"] != "current":
            roots = {}
            generations = {}
            for role in model.PERSISTENT_ROLES:
                target = self.mounts / "instance" / role
                directory(target, 0o700)
                os.chown(target, self.owner, self.group)
            instance["storage"] = self.measure_storage("instance", instance, fresh=True)
            for role in model.PERSISTENT_ROLES:
                fd = os.open(self.mounts / "instance" / role, DIR_FLAGS)
                try:
                    os.fsync(fd)
                    roots[role] = os.fstat(fd).st_ino
                    generations[role] = directory_generation(fd)
                finally:
                    os.close(fd)
            sync_dir(self.mounts / "instance")
            self.state["setup_roles"] = roots
            self.state["setup_role_generations"] = generations
        else:
            self.measure_storage("instance", instance, verify_limits=True)
        instance.update(step="current", boot=self.boot, metadata_csum=True)
        instance.pop("reopen_boot", None)
        self.publish("instance-current")

    def open_all(self, *, setup):
        require(setup or self.state["installed"], "setup has not installed the boot unit")
        adopting = self.state["phase"] == "ready" and self.state["boot"] == self.boot
        visible_marker = adopting and os.path.lexists(self.ready)
        if visible_marker:
            self.legacy_last_use()
        # On an existing boot this is also the first-effect gate for interrupted open.
        observations = {}
        if self.state["installed"] or all(name in self.state["backings"] for name in NAMES):
            observations = self.boot_observations()
        self.policy()
        if adopting:
            observation = self.observe_readiness()
            self.acquisition.check()
            require(visible_marker and observation.status == "current", "held: readiness is unavailable")
            self.measure_storage("instance", self.active("instance"), verify_limits=True)
            self.adopt_scratch()
            self.acquisition.check()
            return
        for name in SCRATCH:
            item = self.active(name)
            if item is not None and item["boot"] == self.boot and observations.get(name, ("",))[0] == "usable":
                self.private_scopes(name, item, self.mapped(name, item))
        try:
            self.scratch_references(self, {}, match_root=True)(())
        except (OSError, ValueError) as error:
            raise ValueError("scratch_last_use_unproved") from error
        # A private containing mount must be prepared before a new instance
        # mount could be hidden by that preparation.
        with ExitStack() as held:
            for name in SCRATCH:
                if observations.get(name, ("absent",))[0] == "absent":
                    self.check_mount_slot(name, held)
        for name in NAMES:
            if setup:
                self.setup_backing(name)
            else:
                self.preallocation(name)
        self.begin_boot(setup)
        while self.state["phase"] != "ready":
            state = self.snapshot()
            filesystems = tuple((slot.role, slot.generation_serial, str(uuid.uuid4())) for slot in state.scratches)
            evidence = lambda current: self.boot_evidence(current, filesystems)
            decision = model.reconcile(state, evidence(state))
            step = decision.step
            require(step is not None and step.actor is OWNER, decision.reason)
            if step.operation is model.Operation.PUBLISH_GENERATION:
                name = step.role.split(":")[1]
                self.sync_file(self.mounts / name)
                self.sync_file(self.mapper(name))
                self.acquisition.check()
                fresh = self.snapshot()
                require(model.reconcile(fresh, evidence(fresh)).step == step,
                        "held: publication inputs changed during sync")
            self.point("plan-" + step.operation.value)
            self.apply_boot_step(step, evidence)

    def apply_boot_step(self, step, evidence):
        op = step.operation.value
        def plan(current, measured):
            return model.reconcile(current, measured).step
        if op == "publish_readiness":
            self.validate(step, evidence=evidence, replan=plan)
            for name in NAMES:
                self.measure_storage(name, self.active(name))
            rows = [(name, self.active(name)["number"], self.active(name)["fs"]) for name in NAMES]
            record = self.current_storage()
            storage.load_record(record, self.boot, rows, fixture=STUB, account=(self.owner, self.group))
            self.classify_storage_predecessor(record)
            if not self.state["installed"]:
                self.install()
            self.point("before-scratch-replay-S6")
            self.replay_scratch()
            self.replace_file(self.storage_record, record, "generation-storage", limit=storage.RECORD_MAX_BYTES)
            self.state["phase"] = "ready"
            self.publish("boot-settled")
            self.point("before-scratch-replay-S7")
            self.replay_scratch()
            require(self.read_storage_record() == self.current_storage(), "held: generation storage readback differs")
            try:
                self.replace_file(self.ready, locks.readiness_bytes(self.boot, rows), "ready", limit=1024)
                self.observed(step, self.snapshot())
            except (OSError, ValueError):
                # Abort a publication we can still fence while O holds the
                # lock. A killed publisher cannot execute this recovery.
                self.withdraw("ready-publication-failed")
                raise
            return
        require(step.role in SCRATCH_ROLES, "held: owner step is outside independent boot")
        name = step.role.split(":")[1]
        item = self.active(name)
        if op == "open_mapping":
            # OPEN_MAPPING consumes a post-effect directory. Re-plan the exact
            # operation against fresh measurements prior to the physical effect.
            self.check_owner_plan(step)
            fresh = self.snapshot()
            require(plan(fresh, evidence(fresh)) == step, "held: stale open plan")
            self.point("validate-open_mapping")
            self.make_mapping(name, item, format_fs=True)
            physical, directory = self.mapping_observation(name, item)
            require(physical == "usable", "opened_mapping_unverified")
            after = model.apply(fresh, step, actor=OWNER, evidence=evidence(fresh), opened=directory)
            require(model._slot(self.snapshot(), step.role) == model._slot(after, step.role),
                    "opened mapping readback differs")
            self.point("observe-open_mapping")
            self.provision_scratch(name, item)
            return
        after = self.validate(step, evidence=evidence, replan=plan)
        slot = model._slot(after, step.role)
        if op == "reserve_generation":
            generation = slot.generations[-1]
            self.state["generation_serials"][name] = slot.generation_serial
            self.state["volumes"][name].append({"number": generation.number, "fs": generation.filesystem,
                                                "luks": "-", "step": "reserved", "at": utc(),
                                                "boot": self.boot, "tainted": False})
        elif op == "record_open_intent":
            with ExitStack() as held:
                self.check_mount_slot(name, held)
            item["step"] = "opening"
            self.fresh_intents.add(name)
        elif op == "publish_generation":
            self.private_scopes(name, item, self.mapped(name, item))
            item.update(step="current", at=utc(), metadata_csum=True)
        elif op in ("record_restart_retirement", "retire_interrupted_open"):
            item.update(step="retired", reason=slot.generations[-1].retired_by, request="-", at=utc())
        else:
            raise ValueError("held: owner operation outside independent boot")
        self.publish(op + "-" + name)
        self.observed(step, self.snapshot())

    def observe_readiness(self):
        helper = self.b0d if self.b0d is not None else locks
        return helper.observe_readiness(self.acquisition)

    def verify_readiness(self, acquisition, marker):
        require(acquisition is self.acquisition, "held: readiness acquisition differs")
        self.check_public()
        require(self.state["boot"] == self.boot and self.state["phase"] == "ready"
                and not self.state["restores"] and not self.state.get("policy_sample")
                and not self.state.get("sampling") and not self.state["requests"],
                "held: owner readiness predicate fails")
        obs = self.boot_observations()
        rows = []
        for name in NAMES:
            gen = self.active(name)
            require(gen is not None and obs[name][0] == "usable" and gen["step"] == "current"
                    and gen.get("metadata_csum") and not gen["tainted"] and name in self.state["preallocated"],
                    "held: generation not ready")
            self.preallocation(name)
            rows.append((name, gen["number"], gen["fs"]))
        self.pin_formatter()
        self.verify_storage_record(rows)
        for name in NAMES:
            self.measure_storage(name, self.active(name))
        require(marker == locks.readiness_bytes(self.boot, rows), "held: readiness projection differs")
        return self.boot, rows, ()

    def verify_storage_record(self, entries, *, pinned=None):
        require(all("storage" in self.active(name) for name in NAMES), "held: legacy generation storage unbound")
        raw = self.read_storage_record()
        require(raw is not None, "held: generation storage record absent")
        storage.load_record(raw, self.boot, entries, fixture=STUB, account=(self.owner, self.group))
        require(raw == self.current_storage(), "held: generation storage readback differs")
        for name in SCRATCH:
            quota, rows, physical = self.scratch_root(name, self.active(name))
            with ExitStack() as held:
                for scope, fd, row in self.open_scratch_scopes(quota, name, rows, pinned[0] if pinned else held):
                    self.scratch_view(quota.mount_fd, fd, row, physical)
                    if pinned is not None:
                        pinned[1][name, scope.name] = fd

    def adopt_scratch(self):
        """Attribute the settled project charge after the independent stop proof."""
        reason = "scratch_adoption_unattributed"
        try:
            for name in SCRATCH:
                quota, rows, _ = self.scratch_root(name, self.active(name))
                self.sync_scratch(quota.mount_fd)
                self.check_scratch_root_names(quota.mount_fd, rows, reason, adopting=True)
                with ExitStack() as held:
                    for scope, fd, row in self.open_scratch_scopes(quota, name, rows, held):
                        charged = self.scope_charge(quota, fd, scope, top=True)
                        value = quota.check_limits(row["id"], (row["hard_kib"], 0, row["hard_inodes"], 0))
                        require(charged == (value.used_bytes, value.used_inodes), reason)
        except (OSError, ValueError, RecursionError) as error:
            raise ValueError(reason) from error

    def scope_charge(self, quota, fd, scope, *, top=False):
        reason = "scratch_adoption_unattributed"
        root = os.fstat(fd)
        used, count, children = root.st_blocks * 512, 1, 0
        names = os.listdir(fd)
        for name in names:
            entry = os.stat(name, dir_fd=fd, follow_symlinks=False)
            directory = stat.S_ISDIR(entry.st_mode)
            require(directory or stat.S_ISREG(entry.st_mode), reason)
            if top:
                fixed = directory and (name in scope.directories
                                       or scratch.option_a_enabled() and name in scope.option_a_directories)
                copy = (scope.copy_suffix and directory != scope.copy_is_file
                        and scratch.COPY_STEM.fullmatch(name.removesuffix(scope.copy_suffix))
                        and name.endswith(scope.copy_suffix))
                require(fixed or copy, reason)
            child = os.open(name, DIR_FLAGS if directory else FILE_FLAGS, dir_fd=fd)
            try:
                info = os.fstat(child)
                require(os.path.samestat(info, entry) and info.st_dev == root.st_dev
                        and self.mount_id(child) == self.mount_id(quota.mount_fd), reason)
                if directory:
                    quota.check_tag(child, scope.project)
                    child_bytes, child_count = self.scope_charge(quota, child, scope)
                    children += 1
                else:
                    require(info.st_nlink == 1 and quota.attributes(child)[3] == scope.project, reason)
                    child_bytes, child_count = info.st_blocks * 512, 1
                used += child_bytes
                count += child_count
            finally:
                os.close(child)
        require(root.st_nlink == 2 + children and set(os.listdir(fd)) == set(names), reason)
        return used, count

    def first_scope(self):
        self.acquisition.check()
        if self.b0d is None:
            self.legacy_last_use()
        else:
            self.sealed_last_use()
        items = [self.active(name) for name in NAMES]
        require(all(item is not None and item["step"] == "current" for item in items),
                "held: generation storage record absent")
        entries = [(name, item["number"], item["fs"]) for name, item in zip(NAMES, items)]
        with ExitStack() as held:
            pins = {}
            self.verify_storage_record(entries, pinned=(held, pins))
            proof = self.check_setup_layout(first=True, scope_pins=pins)
        self.acquisition.check()
        if self.b0d is not None:
            for token in self.use_locks:
                token.check()
        require(proof is not None, "held: empty live root outside FIRST")
        return proof

    def enroll(self, action, args):
        require(STUB, "held: installed A5 procedure unbound")
        require(locks.read_gate_b_switch(self.acquisition), "held: Gate B enrollment switch closed")
        require(bool(self.ledger_path), "held: known external ledger slot required")
        self.bind_scratch()
        if self.b0d is not None:
            scope = self.acquisition.fixture
            self.use_locks = tuple(self.exclusions.enter_context(
                self.b0d.acquire(scope, scope="use", actor="O", mode="exclusive", target=allocation))
                for allocation in sorted(self.b0d.allocation(role) for role in SCRATCH_ROLES))
            if STUB:
                scope.mount_id = self.mount_id
            self.enrollment_pins = {}
            for name, device in self.scratch_devices().items():
                if self.mount_state(name, device):
                    path = self.mounts / name
                    pin = self.launch.Pin(scope, path)
                    self.enrollment_pins[path] = pin
                    self.dir_pins[path] = pin.fd
        self.policy()
        state = self.snapshot()
        identity_value = args[0] if args else state.enrollment.identity if state.enrollment else ""
        require(ID.fullmatch(identity_value), "held: invalid enrollment identity")
        first = self.first_scope()
        digest = hashlib.sha256(canonical(["upms-first-v1", self.instance, self.ledger_path,
                                          identity_value, first])).hexdigest()
        line = model.Enrollment(self.instance, identity_value, self.ledger_path, digest, "pending")
        def evidence(current):
            require(locks.read_gate_b_switch(self.acquisition), "held: Gate B enrollment switch closed")
            self.policy()
            require(self.first_scope() == first, "held: A5 stopped instance proof changed")
            return self.evidence(current, owner_line=line, policy_sample_clean=True,
                                 attestations=(model.Attestation(model.Check.FIRST, OWNER, digest),))
        def plan(current, measured):
            if action == "authorize":
                return model.begin(current, model.Action.AUTHORIZE, measured, actor=OWNER)
            step = model.reconcile(current, measured).step
            require(step and step.operation is model.Operation.ACTIVATE_ENROLLMENT
                    and current.enrollment == line, "pending_enrollment_unverified")
            return step
        step = plan(state, evidence(state))
        self.point("plan-" + step.operation.value)
        after = self.validate(step, evidence=evidence, replan=plan)
        self.state["identity_config"] = [self.instance, self.ledger_path]
        self.state["enrollment"] = [after.enrollment.instance, after.enrollment.identity,
                                    after.enrollment.ledger_path, after.enrollment.authorization,
                                    after.enrollment.status]
        self.publish(step.operation.value)
        self.observed(step, self.snapshot())

    def manifest_bytes(self, state=None):
        if state is None:
            state = self.state
        rows = [("format", 8), ("boot_state", state["boot"], state["phase"])]
        for name in NAMES:
            for gen in state["volumes"][name]:
                number = gen["number"]
                if gen["step"] == "current":
                    rows.append(("cur", name, number, "luks2" if name == "instance" else "plain-ephemeral",
                                 gen["luks"], gen["fs"], "/" + str(self.backing(name).relative_to(self.root)), str(SIZES[name]) + "G", gen["at"],
                                 "yes" if name in state["preallocated"] else "no",
                                 "yes" if gen["tainted"] else "no",
                                 "yes" if gen.get("metadata_csum") else "no"))
                elif gen["step"] in ("reserved", "opening") and name in SCRATCH:
                    rows.append(("opening", name, number, gen["fs"],
                                 gen["boot"],
                                 "yes" if gen["step"] == "opening" else "no",
                                 "yes" if gen["tainted"] else "no"))
                elif gen["step"] == "retired":
                    rows.append(("ret", name, number, gen["fs"], gen["at"], gen["reason"], gen["request"],
                                 "yes" if gen["tainted"] else "no"))
        for saved in state["requests"].values():
            if saved["step"] in ("completed", "reported"):
                rows.append(("done", *saved["fields"], saved["boot"]))
            else:
                rows.append(("intent", *saved["fields"], saved["boot"]))
        rows.extend(("restore", serial, name, boot) for serial, name, boot in state["restores"])
        incident = state.get("policy_sample")
        if incident and incident[1]:
            rows.append(("incident", incident[0], *(item.removeprefix("scratch:") if isinstance(item, str) else item
                                                   for ref in incident[1] for item in ref)))
        guard = state.get("policy_guard", False)
        rows.append(("policy_guard", "yes" if guard else "no", incident[0] if guard else "-"))
        rows.extend(("policy_receipt", *row) for row in state.get("policy_receipts", []))
        if "enrollment" in state:
            rows.append(("enrollment", *state["enrollment"]))
        rows.extend(("disposition", *row) for row in state.get("dispositions", ()))
        return encode_rows(rows)

    def restore(self, name):
        state = self.snapshot()
        require(not self.state.get("sampling") and not self.state.get("policy_sample"),
                "held: outstanding policy sampling or incident")
        require(not state.restore_events, "held: owner_restore_pending_provenance")
        serial = state.restore_serial + 1
        step = model.record_restore(state, str(serial), actor=OWNER)
        self.point("plan-record_owner_restore")
        self.validate(step)
        self.withdraw("restore-withdraw")
        self.state["restore_serial"] = serial
        self.state["restores"].append([serial, name, self.boot])
        self.publish("restore-event")
        self.observed(step, self.snapshot())
        print("held: restore event recorded; positive independent owner provenance required")

    def check_copy_names(self, scope, names):
        for name in names:
            match = RECOVERY_COPY.fullmatch(name)
            if name.startswith("upms-b8-"):
                require(match is not None, "held: unclassifiable recovery-copy name")
            if match is None:
                continue
            extension = match[3]
            expected = "decompress" if extension == "staging" else "custody"
            require(scope == expected, "held: recovery-copy name in wrong allocation")

    def fixture_first_live(self, mount, live, names):
        require(names, "held: empty live root outside FIRST")
        path = self.mounts / "instance/live"
        kernel = quota_stub.Kernel(mount)
        quota = project_quota.ProjectQuota(mount, ioctl=kernel.ioctl, control=kernel.control)
        project, mib, inodes = storage.INSTANCE_PROJECTS["live"]
        quota.check_mount()
        quota.check_tag(live, project)
        quota.check_limits(project, (mib * 1024, 0, inodes, 0))
        try:
            pg = os.open("pg", DIR_FLAGS, dir_fd=live)
        except OSError:
            raise ValueError("held: A5 live instance inventory unproved") from None
        try:
            identifier = stopped_source(pg, self.owner, os.listdir(pg))
            try:
                instance_layout.check_live_inventory(live, pg)
            except (OSError, ValueError):
                raise ValueError("held: A5 live instance inventory unproved") from None

            def charged(check, *args):
                try:
                    return check(*args)
                except (OSError, ValueError):
                    raise ValueError("held: A5 resident type or charge unproved") from None

            sparse = charged(instance_layout.sparse_segments, pg, self.owner)
            residents = charged(instance_layout.resident_use, live, pg, self.owner, sparse)
            quota.check_descendants(live, os.fstat(live).st_dev, project)
            require(charged(instance_layout.sparse_segments, pg, self.owner) == sparse,
                    "held: A5 resident type or charge unproved")
            require(stopped_source(pg, self.owner, os.listdir(pg)) == identifier,
                    "held: A5 stopped instance proof changed")
        finally:
            os.close(pg)
        require(sum(residents.values()) <= mib * 1024**2 and len(residents) <= inodes,
                "held: A5 live block or inode fit unproved")
        # The STUB deliberately has no installed adoption or revision producer.
        # Its private input binds the stopped cluster to a fixture revision receipt.
        revision = self.read_optional(self.pub / "fixture-a5.json", mode=0o600)
        require(revision is not None, "held: A5 committed configuration unproved")
        row = json.loads(revision)
        require(type(row) is dict and set(row) == {"data_dir", "revision", "digest", "system_identifier"}
                and row["data_dir"] == str(path) and type(row["revision"]) is int and row["revision"] > 0
                and DIGEST.fullmatch(row["digest"]) and row["system_identifier"] == identifier,
                "held: A5 committed configuration unproved")
        require(set(names) == set(os.listdir(live)), "held: A5 live instance inventory changed")
        return [row["revision"], row["digest"], identifier, os.fstat(live).st_ino]

    def check_setup_layout(self, *, first=False, scope_pins=None, retry=False):
        proof = None
        for name, records in self.state["volumes"].items():
            # A prior generation may have held registrations we can no longer inspect.
            require(len(records) <= 1 and (not records or records[0]["step"] != "retired"),
                    f"held: later or retired generation outside disposable setup: {name}")
            generation = self.active(name)
            if name not in self.state["backings"]:
                require(not self.mapper(name).exists() and not self.mount_state(name),
                        f"held: unanchored mapper or mount: {name}")
                continue
            device = self.mapped(name, generation, allow_removed_backing=retry)
            mounted = device is not None and self.mount_state(name, device)
            if not mounted:
                require(retry or not generation
                        or (generation["step"] != "current" and not generation.get("mount_intent")),
                        f"held: setup mount or mount intent unverified: {name}")
                continue
            require(self.probe_fs(name) == generation["fs"], f"held: setup filesystem differs: {name}")
            root = os.open(self.mounts / name, DIR_FLAGS)
            try:
                info = os.fstat(root)
                require(STUB or f"{os.major(info.st_dev)}:{os.minor(info.st_dev)}" == device,
                        f"held: setup mount device differs: {name}")
                if first:
                    require(identity(info) == identity(os.fstat(self.dir_pins[self.mounts / name])),
                            f"held: pinned setup mount changed: {name}")
                names = os.listdir(root)
                expected = {"lost+found"}
                if name == "instance" and generation["step"] == "current":
                    expected.update(model.PERSISTENT_ROLES)
                elif name in SCRATCH:
                    expected.update(scope.name for scope in scratch.SCOPES[name])
                self.check_copy_names(name, names)
                require(set(names) == expected, f"held: unaccounted setup root content: {name}")
                if name in SCRATCH:
                    quota, rows, physical = self.scratch_root(name, generation)
                    require(os.path.samestat(os.fstat(quota.mount_fd), os.fstat(root)), "scratch_scope_unproved")
                    with ExitStack() as held:
                        for scope, fd, row in self.open_scratch_scopes(quota, name, rows, held):
                            if first:
                                original = scope_pins[name, scope.name]
                                require(os.path.samestat(os.fstat(fd), os.fstat(original))
                                        and self.mount_id(fd) == self.mount_id(original),
                                        "scratch_scope_unproved")
                            self.check_empty_scope(quota, fd, row, physical, privileged=False)
                for role in model.PERSISTENT_ROLES if name == "instance" and generation["step"] == "current" else ():
                    reason = f"held: unaccounted setup role content or identity: {role}"
                    try:
                        fd = os.open(role, DIR_FLAGS, dir_fd=root)
                    except OSError:
                        raise ValueError(reason) from None
                    try:
                        names = os.listdir(fd)
                        self.check_copy_names(role, names)
                        info = os.fstat(fd)
                        require((not names or (first and role == "live"))
                                and info.st_ino == self.state.get("setup_roles", {}).get(role), reason)
                        if first:
                            require(identity(info) == identity(os.fstat(self.dir_pins[self.mounts / name / role])),
                                    f"held: pinned setup role changed: {role}")
                            require((info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode))
                                    == (self.owner, self.group, 0o700), reason)
                            generation_at_setup = self.state.get("setup_role_generations", {}).get(role)
                            if generation_at_setup is not None:
                                require(directory_generation(fd) == generation_at_setup, reason)
                        if first and role == "live" and names:
                            require(not any(entry in ("authority", "journal", "marker")
                                            or entry.startswith((".upms-nonce", ".upms-b1-"))
                                            or LEGACY_COPY.fullmatch(entry) for entry in names),
                                    "held: reserved stopped-source residue")
                            proof = self.fixture_first_live(root, fd, names)
                    finally:
                        os.close(fd)
                entry = os.stat("lost+found", dir_fd=root, follow_symlinks=False)
                require(stat.S_ISDIR(entry.st_mode) and not entry.st_mode & 0o077,
                        f"held: untrusted lost+found: {name}")
                lost = os.open("lost+found", DIR_FLAGS, dir_fd=root)
                try:
                    info = os.fstat(lost)
                    require(identity(info) == identity(entry) and not os.listdir(lost),
                            f"held: unaccounted lost+found content or identity: {name}")
                    if STUB:
                        uid, gid = map(int, os.getxattr(lost, "user.stub_uid_gid").split(b":"))
                    else:
                        uid, gid = info.st_uid, info.st_gid
                    formatter_owned = uid == (0 if STUB else os.geteuid()) and (name != "instance" or gid == 0)
                    service_owned = (name in SCRATCH and (uid, gid) == (self.owner, self.group)
                                     and stat.S_IMODE(info.st_mode) == 0o700)
                    require(service_owned or (formatter_owned and (name == "instance" or not first)),
                            f"held: untrusted lost+found: {name}")
                finally:
                    os.close(lost)
            finally:
                os.close(root)
        return proof

    def teardown(self):
        require(not self.state["restores"], "held: teardown has owner restore history")
        require(self.state["boot"] == self.boot, "held: teardown requires the setup boot")
        require(not self.state.get("policy_sample") and not self.state.get("sampling"),
                "held: teardown has an outstanding policy hold")
        require(not self.state.get("policy_receipts"), "held: teardown has policy receipt history")
        require(not self.policy_log.records, "held: teardown has policy witness history")
        require(not self.request_names(), "B-0d: teardown has outstanding request files")
        unit = os.path.lexists(self.unit)
        if unit:
            require(read_regular(self.unit, os.geteuid(), 0o644) == boot_unit(self.account[0]),
                    "held: boot unit differs from owner tool")
        if os.path.lexists(self.installed):
            require(hashlib.sha256(read_regular(self.installed, os.geteuid(), 0o755)).hexdigest()
                    == self.state["install_sha256"], "held: installed binary differs from owner state")
        retry = self.state.get("teardown", False)
        if not retry:
            require(not any(item["tainted"] for records in self.state["volumes"].values() for item in records),
                    "held: teardown has a tainted generation")
        self.bind_scratch()
        self.legacy_last_use()
        self.check_store()
        for name in NAMES:
            if name in self.state["backings"]:
                continue
            filename = self.backing(name).name
            try:
                os.stat(filename, dir_fd=self.store_fd, follow_symlinks=False)
            except FileNotFoundError:
                continue
            raise ValueError(f"held: backing identity unrecorded: {filename}")
        self.check_setup_layout(retry=retry)
        self.acquisition.check()
        for name in SCRATCH:
            pin = self.dir_pins.pop(self.mounts / name, None)
            if pin is not None:
                os.close(pin)
        if not retry:
            self.point("validate-never-enrolled-teardown")
            self.withdraw("teardown-withdraw")
            self.state.update(teardown=True, teardown_boot=self.boot, teardown_unit=unit or self.state["installed"])
            self.save("teardown-intent")
        for name in NAMES:
            self.check_store()
            try:
                self.backing_stat(name)
            except FileNotFoundError:
                self.mapped(name, self.active(name), allow_removed_backing=True)
                continue
            self.close_generation(name, self.active(name), "teardown-" + name)
            self.backing_stat(name)
            os.unlink(self.backing(name).name, dir_fd=self.store_fd)
            os.fsync(self.store_fd)
            self.point("teardown-remove-" + name)
        os.fsync(self.store_fd)
        if unit:
            self.cmd("systemctl", "stop", UNIT_NAME)
            self.point("teardown-unit-stopped")
            self.cmd("systemctl", "disable", UNIT_NAME)
            self.point("teardown-unit-disabled")
        remove_owner_file(self.unit)
        self.point("teardown-unit-removed")
        if unit or self.state.get("teardown_unit", self.state["installed"]):
            self.cmd("systemctl", "daemon-reload")
            self.point("teardown-unit-reloaded")
        for path in (self.installed, self.key, self.ready, self.manifest, self.serials, self.journal, self.storage_record):
            remove_owner_file(path)
            self.point("teardown-removed-" + path.name)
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


def encode_rows(rows):
    return "".join("\t".join(map(str, row)) + "\n" for row in rows).encode("utf-8")


def unique_object(pairs):
    result = dict(pairs)
    require(len(pairs) == len(result), "held: duplicate JSON member")
    return result


def pinned_module(root, name, digest, *, qualified=None):
    path = root / "usr/local/lib/upms-gateb"
    parent = trusted_dir(root, path)
    try:
        raw = read_regular(name + ".py", os.geteuid(), 0o644, parent=parent)
    finally:
        os.close(parent)
    require(hashlib.sha256(raw).hexdigest() == digest, "held: " + name + " SHA-256 mismatch")
    module = ModuleType(qualified or name)
    if qualified is not None:
        module.__package__ = qualified.rpartition(".")[0]
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path / (name + ".py")), "exec"), module.__dict__)
    return module


_extensions = {}


def owner_extension(root, name, digest):
    if name not in _extensions:
        _extensions[name] = pinned_module(root, name, digest, qualified="upms." + name)
        setattr(sys.modules["upms"], name, _extensions[name])
    return _extensions[name]


def load_b0d_lock(root):
    return owner_extension(root, "gateb_b0d_lock", B0D_LOCK_SHA256)


def load_core_modules(root):
    global model, locks, OWNER, memory_policy, scratch, storage, project_quota, quota_stub, instance_layout, owner_stub
    global RECOVERY_COPY
    _extensions.clear()
    model = pinned_module(root, "gateb_protocol", MODEL_SHA256)
    locks = pinned_module(root, "gateb_lock", LOCK_SHA256)
    memory_policy = pinned_module(root, "gateb_policy", POLICY_SHA256)
    project_quota = pinned_module(root, "gateb_project_quota", QUOTA_SHA256)
    package = ModuleType("upms")
    package.__path__ = ()
    for module in (model, locks, memory_policy, project_quota):
        setattr(package, module.__name__, module)
        sys.modules["upms." + module.__name__] = module
    sys.modules["upms"] = package
    scratch = owner_extension(root, "gateb_scratch", SCRATCH_SHA256)
    RECOVERY_COPY = re.compile(scratch.COPY_STEM_PATTERN + r"\.(upmsimg(?:\.partial)?|working|staging)")
    storage = owner_extension(root, "gateb_storage", STORAGE_SHA256)
    if STUB:
        instance_layout = pinned_module(root, "instance_layout", LAYOUT_SHA256)
        quota_stub = pinned_module(root, "gateb_quota_stub", QUOTA_STUB_SHA256)
        owner_stub = pinned_module(root, "gateb_owner_stub", OWNER_STUB_SHA256)
    OWNER = model.Actor.OWNER_TOOL


def main():
    require(STUB or ARGS[:1] != ["provision-b0d"], "held: fixture provisioning only")
    require(resource.getrlimit(resource.RLIMIT_CORE) == (0, 0), "core limits must both be zero")
    prctl = ctypes.CDLL(None, use_errno=True).prctl
    prctl.argtypes = (ctypes.c_int,) + (ctypes.c_ulong,) * 4
    prctl.restype = ctypes.c_int
    require(prctl(4, 0, 0, 0, 0) == 0 and prctl(3, 0, 0, 0, 0) == 0, "cannot disable dumpability")
    os.umask(0o022)
    if STUB:
        require(os.geteuid() != 0 and len(ARGS) >= 3, "stub requires an unprivileged test user and fixture")
        root = Path(ARGS[1])
        fixture_parent = Path(os.environ.get("TMPDIR") or "/tmp").resolve(strict=True)
        require(root == root.resolve(strict=True) and root.parent == fixture_parent
                and root.name.startswith("upms-luks-test-") and root.is_dir()
                and root.stat().st_uid == os.getuid() and stat.S_IMODE(root.stat().st_mode) == 0o700,
                "stub root must be a private test directory in TMPDIR")
        action, *args = ARGS[2:]
    else:
        require(os.geteuid() == 0, "owner tool requires root")
        root = Path("/")
        require(bool(ARGS), "missing owner operation")
        action, *args = ARGS
    load_core_modules(root)
    commands = {"setup": 2, "open": 0, "status": 0, "restore": 1, "teardown": 0,
                "policy-check": 0, "project-policy": 0, "authorize": 1, "activate": 0,
                "disposition": 2, "provision-b0d": 0, **dict.fromkeys(GATED | DEFERRED, 0), "rekey": 1}
    account = None
    if action in ("setup", "open", "teardown", "authorize", "provision-b0d") or args[-2:-1] == ["--owner-user"]:
        require(len(args) >= 2 and args[-2] == "--owner-user", f"{action} requires --owner-user NAME")
        account = owner_account(args[-1], root)
        args = args[:-2]
    require(action in commands and len(args) == commands[action], "invalid owner operation or argument count")
    if action == "restore":
        require(args[0] in NAMES, "unknown restore allocation")
    if STUB:
        (root / "run").mkdir(exist_ok=True)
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


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        sys.exit("upms-luks: " + str(error))
PYTHON
