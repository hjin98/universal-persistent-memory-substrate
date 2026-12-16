"""Read-only Linux observations for the proposed Gate B profile.

These checks are point-in-time. The coordinator must hold the allocation
descriptors and keep the lifecycle lock through the protected operation.
"""

from __future__ import annotations

import ctypes
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
import fcntl
import hashlib
import os
from pathlib import Path
import re
import resource
import stat
import struct
import uuid

from upms.gateb_protocol import RETIREMENTS

ALLOCATIONS = ("instance", "verify", "decompress", "diag")
_UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")
_REQUEST_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}")
_DIGEST = re.compile(r"[0-9a-f]{64}")
_MOUNT_ESCAPE = {"040": " ", "011": "\t", "012": "\n", "134": "\\"}
_DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
_FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
# Linux asm-generic _IOR('f', 44, struct fsuuid), as on the qualified x86-64 host.
_EXT4_IOC_GETFSUUID = 0x8008662C
# Linux x86-64 FS_IOC_GETVERSION is encoded with sizeof(long); ext4 returns u32.
_FS_IOC_GETVERSION = 0x80087601
_CORE_FILE = re.compile(r"/?(?:[A-Za-z0-9_.+-]|%[%cCdDeEfFgGhHiIpPstu])+(?:/(?:[A-Za-z0-9_.+-]|%[%cCdDeEfFgGhHiIpPstu])+)*")


class Status(StrEnum):
    OK = "OK"
    VIOLATION = "VIOLATION"
    UNKNOWN = "UNKNOWN"


class HostUnknown(RuntimeError):
    """A required host fact could not be established. Refuse this sample."""

    status = Status.UNKNOWN


class CapacityBoundExceeded(RuntimeError):
    """Observed availability cannot cover the stated remaining demand."""

    status = Status.VIOLATION

    def __init__(self, available: Availability, demand: CapacityDemand):
        super().__init__("remaining Gate B capacity demand exceeds availability")
        self.available = available
        self.demand = demand


@dataclass(frozen=True)
class HostPaths:
    proc: Path = Path("/proc")
    sys: Path = Path("/sys")
    dev: Path = Path("/dev")
    run: Path = Path("/run")
    etc: Path = Path("/etc")
    mounts: Path = Path("/mnt/upms")


@dataclass(frozen=True)
class ProtectionIdentity:
    allocation: str
    generation: int
    kind: str
    luks_uuid: str | None
    backing_path: str


@dataclass(frozen=True)
class Manifest:
    current: tuple[CurrentGeneration, ...]
    retired: tuple[RetiredGeneration, ...]
    revision: int
    completions: tuple[RetirementCompletion, ...]
    restores: tuple[RestoreEvent, ...]
    openings: tuple[OpeningGeneration, ...] = ()
    intents: tuple[RetirementCompletion, ...] = ()
    incident: PolicyIncident | None = None


@dataclass(frozen=True)
class CurrentGeneration:
    protection: ProtectionIdentity
    filesystem_uuid: str
    size_gib: int
    opened_utc: str
    preallocated: bool = False
    tainted: bool = False

    @property
    def name(self) -> str:
        return self.protection.allocation


@dataclass(frozen=True)
class RetiredGeneration:
    name: str
    generation: int
    filesystem_uuid: str
    retired_utc: str
    reason: str
    request_id: str | None = None
    tainted: bool = False


@dataclass(frozen=True)
class RetirementCompletion:
    request_id: str
    enrollment: str
    attempt: str
    name: str
    generation: int
    filesystem_uuid: str
    ledger_digest: str
    boot_id: str


@dataclass(frozen=True)
class OpeningGeneration:
    name: str
    generation: int
    filesystem_uuid: str
    boot_id: str
    intent: bool
    tainted: bool


@dataclass(frozen=True)
class PolicyIncident:
    identity: str
    affected: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class RestoreEvent:
    serial: int
    name: str
    boot_id: str


@dataclass(frozen=True)
class AllocationIdentity:
    schema: str
    filesystem_uuid: str
    protection: ProtectionIdentity
    inode: int
    nonce: bytes
    object_witness: DirectoryObjectWitness | None = None

    @property
    def nonce_digest(self) -> str:
        return hashlib.sha256(self.nonce).hexdigest()

    def matches(self, other: AllocationIdentity) -> bool:
        """Compare aid-1, corroborated by the inode generation when qualified at both reads."""
        return ((self.schema, self.filesystem_uuid, self.protection, self.inode, self.nonce) ==
                (other.schema, other.filesystem_uuid, other.protection, other.inode, other.nonce)
                and (self.object_witness is None or other.object_witness is None
                     or self.object_witness == other.object_witness))


@dataclass(frozen=True)
class DirectoryObjectWitness:
    provider: str
    value: int


@dataclass(frozen=True)
class ChainObservation:
    filesystem_uuid: str
    protection: ProtectionIdentity
    device: tuple[int, int]
    mount_id: int


@dataclass(frozen=True)
class AllocationSample:
    identity: AllocationIdentity
    observation: ChainObservation


@dataclass(frozen=True)
class CapacityDemand:
    """Remaining worst case in filesystem fragments and inodes, reserves included."""

    blocks: int
    inodes: int
    block_size: int


@dataclass(frozen=True)
class Availability:
    blocks: int
    inodes: int
    block_size: int


@dataclass(frozen=True)
class _Mount:
    mount_id: int
    device: tuple[int, int]
    root: str
    target: str
    filesystem: str
    source: str


def _require(condition: bool, detail: str) -> None:
    if not condition:
        raise HostUnknown(detail)


def _lines(raw: bytes, source: str) -> list[str]:
    try:
        body = raw.decode("utf-8")
    except UnicodeError as error:
        raise HostUnknown(f"{source}: invalid UTF-8") from error
    _require(body.endswith("\n") and all(c in "\n\t" or c.isprintable() for c in body),
             f"{source}: incomplete or malformed text")
    lines = body[:-1].split("\n")
    _require(all(lines), f"{source}: empty line")
    return lines


def _single_line(path: Path) -> str:
    lines = _lines(path.read_bytes(), path.name)
    _require(len(lines) == 1, f"{path.name}: expected one line")
    return lines[0]


def _number(value: str) -> int:
    _require(re.fullmatch(r"[0-9]{1,20}", value) is not None, "expected ASCII decimal number")
    return int(value)


def _positive_number(value: str) -> int:
    number = _number(value)
    _require(number > 0, "expected a positive number")
    return number


def _device(value: str) -> tuple[int, int]:
    fields = value.split(":")
    _require(len(fields) == 2, "malformed device number")
    return _number(fields[0]), _number(fields[1])


def _uuid(value: str) -> str:
    _require(_UUID.fullmatch(value) is not None, "expected canonical UUID")
    return value


def _absolute_path(value: str) -> str:
    _require(value == "/" or (value.startswith("/") and all(
        part not in ("", ".", "..") for part in value[1:].split("/")
    )), "expected a canonical absolute path")
    return value


def _timestamp(value: str) -> None:
    _require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value)
             is not None, "expected a UTC timestamp")
    try:
        datetime.fromisoformat(value)
    except ValueError as error:
        raise HostUnknown("invalid UTC timestamp") from error


def _manifest_flag(value: str, label: str) -> bool:
    _require(value in ("yes", "no"), f"manifest: unknown {label} status")
    return value == "yes"


def _request_fields(fields: list[str]) -> tuple:
    request, enrollment, attempt, name, gen, fs, digest = fields
    _require(all(_REQUEST_ID.fullmatch(value) for value in (request, enrollment))
             and all(re.fullmatch(r"[1-9][0-9]{0,18}", value) for value in (attempt, gen))
             and name in ALLOCATIONS[1:] and _DIGEST.fullmatch(digest),
             "invalid retirement request binding")
    return request, enrollment, str(_positive_number(attempt)), name, _positive_number(gen), _uuid(fs), digest


def parse_retirement_request(raw: bytes, boot_id: str) -> RetirementCompletion:
    """Read the supervisor-owned request row with the observation's boot."""
    lines = _lines(raw, "retirement request")
    _require(len(lines) == 1 and raw.endswith(b"\n"), "retirement request: expected one complete row")
    fields = lines[0].split("\t")
    _require(len(fields) == 7, "retirement request: wrong field count")
    return RetirementCompletion(*_request_fields(fields), _uuid(boot_id))


def parse_manifest(raw: bytes) -> Manifest:
    """Read whole manifest revisions 3–6 without skipping malformed rows."""
    lines = _lines(raw, "manifest")
    revision = {"format\t4": 4, "format\t5": 5, "format\t6": 6}.get(lines[0], 3)
    current = {}
    retired = {}
    completions = {}
    restores = []
    openings = {}
    intents = {}
    incident = None
    seen_uuids = set()
    backing_paths = set()
    for line in lines[1:] if revision >= 4 else lines:
        tag, *fields = line.split("\t")
        if tag == "cur":
            _require(len(fields) == (10 if revision >= 4 else 8), "manifest: wrong current-row field count")
            name, gen, kind, luks, fs, backing, size, opened = fields[:8]
            preallocated = revision >= 4 and _manifest_flag(fields[8], "preallocation")
            tainted = revision >= 4 and _manifest_flag(fields[9], "taint")
            _require(name in ALLOCATIONS and name not in current, "manifest: invalid or duplicate allocation")
            if name == "instance":
                _require(kind == "luks2", "manifest: instance must be LUKS2")
                luks_uuid = _uuid(luks)
            else:
                _require(kind == "plain-ephemeral" and luks == "-", "manifest: invalid scratch protection")
                luks_uuid = None
            _require(_absolute_path(backing) != "/" and backing not in backing_paths,
                     "manifest: invalid or duplicate backing path")
            _require(size.endswith("G"), "manifest: expected size in GiB")
            _timestamp(opened)
            protection = ProtectionIdentity(name, _positive_number(gen), kind, luks_uuid, backing)
            current[name] = CurrentGeneration(protection, _uuid(fs), _positive_number(size[:-1]),
                                              opened, preallocated, tainted)
            backing_paths.add(backing)
        elif tag == "ret":
            _require(len(fields) == (7 if revision >= 4 else 5), "manifest: wrong retired-row field count")
            name, gen, fs, at, reason = fields[:5]
            generation = _positive_number(gen)
            _require(name in ALLOCATIONS[1:] and (name, generation) not in retired,
                     "manifest: invalid or duplicate retirement")
            request_id = None
            if revision == 3:
                _require(reason == "mapping-absent-key-never-persisted", "manifest: unknown retirement reason")
            elif reason == "rekey":
                request_id = fields[5]
                _require(_REQUEST_ID.fullmatch(request_id) is not None, "manifest: invalid retirement request ID")
            else:
                _require(reason in RETIREMENTS and fields[5] == "-",
                         "manifest: invalid non-request retirement")
            _timestamp(at)
            tainted = revision >= 4 and _manifest_flag(fields[6], "taint")
            _require(not (reason == "rekey" and tainted), "manifest: tainted request retirement")
            retired[name, generation] = RetiredGeneration(name, generation, _uuid(fs), at, reason, request_id, tainted)
        elif revision >= 5 and tag == "opening":
            _require(len(fields) == 6, "manifest: wrong opening field count")
            name, gen, fs, boot, intent, taint = fields
            _require(name in ALLOCATIONS[1:] and name not in openings, "manifest: duplicate or invalid opening")
            openings[name] = OpeningGeneration(name, _positive_number(gen), _uuid(fs), _uuid(boot),
                                                _manifest_flag(intent, "open intent"), _manifest_flag(taint, "taint"))
        elif revision >= 5 and tag == "incident":
            _require(incident is None and len(fields) >= 3 and len(fields) % 2 == 1
                     and _REQUEST_ID.fullmatch(fields[0]), "manifest: malformed or duplicate incident")
            affected = tuple((name, _positive_number(gen)) for name, gen in zip(fields[1::2], fields[2::2]))
            _require(len(set(affected)) == len(affected), "manifest: duplicate incident member")
            incident = PolicyIncident(fields[0], affected)
            continue
        elif revision >= 4 and tag in ("done", "intent"):
            _require(tag == "done" or revision >= 5, "manifest: unexpected intent")
            _require(len(fields) == 8, "manifest: wrong completion field count")
            request, enrollment, attempt, name, gen, fs, digest, boot = fields
            target = completions if tag == "done" else intents
            _require(request not in target, "manifest: duplicate request record")
            if revision >= 5:
                target[request] = RetirementCompletion(*_request_fields(fields[:7]), _uuid(boot))
            else:
                _require(all(_REQUEST_ID.fullmatch(value) for value in (request, enrollment, attempt))
                         and name in ALLOCATIONS[1:] and _DIGEST.fullmatch(digest), "manifest: invalid completion")
                target[request] = RetirementCompletion(request, enrollment, attempt, name, _positive_number(gen),
                                                        _uuid(fs), digest, _uuid(boot))
            continue
        elif revision >= 4 and tag == "restore":
            _require(len(fields) == 3, "manifest: wrong restore field count")
            serial, name, boot = fields
            _require(_positive_number(serial) == len(restores) + 1 and name in ALLOCATIONS,
                     "manifest: invalid restore sequence or allocation")
            restores.append(RestoreEvent(len(restores) + 1, name, _uuid(boot)))
            continue
        else:
            raise HostUnknown("manifest: unknown row type")
        _require(fs not in seen_uuids, "manifest: duplicate filesystem UUID")
        seen_uuids.add(fs)
    requests = set()
    for (name, generation), retirement in retired.items():
        _require((name not in current and revision >= 4)
                 or (name in current and generation < current[name].protection.generation),
                 "manifest: retirement conflicts with current successor")
        if retirement.request_id is not None:
            completion = completions.get(retirement.request_id)
            _require(completion is not None and retirement.request_id not in requests
                     and (completion.name, completion.generation, completion.filesystem_uuid)
                     == (name, generation, retirement.filesystem_uuid), "manifest: completion binding differs")
            requests.add(retirement.request_id)
    _require(requests == completions.keys(), "manifest: completion without its retirement")
    if revision >= 5:
        generations = {ref: entry.filesystem_uuid for ref, entry in retired.items()}
        for name in ALLOCATIONS[1:]:
            if name in current:
                _require(name not in openings, "manifest: current and opening conflict")
                item = current[name]
                generations[name, item.protection.generation] = item.filesystem_uuid
            elif name in openings:
                item = openings[name]
                generations[name, item.generation] = item.filesystem_uuid
            numbers = sorted(gen for role, gen in generations if role == name)
            _require(numbers == list(range(1, len(numbers) + 1)), "manifest: generation history has a gap")
            if name in openings:
                _require(openings[name].generation == numbers[-1], "manifest: opening is not the latest ordinal")
        for item in intents.values():
            _require(generations.get((item.name, item.generation)) == item.filesystem_uuid
                     and item.request_id not in completions, "manifest: close intent binding differs")
        _require(incident is None or all(ref in generations for ref in incident.affected),
                 "manifest: incident generation absent")
    return Manifest(tuple(current.values()), tuple(retired.values()), revision,
                    tuple(completions.values()), tuple(restores), tuple(openings.values()),
                    tuple(intents.values()), incident)


def _owner_file(path: Path) -> bytes:
    try:
        with os.fdopen(os.open(path, _FILE_FLAGS), "rb") as file:
            info = os.fstat(file.fileno())
            _require(stat.S_ISREG(info.st_mode) and info.st_uid == 0
                     and bool(info.st_mode & stat.S_IROTH) and not info.st_mode & 0o022,
                     f"{path.name}: expected a world-readable root-owned regular file")
            return file.read()
    except OSError as error:
        raise HostUnknown(f"{path.name}: unreadable owner file") from error


def read_manifest(paths: HostPaths = HostPaths()) -> Manifest:
    return parse_manifest(_owner_file(paths.etc / "upms-luks.d/manifest.tsv"))


def _decode_mount_field(value: str, *, strict: bool = True) -> str:
    def decode(match: re.Match[str]) -> str:
        code = match[0][1:]
        if strict:
            _require(code in _MOUNT_ESCAPE, "invalid mount table escape")
        return _MOUNT_ESCAPE.get(code, match[0])

    return re.sub(r"\\.{0,3}", decode, value)


def _mounts(path: Path, descriptor_id: int, target: str, device: tuple[int, int]) -> dict[int, _Mount]:
    mounts = {}
    for raw_line in path.read_bytes().splitlines(keepends=True):
        # Scan only the fixed identity and target fields before parsing a row.
        # Unrelated filesystems can report roots that are not pathnames.
        scan = raw_line.split(None, 5)
        matches_id = bool(scan and re.fullmatch(rb"[0-9]+", scan[0])
                          and scan[0].lstrip(b"0") == str(descriptor_id).encode("ascii"))
        candidate = (_decode_mount_field(os.fsdecode(scan[4]), strict=False) if len(scan) >= 5 else "")
        matches_device = len(scan) >= 3 and scan[2] == f"{device[0]}:{device[1]}".encode("ascii")
        if not (matches_id or matches_device or candidate == target or candidate.startswith(target + "/")):
            continue
        line, = _lines(raw_line, "mountinfo")
        _require("\t" not in line, "mountinfo: unexpected tab")
        fields = line.split(" ")
        # The first six fields are fixed. Optional tags precede the separator.
        try:
            sep = fields.index("-", 6)
        except ValueError as error:
            raise HostUnknown("mountinfo: no separator") from error
        left, right = fields[:sep], fields[sep + 1:]
        _require(len(right) == 3 and all(left) and right[0] and right[2],
                 "mountinfo: wrong fields")
        mount_id = _positive_number(left[0])
        _number(left[1])
        _require(mount_id not in mounts, "mountinfo: duplicate mount ID")
        _require(all(left[5].split(",")) and all(right[2].split(",")), "mountinfo: malformed options")
        for tag in left[6:]:
            key, colon, value = tag.partition(":")
            if key in ("shared", "master", "propagate_from"):
                _positive_number(value)
            else:
                _require(re.fullmatch(r"[a-z_]+", key) is not None and (not colon or bool(value)),
                         "mountinfo: malformed optional field")
        mounts[mount_id] = _Mount(mount_id, _device(left[2]),
                                  _absolute_path(_decode_mount_field(left[3])),
                                  _absolute_path(_decode_mount_field(left[4])),
                                  right[0], _decode_mount_field(right[1]))
    return mounts


def _mount_id(fd: int, paths: HostPaths) -> int:
    lines = _lines((paths.proc / "self/fdinfo" / str(fd)).read_bytes(), "fdinfo")
    values = [line.partition(":")[2].strip(" \t") for line in lines if line.partition(":")[0] == "mnt_id"]
    _require(len(values) == 1, "fdinfo: expected one mount ID")
    return _positive_number(values[0])


def _below(path: Path, root: Path) -> Path:
    resolved = path.resolve(strict=True)
    _require(resolved.is_relative_to(root.resolve(strict=True)), "path escapes its configured root")
    return resolved


def _descriptor_stat(fd: int) -> os.stat_result:
    return os.fstat(fd)


def _source_stat(path: Path) -> os.stat_result:
    return path.stat()


def _ext4_uuid(fd: int) -> str:
    # The variable-length struct starts with native u32 length and flags.
    buffer = bytearray(struct.pack("=II", 16, 0) + bytes(16))
    fcntl.ioctl(fd, _EXT4_IOC_GETFSUUID, buffer)
    _require(struct.unpack_from("=II", buffer) == (16, 0), "ext4: invalid filesystem UUID reply")
    return str(uuid.UUID(bytes=bytes(buffer[8:])))


def _metadata_csum(source: Path, device: tuple[int, int], filesystem_uuid: str) -> bool:
    fd = os.open(source, _FILE_FLAGS)
    try:
        info = os.fstat(fd)
        _require(stat.S_ISBLK(info.st_mode) and (os.major(info.st_rdev), os.minor(info.st_rdev)) == device,
                 "ext4: superblock descriptor is on the wrong device")
        data = os.pread(fd, 1024, 1024)
        _require(len(data) == 1024 and data[56:58] == b"\x53\xef"
                 and str(uuid.UUID(bytes=data[104:120])) == filesystem_uuid,
                 "ext4: superblock UUID or magic differs")
        return bool(struct.unpack_from("<I", data, 100)[0] & 0x400)
    finally:
        os.close(fd)


def directory_object_witness(fd: int) -> DirectoryObjectWitness:
    """Read an ext4 directory's inode generation from the already open descriptor.

    Availability does not qualify this finite witness against aliasing.
    """
    try:
        value = bytearray(4)
        result = fcntl.ioctl(fd, _FS_IOC_GETVERSION, value)
        _require(result == 0 and len(value) == 4, "ext4: invalid inode generation reply")
        return DirectoryObjectWitness("ext4-inode-generation", struct.unpack("=I", value)[0])
    except OSError as error:
        raise HostUnknown("ext4 inode generation unavailable") from error


def _open_directory(path: Path) -> int:
    return os.open(path, _DIRECTORY_FLAGS)


def _observe_chain(fd: int, record: CurrentGeneration, paths: HostPaths) -> tuple[ChainObservation, int]:
    info = _descriptor_stat(fd)
    _require(stat.S_ISDIR(info.st_mode) and info.st_nlink > 0 and info.st_ino > 0,
             "allocation descriptor is not a linked directory")
    device = os.major(info.st_dev), os.minor(info.st_dev)
    sys_block = paths.sys / "dev/block"
    mapper = _below(sys_block / f"{device[0]}:{device[1]}", paths.sys)
    _require(_device(_single_line(mapper / "dev")) == device, "sysfs: wrong mapper device number")
    protection = record.protection
    name = f"upms-{record.name}"
    _require(_single_line(mapper / "dm/name") == name, "sysfs: wrong mapper name")
    dm_uuid = (f"CRYPT-LUKS2-{protection.luks_uuid.replace('-', '')}-{name}"
               if protection.luks_uuid is not None else f"CRYPT-PLAIN-{name}")
    _require(_single_line(mapper / "dm/uuid") == dm_uuid, "sysfs: wrong mapper UUID")
    slaves = list((mapper / "slaves").iterdir())
    _require(len(slaves) == 1, "sysfs: expected exactly one slave")
    loop = _below(slaves[0], paths.sys)
    major, minor = _device(_single_line(loop / "dev"))
    _require(_below(sys_block / f"{major}:{minor}", paths.sys) == loop, "sysfs: inconsistent slave")
    _require(_single_line(loop / "loop/backing_file") == protection.backing_path, "sysfs: wrong loop backing file")

    mount_id = _mount_id(fd, paths)
    target = paths.mounts / record.name
    mounts = _mounts(paths.proc / "self/mountinfo", mount_id, str(target), device)
    row = mounts.get(mount_id)
    _require(row is not None, "mountinfo: descriptor mount missing")
    _require(row.device == device and row.root == "/" and row.target == str(target)
             and row.filesystem == "ext4", "mountinfo: wrong device, root, target or filesystem")
    _require(not any(other.mount_id != mount_id and (
        other.device == device or other.target == row.target or other.target.startswith(row.target + "/")
    ) for other in mounts.values()), "mountinfo: stacked mount or submount or second mount of allocation device")
    _require(_absolute_path(row.source).startswith("/dev/"), "mountinfo: source is not a device path")
    source = _below(paths.dev / row.source.removeprefix("/dev/"), paths.dev)
    source_info = _source_stat(source)
    _require(stat.S_ISBLK(source_info.st_mode) and
             (os.major(source_info.st_rdev), os.minor(source_info.st_rdev)) == device,
             "mountinfo: wrong source device")

    visible = _open_directory(target)
    try:
        _require(_mount_id(visible, paths) == mount_id, "mountinfo: allocation mount is not visible")
    finally:
        os.close(visible)
    fs = _ext4_uuid(fd)
    _require(fs == record.filesystem_uuid, "filesystem UUID differs from manifest")
    return ChainObservation(fs, protection, device, mount_id), info.st_ino


def _registered_nonce(fd: int, name: str) -> bytes:
    _require(name not in ("", ".", "..") and "/" not in name and "\0" not in name,
             "invalid registration nonce filename")
    with os.fdopen(os.open(name, _FILE_FLAGS, dir_fd=fd), "rb") as file:
        _require(stat.S_ISREG(os.fstat(file.fileno()).st_mode), "nonce: expected a regular file")
        nonce = file.read(33)
    _require(len(nonce) == 32, "nonce: expected 32 bytes")
    return nonce


def allocation_identity(fd: int, record: CurrentGeneration, *, nonce_name: str,
                        paths: HostPaths = HostPaths(),
                        corroborate_inode_generation: bool = False) -> AllocationSample:
    """Sample aid-1 on an open allocation directory, including its settled nonce."""
    try:
        observation, inode = _observe_chain(fd, record, paths)
        nonce = _registered_nonce(fd, nonce_name)
        witness = None
        if corroborate_inode_generation:
            mapper = _below(paths.dev / "mapper" / ("upms-" + record.name), paths.dev)
            _require(_metadata_csum(mapper, observation.device, observation.filesystem_uuid),
                     "ext4: metadata_csum required for inode generation corroboration")
            witness = directory_object_witness(fd)
        durable = AllocationIdentity("aid-1", observation.filesystem_uuid, observation.protection,
                                     inode, nonce, witness)
        return AllocationSample(durable, observation)
    except (OSError, RuntimeError) as error:
        if isinstance(error, HostUnknown):
            raise
        raise HostUnknown("allocation chain or registration nonce is unreadable") from error


def _marker(raw: bytes) -> tuple[str, str, dict[str, tuple[int, str]]]:
    lines = _lines(raw, "ready")
    _require(len(lines) >= 2 and lines[1].startswith("manifest-sha256 "), "ready: missing manifest digest")
    boot, binding, *lines = lines
    digest = binding.removeprefix("manifest-sha256 ")
    _require(_DIGEST.fullmatch(digest) is not None, "ready: invalid manifest digest")
    generations = {}
    for line in lines:
        fields = line.split(" ")
        _require(len(fields) == 3, "ready: wrong generation-row field count")
        name, generation, fs = fields
        _require(name in ALLOCATIONS and name not in generations, "ready: invalid or duplicate allocation")
        generations[name] = _positive_number(generation), _uuid(fs)
    return _uuid(boot), digest, generations


@contextmanager
def lifecycle_readiness(paths: HostPaths = HostPaths()):
    """Hold the owner's shared lifecycle lock across readiness and caller use."""
    directory = paths.run / "upms-luks"
    with ExitStack() as descriptors:
        try:
            parent = os.open(directory, _DIRECTORY_FLAGS)
            descriptors.callback(os.close, parent)
            info = os.fstat(parent)
            _require(info.st_uid == 0 and not info.st_mode & 0o022, "untrusted lifecycle lock directory")
            lock = os.open("lifecycle.lock", _FILE_FLAGS, dir_fd=parent)
            descriptors.callback(os.close, lock)
            info = os.fstat(lock)
            _require(stat.S_ISREG(info.st_mode) and info.st_uid == 0 and info.st_nlink == 1
                     and stat.S_IMODE(info.st_mode) == 0o644, "untrusted lifecycle lock")
            fcntl.flock(lock, fcntl.LOCK_SH)
            visible = (directory / "lifecycle.lock").lstat()
            _require((info.st_dev, info.st_ino) == (visible.st_dev, visible.st_ino),
                     "lifecycle lock changed while acquiring it")
        except OSError as error:
            raise HostUnknown("lifecycle lock unavailable") from error
        yield _check_readiness(paths)


def check_readiness(paths: HostPaths = HostPaths()) -> tuple[ChainObservation, ...]:
    """Take a diagnostic sample. Use lifecycle_readiness for a protected operation."""
    with lifecycle_readiness(paths) as observations:
        return observations


def _check_readiness(paths: HostPaths) -> tuple[ChainObservation, ...]:
    """Check the current-boot marker against every current allocation and live mount."""
    manifest_path = paths.etc / "upms-luks.d/manifest.tsv"
    marker_path = paths.run / "upms-luks/ready"
    boot_path = paths.proc / "sys/kernel/random/boot_id"
    try:
        current_boot = _uuid(_single_line(boot_path))
        manifest_raw = _owner_file(manifest_path)
        ready_raw = _owner_file(marker_path)
        manifest = parse_manifest(manifest_raw)
        _require(manifest.revision == 6, "ready: owner manifest revision 6 required")
        _require(not manifest.restores, "ready: restore hold")
        _require(manifest.incident is None and not manifest.openings
                 and all(item.boot_id != current_boot for item in manifest.intents),
                 "ready: owner lifecycle or policy incident pending")
        marked_boot, digest, marked = _marker(ready_raw)
        _require(marked_boot == current_boot, "ready: boot ID mismatch")
        expected = {entry.name: (entry.protection.generation, entry.filesystem_uuid)
                    for entry in manifest.current}
        _require(expected.keys() == set(ALLOCATIONS), "ready: incomplete manifest")
        _require(all(entry.preallocated for entry in manifest.current), "ready: unverified preallocation")
        _require(not any(entry.tainted for entry in manifest.current), "ready: tainted current generation")
        _require(digest == hashlib.sha256(manifest_raw).hexdigest(), "ready: manifest digest differs")
        _require(marked == expected, "ready: generation set differs from manifest")
        observed = []
        with ExitStack() as descriptors:
            for entry in manifest.current:
                fd = _open_directory(paths.mounts / entry.name)
                descriptors.callback(os.close, fd)
                observation, _ = _observe_chain(fd, entry, paths)
                observed.append(observation)
            _require(_single_line(boot_path) == current_boot and _owner_file(manifest_path) == manifest_raw
                     and _owner_file(marker_path) == ready_raw, "ready: publication changed during observation")
        return tuple(observed)
    except (OSError, RuntimeError) as error:
        if isinstance(error, HostUnknown):
            raise
        raise HostUnknown("readiness chain is unreadable") from error


def _swap_enabled(paths: HostPaths) -> bool:
    header, *rows = _lines((paths.proc / "swaps").read_bytes(), "swaps")
    _require(header.split() == ["Filename", "Type", "Size", "Used", "Priority"], "swaps: malformed header")
    for row in rows:
        fields = row.split()
        _require(len(fields) == 5, "swaps: wrong field count")
        filename, kind, size, used, priority = fields
        _absolute_path(_decode_mount_field(filename))
        _require(kind in ("file", "partition") and _number(used) <= _positive_number(size)
                 and re.fullmatch(r"-?[0-9]{1,20}", priority) is not None, "swaps: malformed row")
    return bool(rows)


def _hibernation_enabled(paths: HostPaths) -> bool:
    states = _single_line(paths.sys / "power/state").split()
    _require(bool(states) and len(states) == len(set(states)) and
             set(states) <= {"freeze", "standby", "mem", "disk"}, "power/state: unexpected states")
    if "disk" not in states:
        return False
    modes = _single_line(paths.sys / "power/disk").split()
    if modes == ["[disabled]"]:
        return False
    plain = [mode.removeprefix("[").removesuffix("]") for mode in modes]
    _require(len(plain) == len(set(plain)) and set(plain) <= {"platform", "shutdown", "reboot", "suspend", "test_resume"}
             and sum(mode == f"[{value}]" for mode, value in zip(modes, plain)) == 1
             and all(mode in (value, f"[{value}]") for mode, value in zip(modes, plain)),
             "power/disk: unexpected modes")
    return True


def _crash_kernel_loaded(paths: HostPaths) -> bool:
    loaded = _single_line(paths.sys / "kernel/kexec_crash_loaded")
    _require(loaded in ("0", "1"), "kexec_crash_loaded: expected 0 or 1")
    return loaded == "1"


def _dumpable() -> bool:
    prctl = ctypes.CDLL(None, use_errno=True).prctl
    prctl.argtypes = (ctypes.c_int,) + (ctypes.c_ulong,) * 4
    prctl.restype = ctypes.c_int
    flag = prctl(3, 0, 0, 0, 0)  # PR_GET_DUMPABLE
    _require(flag in (0, 1, 2), "prctl: unknown dumpable state")
    return flag != 0


def _core_pattern_is_non_file(paths: HostPaths) -> bool:
    raw = (paths.proc / "sys/kernel/core_pattern").read_bytes()
    _require(raw.endswith(b"\n"), "core_pattern: incomplete input")
    pattern = raw[:-1].decode("ascii", errors="replace")
    return (_CORE_FILE.fullmatch(pattern) is None
            or "/" in pattern and not pattern.startswith("/")
            or pattern.rsplit("/", 1)[-1] in (".", ".."))


def _core_limit_is_nonzero() -> bool:
    return resource.getrlimit(resource.RLIMIT_CORE) != (0, 0)


def sample_memory_policy(paths: HostPaths = HostPaths()) -> dict[str, Status]:
    """Check effective settings without modifying them or accepting secrets."""
    checks = {
        "swap": lambda: _swap_enabled(paths),
        "resume": lambda: _device(_single_line(paths.sys / "power/resume")) != (0, 0),
        "hibernation": lambda: _hibernation_enabled(paths),
        "crash_kernel": lambda: _crash_kernel_loaded(paths),
        "core_pattern": lambda: _core_pattern_is_non_file(paths),
        "dumpable": _dumpable,
        "core_limit": _core_limit_is_nonzero,
    }
    result = {}
    for name, check in checks.items():
        try:
            result[name] = Status.VIOLATION if check() else Status.OK
        except (OSError, HostUnknown, AttributeError, ValueError):
            result[name] = Status.UNKNOWN
    return result


def require_capacity(fd: int, demand: CapacityDemand) -> Availability:
    """Refuse before a writer if its stated bound does not fit this allocation.

    A writer's OSError (including an injected ENOSPC) belongs to that writer.
    """
    _require(type(demand.blocks) is int and type(demand.inodes) is int and type(demand.block_size) is int
             and demand.blocks >= 0 and demand.inodes >= 0 and demand.block_size > 0,
             "capacity: invalid remaining demand")
    try:
        fs = os.fstatvfs(fd)
    except OSError as error:
        raise HostUnknown("capacity: statvfs unavailable") from error
    _require(fs.f_frsize > 0 and 0 <= fs.f_bavail <= fs.f_bfree <= fs.f_blocks
             and 0 <= fs.f_favail <= fs.f_ffree <= fs.f_files,
             "capacity: invalid statvfs counters")
    _require(demand.block_size == fs.f_frsize, "capacity: demand uses the wrong allocation unit")
    available = Availability(fs.f_bavail, fs.f_favail, fs.f_frsize)
    if demand.blocks > available.blocks or demand.inodes > available.inodes:
        raise CapacityBoundExceeded(available, demand)
    return available
