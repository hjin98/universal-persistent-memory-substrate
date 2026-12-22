"""Read-only Linux observations for the proposed Gate B profile.

These checks are point-in-time. The coordinator must hold the allocation
descriptors and keep the lifecycle lock through the protected operation.
"""

from __future__ import annotations

import ctypes
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, fields as dataclass_fields, replace
from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import stat
import struct
import uuid

from upms import gateb_b0d_lock as successor_lock, gateb_lock, gateb_policy, gateb_project_quota, gateb_scratch
from upms import gateb_storage
from upms.gateb_policy import (
    HostUnknown, Status, _absolute_path, _decode_mount_field, _device, _lines,
    _number, _positive_number, _require, _single_line,
)
from upms.gateb_protocol import Directory, PERSISTENT_ROLES, RETIREMENTS, _record_bytes

ALLOCATIONS = ("instance", "verify", "decompress", "diag")
_UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")
_REQUEST_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}")
_DIGEST = re.compile(r"[0-9a-f]{64}")
_DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
_FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
# Linux asm-generic _IOR('f', 44, struct fsuuid), as on the qualified x86-64 host.
_EXT4_IOC_GETFSUUID = 0x8008662C
# Linux x86-64 FS_IOC_GETVERSION is encoded with sizeof(long); ext4 returns u32.
_FS_IOC_GETVERSION = 0x80087601
# Linux asm-generic _IOR('X', 31, struct fsxattr), as on the x86-64 host.
_FS_IOC_FSGETXATTR = 0x801C581F
_FS_XFLAG_PROJINHERIT = 0x00000200
_FSXATTR = struct.Struct("=I24x")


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
    boot_state: tuple[str, str] | None = None
    enrollment: tuple[str, ...] | None = None
    policy_guard: tuple[bool, str] | None = None
    policy_receipts: tuple[tuple[str, str, str], ...] = ()
    dispositions: tuple[tuple[str, ...], ...] = ()
    replacement: tuple[str, ...] | None = None


@dataclass(frozen=True)
class MountedGeometry:
    blocks: int
    inodes: int
    block_size: int


@dataclass(frozen=True)
class CurrentGeneration:
    protection: ProtectionIdentity
    filesystem_uuid: str
    size_gib: int
    opened_utc: str
    preallocated: bool = False
    tainted: bool = False
    metadata_csum: bool = False
    mounted_geometry: MountedGeometry | None = None
    storage_root_inode: int | None = None
    scratch_scopes: dict | None = None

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
        """Compare a registered aid-1 with an owner-qualified inode generation."""
        return (self.schema == "aid-1" and self.object_witness is not None
                and self.object_witness.provider == "ext4-inode-generation"
                and 0 <= self.object_witness.value < 2**32 and self == other)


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
    mounted_geometry: MountedGeometry | None = None
    scratch_scopes: dict | None = None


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

    @property
    def bytes(self) -> int:
        return self.blocks * self.block_size


@dataclass(frozen=True)
class _Mount:
    mount_id: int
    device: tuple[int, int]
    root: str
    target: str
    filesystem: str
    source: str
    shared: bool = False


def _uuid(value: str) -> str:
    _require(_UUID.fullmatch(value) is not None, "expected canonical UUID")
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


def _replacement_directory(obj: dict) -> bool:
    if (type(obj["inode"]) is not int or obj["inode"] <= 0
            or type(obj["inode_generation"]) is not int or obj["inode_generation"] < 0
            or any(type(obj[name]) is not str for name in obj if name not in ("inode", "inode_generation"))):
        return False
    return bool(_UUID.fullmatch(obj["filesystem"]) and _DIGEST.fullmatch(obj["object_id"])
                and obj["protection"] == "luks2" and obj["protection_identity"]
                and obj["protection_identity"].isprintable()
                and (not obj["system_identifier"] or re.fullmatch(r"[1-9][0-9]*", obj["system_identifier"]))
                and not obj["temporary"] and not obj["final"])


def parse_manifest(raw: bytes) -> Manifest:
    """Read whole manifest revisions 3–8 without skipping malformed rows."""
    lines = _lines(raw, "manifest")
    revision = {"format\t4": 4, "format\t5": 5, "format\t6": 6, "format\t7": 7, "format\t8": 8}.get(lines[0], 3)
    current = {}
    retired = {}
    completions = {}
    restores = []
    openings = {}
    intents = {}
    incident = None
    boot_state = enrollment = policy_guard = replacement = None
    receipts, dispositions = {}, {}
    seen_uuids = set()
    backing_paths = set()
    for line in lines[1:] if revision >= 4 else lines:
        tag, *fields = line.split("\t")
        if revision == 8:
            numeric = {"cur": (1, 6), "ret": (1,), "opening": (1,), "incident": range(2, len(fields), 2),
                       "done": (2, 4), "intent": (2, 4), "restore": (0,), "disposition": (1, 3)}
            for index in numeric.get(tag, ()):
                if index < len(fields):
                    value = fields[index].removesuffix("G") if tag == "cur" and index == 6 else fields[index]
                    _require(str(_number(value)) == value, "manifest: noncanonical decimal number")
        if tag == "cur":
            expected = 11 if revision >= 7 else 10 if revision >= 4 else 8
            _require(len(fields) == expected, "manifest: wrong current-row field count")
            name, gen, kind, luks, fs, backing, size, opened = fields[:8]
            preallocated = revision >= 4 and _manifest_flag(fields[8], "preallocation")
            tainted = revision >= 4 and _manifest_flag(fields[9], "taint")
            metadata_csum = revision >= 7 and _manifest_flag(fields[10], "metadata_csum")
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
                                              opened, preallocated, tainted, metadata_csum)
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
            if revision == 8:
                roles = tuple(role for role, _ in affected)
                _require(roles == tuple(role for role in ALLOCATIONS[1:] if role in roles),
                         "manifest: invalid or unordered incident roles")
            incident = PolicyIncident(fields[0], affected)
            continue
        elif revision >= 4 and tag in ("done", "intent"):
            _require(tag == "done" or revision >= 5, "manifest: unexpected intent")
            _require(len(fields) == 8, "manifest: wrong completion field count")
            request, row_enrollment, attempt, name, gen, fs, digest, boot = fields
            target = completions if tag == "done" else intents
            _require(request not in target, "manifest: duplicate request record")
            if revision >= 5:
                target[request] = RetirementCompletion(*_request_fields(fields[:7]), _uuid(boot))
            else:
                _require(all(_REQUEST_ID.fullmatch(value) for value in (request, row_enrollment, attempt))
                         and name in ALLOCATIONS[1:] and _DIGEST.fullmatch(digest), "manifest: invalid completion")
                target[request] = RetirementCompletion(request, row_enrollment, attempt, name, _positive_number(gen),
                                                        _uuid(fs), digest, _uuid(boot))
            continue
        elif revision == 8 and tag == "boot_state":
            _require(boot_state is None and len(fields) == 2 and fields[1] in ("ready", "booting"),
                     "manifest: invalid or duplicate boot state")
            boot_state = _uuid(fields[0]), fields[1]
            continue
        elif revision == 8 and tag == "enrollment":
            _require(enrollment is None and len(fields) == 5, "manifest: duplicate or invalid enrollment")
            instance, identity, slot, digest, status = fields
            _require(all(_REQUEST_ID.fullmatch(value) for value in (instance, identity))
                     and _absolute_path(slot) != "/" and _DIGEST.fullmatch(digest)
                     and status in ("pending", "active", "terminal"), "manifest: invalid enrollment scope")
            enrollment = tuple(fields)
            continue
        elif revision == 8 and tag == "policy_guard":
            _require(policy_guard is None and len(fields) == 2, "manifest: invalid policy guard")
            active = _manifest_flag(fields[0], "policy guard")
            _require((_REQUEST_ID.fullmatch(fields[1]) and fields[1] != "-") if active else fields[1] == "-",
                     "manifest: invalid policy incident identity")
            policy_guard = active, fields[1]
            continue
        elif revision == 8 and tag == "policy_receipt":
            _require(len(fields) == 3, "manifest: invalid policy receipt")
            digest, identity, origin = fields
            _require(_DIGEST.fullmatch(digest) and _REQUEST_ID.fullmatch(identity)
                     and origin in ("owner_tool", "supervisor") and identity not in receipts
                     and all(digest != receipt[0] for receipt in receipts.values()),
                     "manifest: invalid or repeated policy receipt")
            receipts[identity] = tuple(fields)
            continue
        elif revision == 8 and tag == "disposition":
            _require(len(fields) == 10, "manifest: invalid disposition")
            enrolled, attempt, role, number, fs, taint, request, removal, incident_id, proof = fields
            ref = _number(attempt), role, _positive_number(number)
            _require(ref not in dispositions and role in ALLOCATIONS[1:]
                     and (enrolled == "-" or _REQUEST_ID.fullmatch(enrolled))
                     and (request == "-" or _DIGEST.fullmatch(request))
                     and (removal == "mapping-unavailable" or _DIGEST.fullmatch(removal))
                     and (incident_id == "-" or _REQUEST_ID.fullmatch(incident_id))
                     and _DIGEST.fullmatch(proof), "manifest: invalid or duplicate disposition")
            _uuid(fs)
            _manifest_flag(taint, "disposition taint")
            dispositions[ref] = tuple(fields)
            continue
        elif revision == 8 and tag == "replacement":
            _require(replacement is None and len(fields) == 4, "manifest: invalid replacement")
            enrolled, release, scope, proof = fields
            try:
                objects = json.loads(scope)
                schema = {item.name for item in dataclass_fields(Directory)}
                _require(type(objects) is list and bool(objects)
                         and all(type(obj) is dict and obj.keys() == schema for obj in objects)
                         and _record_bytes(objects).decode("ascii") == scope, "manifest: invalid replacement scope")
            except (ValueError, TypeError) as error:
                raise HostUnknown("manifest: invalid replacement scope") from error
            roles = tuple(obj["role"] for obj in objects)
            _require(roles == tuple(role for role in PERSISTENT_ROLES if role in roles)
                     and all(_replacement_directory(obj) for obj in objects),
                     "manifest: invalid replacement directory")
            _require(_REQUEST_ID.fullmatch(enrolled) and _DIGEST.fullmatch(release)
                     and _DIGEST.fullmatch(proof), "manifest: invalid replacement identity")
            replacement = tuple(fields)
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
    if revision == 8:
        _require(boot_state is not None and policy_guard is not None, "manifest: missing boot state or policy guard")
        _require(not policy_guard[0] or incident is not None and policy_guard[1] == incident.identity,
                 "manifest: policy guard differs from incident")
        for (attempt, role, generation), row in dispositions.items():
            item = retired.get((role, generation))
            _require(item is not None and item.filesystem_uuid == row[4]
                     and (row[5] == "yes") == item.tainted
                     and row[0] == (enrollment[1] if enrollment else "-")
                     and (attempt != 0 or item.tainted and row[6:8] == ("-", "mapping-unavailable")),
                     "manifest: disposition differs from generation or enrollment")
        _require(replacement is None or enrollment is not None and replacement[0] == enrollment[1],
                 "manifest: replacement enrollment differs")
    return Manifest(tuple(current.values()), tuple(retired.values()), revision,
                    tuple(completions.values()), tuple(restores), tuple(openings.values()),
                    tuple(intents.values()), incident, boot_state, enrollment, policy_guard,
                    tuple(receipts.values()), tuple(dispositions.values()), replacement)


def _owner_file(path: Path, *, optional=False, limit=None) -> bytes | None:
    try:
        with ExitStack() as held:
            parent = None
            name = path
            if limit is not None:
                parent = os.open(path.parent, _DIRECTORY_FLAGS)
                held.callback(os.close, parent)
                name = path.name
                before = os.stat(name, dir_fd=parent, follow_symlinks=False)
                _require(stat.S_ISREG(before.st_mode), f"{path.name}: expected a regular file")
            file = held.enter_context(os.fdopen(os.open(name, _FILE_FLAGS, dir_fd=parent), "rb"))
            info = os.fstat(file.fileno())
            _require(stat.S_ISREG(info.st_mode) and info.st_uid == 0
                     and bool(info.st_mode & stat.S_IROTH) and not info.st_mode & 0o022,
                     f"{path.name}: expected a world-readable root-owned regular file")
            if limit is None:
                return file.read()
            _require(os.path.samestat(before, info) and info.st_nlink == 1 and stat.S_IMODE(info.st_mode) == 0o644,
                     f"{path.name}: untrusted storage file")
            raw = file.read(limit + 1)
            _require(len(raw) <= limit, f"{path.name}: oversized storage file")
            return raw
    except OSError as error:
        if optional and isinstance(error, FileNotFoundError):
            return None
        raise HostUnknown(f"{path.name}: unreadable owner file") from error


def bind_storage(manifest, raw, *, fixture=False):
    if raw is None:
        return manifest  # Legacy readiness carries no geometry or PREPARE authority.
    _require(manifest.revision == 8 and manifest.boot_state is not None
             and manifest.boot_state[1] == "ready", "ready: storage outside settled owner generation")
    try:
        rows = tuple((entry.name, entry.protection.generation, entry.filesystem_uuid)
                     for entry in manifest.current)
        evidence = gateb_storage.load_record(raw, manifest.boot_state[0], rows, fixture=fixture)
    except (ValueError, KeyError, TypeError) as error:
        raise HostUnknown(str(error)) from error
    return replace(manifest, current=tuple(
        replace(entry, mounted_geometry=MountedGeometry(*evidence[entry.name]["geometry"]),
                storage_root_inode=evidence[entry.name]["root_inode"],
                scratch_scopes=evidence[entry.name]["projects"] if entry.name in gateb_scratch.SCOPES else None)
        for entry in manifest.current))


def read_storage(acquisition, directory, manifest):
    if manifest.revision != 8 or manifest.boot_state is None or manifest.boot_state[1] != "ready":
        return None
    try:
        return gateb_lock.read_owner_file(acquisition, directory / gateb_storage.RECORD,
                                         limit=gateb_storage.RECORD_MAX_BYTES)
    except FileNotFoundError:
        return None


def read_manifest(paths: HostPaths = HostPaths()) -> Manifest:
    directory = paths.etc / "upms-luks.d"
    manifest = parse_manifest(_owner_file(directory / "manifest.tsv"))
    if manifest.revision != 8 or manifest.boot_state is None or manifest.boot_state[1] != "ready":
        return manifest
    if _uuid(_single_line(paths.proc / "sys/kernel/random/boot_id")) != manifest.boot_state[0]:
        return manifest
    raw = _owner_file(directory / gateb_storage.RECORD, optional=True, limit=gateb_storage.RECORD_MAX_BYTES)
    return bind_storage(manifest, raw, fixture=paths.etc != Path("/etc"))


def _mounts(path: Path, descriptor_id: int, target: str | None,
            device: tuple[int, int] | None) -> dict[int, _Mount]:
    mounts = {}
    for raw_line in path.read_bytes().splitlines(keepends=True):
        # Scan only the fixed identity and target fields before parsing a row.
        # Unrelated filesystems can report roots that are not pathnames.
        scan = raw_line.split(None, 5)
        matches_id = bool(scan and re.fullmatch(rb"[0-9]+", scan[0])
                          and scan[0].lstrip(b"0") == str(descriptor_id).encode("ascii"))
        candidate = (_decode_mount_field(os.fsdecode(scan[4]), strict=False) if len(scan) >= 5 else "")
        matches_device = (device is not None and len(scan) >= 3
                          and scan[2] == f"{device[0]}:{device[1]}".encode("ascii"))
        matches_target = target is not None and (candidate == target or candidate.startswith(target + "/"))
        if not (matches_id or matches_device or matches_target):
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
        propagation = set()
        for tag in left[6:]:
            key, colon, value = tag.partition(":")
            if key in ("shared", "master", "propagate_from"):
                _positive_number(value)
                _require(key not in propagation, "mountinfo: duplicate propagation field")
                propagation.add(key)
            else:
                _require(re.fullmatch(r"[a-z_]+", key) is not None and (not colon or bool(value)),
                         "mountinfo: malformed optional field")
        mounts[mount_id] = _Mount(mount_id, _device(left[2]),
                                  _absolute_path(_decode_mount_field(left[3])),
                                  _absolute_path(_decode_mount_field(left[4])),
                                  right[0], _decode_mount_field(right[1]), "shared" in propagation)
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
        _require(record.storage_root_inode is None or _descriptor_stat(visible).st_ino == record.storage_root_inode,
                 "mountinfo: storage generation root inode differs")
        _require(_mount_id(visible, paths) == mount_id, "mountinfo: allocation mount is not visible")
    finally:
        os.close(visible)
    fs = _ext4_uuid(fd)
    _require(fs == record.filesystem_uuid, "filesystem UUID differs from manifest")
    return ChainObservation(fs, protection, device, mount_id, record.mounted_geometry, record.scratch_scopes), info.st_ino


def _scope_quota(fd):
    return gateb_project_quota.ProjectQuota(fd)


def _scope_statvfs(quota, fd):
    return os.fstatvfs(fd)


@contextmanager
def storage_scope_fds(fd, record, paths):
    quota = _scope_quota(fd)
    owner = os.fstat(fd)
    scopes = gateb_scratch.SCOPES[record.protection.allocation]
    with ExitStack() as held:
        descriptors = {}
        try:
            quota.check_scratch_mount()
            geometry = _scope_statvfs(quota, fd)
            physical = geometry.f_blocks, geometry.f_files, geometry.f_frsize
            for scope in scopes:
                row = record.scratch_scopes[scope.name]
                _require((row["uid"], row["gid"]) == (owner.st_uid, owner.st_gid), "scratch scope owner differs")
                scope_fd = quota.open_scope(scope.name, row, mount_id=lambda pin: _mount_id(pin, paths),
                                            inode_generation=lambda pin: directory_object_witness(pin).value)
                held.callback(os.close, scope_fd)
                gateb_project_quota.scope_view(_scope_statvfs(quota, scope_fd), physical, row)
                descriptors[scope] = scope_fd
        except (OSError, ValueError) as error:
            raise HostUnknown(str(error)) from error
        yield descriptors


def _registered_nonce(fd: int, name: str) -> bytes:
    _require(name not in ("", ".", "..") and "/" not in name and "\0" not in name,
             "invalid registration nonce filename")
    with os.fdopen(os.open(name, _FILE_FLAGS, dir_fd=fd), "rb") as file:
        _require(stat.S_ISREG(os.fstat(file.fileno()).st_mode), "nonce: expected a regular file")
        nonce = file.read(33)
    _require(len(nonce) == 32, "nonce: expected 32 bytes")
    return nonce


def allocation_identity(fd: int, record: CurrentGeneration, *, nonce_name: str,
                        paths: HostPaths = HostPaths()) -> AllocationSample:
    """Sample aid-1 on an open allocation directory, including its settled nonce."""
    try:
        observation, inode = _observe_chain(fd, record, paths)
        nonce = _registered_nonce(fd, nonce_name)
        _require(record.metadata_csum, "ext4: owner-measured metadata_csum required for inode generation")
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


def _serials(raw: bytes, manifest: Manifest) -> None:
    lines = _lines(raw, "serials")
    _require(lines[0] == "format\t8", "serials: wrong revision")
    generations = (*manifest.current, *manifest.retired, *manifest.openings)
    expected = [f"generation_serial\t{name}\t{1 + sum(item.name == name for item in generations)}"
                for name in ALLOCATIONS[1:]]
    expected.append(f"restore_serial\t{len(manifest.restores)}")
    _require(lines[1:] == expected, "serials: generation or restore history missing")


@contextmanager
def lifecycle_acquisition(paths: HostPaths = HostPaths(), *, fixture=False, actor="H", blocking=True):
    """Acquire H's lifecycle lock independently of readiness."""
    with ExitStack() as held:
        try:
            root = paths.run.parent
            owner = (os.geteuid(), os.getegid()) if fixture else (0, 0)
            verifier = lambda lock, marker: _verify_readiness(paths, lock, marker)
            legacy = paths.run / "upms-luks/lifecycle.lock"
            if legacy.lstat().st_mode & 0o777 == 0:
                namespace = successor_lock.Namespace.observe(root, owner_uid=owner[0], owner_gid=owner[1])
                acquisition = held.enter_context(successor_lock.acquire(
                    namespace, scope="lifecycle", actor=actor, mode="shared", verifier=verifier))
            else:
                acquisition = held.enter_context(gateb_lock.acquire(
                    root, actor=actor, fixture=fixture, blocking=blocking, verifier=verifier))
        except OSError as error:
            raise HostUnknown("lifecycle lock unavailable") from error
        except (gateb_lock.LockUnavailable, successor_lock.Held) as error:
            raise HostUnknown(str(error)) from error
        yield acquisition


observe_readiness = successor_lock.observe_readiness


@contextmanager
def lifecycle_readiness(paths: HostPaths = HostPaths()):
    """Hold the owner's shared lifecycle lock across readiness and caller use."""
    with lifecycle_acquisition(paths) as acquisition:
        observation = observe_readiness(acquisition)
        try:
            projection = observation.projection
        except gateb_lock.LockUnavailable:
            raise HostUnknown(observation.reason) from None
        _require(projection is not None, "ready: unreadable owner file (absent)")
        yield observation.observations


def check_readiness(paths: HostPaths = HostPaths()) -> tuple[ChainObservation, ...]:
    """Take a diagnostic sample. Use lifecycle_readiness for a protected operation."""
    with lifecycle_readiness(paths) as observations:
        return observations


def _verify_readiness(paths, acquisition, marker):
    manifest_path = paths.etc / "upms-luks.d/manifest.tsv"
    boot_path = paths.proc / "sys/kernel/random/boot_id"
    serial_path = manifest_path.with_name("serials.tsv")
    current_boot = _uuid(_single_line(boot_path))
    # Keep the revision 7 marker/digest reader for legacy consumers.
    manifest_raw = gateb_lock.read_owner_file(acquisition, manifest_path)
    manifest = parse_manifest(manifest_raw)
    _require(manifest.revision >= 7, "ready: owner manifest revision 7 required")
    _require(not manifest.restores, "ready: restore hold")
    _require(manifest.incident is None and not manifest.openings
             and not (manifest.intents if manifest.revision == 8 else
                      any(item.boot_id == current_boot for item in manifest.intents)),
             "ready: owner lifecycle or policy incident pending")
    expected = {entry.name: (entry.protection.generation, entry.filesystem_uuid)
                for entry in manifest.current}
    _require(expected.keys() == set(ALLOCATIONS), "ready: incomplete manifest")
    _require(all(entry.preallocated for entry in manifest.current), "ready: unverified preallocation")
    _require(all(entry.metadata_csum for entry in manifest.current), "ready: unverified metadata_csum")
    _require(not any(entry.tainted for entry in manifest.current), "ready: tainted current generation")
    rows = tuple((name, *expected[name]) for name in ALLOCATIONS)
    if manifest.revision == 7:
        marked_boot, digest, marked = _marker(marker)
        _require(marked_boot == current_boot, "ready: boot ID mismatch")
        _require(digest == hashlib.sha256(manifest_raw).hexdigest(), "ready: manifest digest differs")
        _require(marked == expected, "ready: generation set differs from manifest")
    else:
        gateb_lock.check_owner_publication(acquisition, manifest_path.parent)
        serial_raw = gateb_lock.read_owner_file(acquisition, serial_path)
        _serials(serial_raw, manifest)
        _require(manifest.boot_state == (current_boot, "ready"), "ready: boot state differs")
        _require(marker == gateb_lock.readiness_bytes(current_boot, rows), "ready: generation set differs from manifest")
    storage_raw = read_storage(acquisition, manifest_path.parent, manifest)
    manifest = bind_storage(manifest, storage_raw, fixture=acquisition.root != Path("/"))
    with ExitStack() as descriptors:
        observed = []
        for entry in manifest.current:
            fd = _open_directory(paths.mounts / entry.name)
            descriptors.callback(os.close, fd)
            physical = entry
            if manifest.revision == 8:
                backing = acquisition.root / entry.protection.backing_path.lstrip("/")
                physical = replace(entry, protection=replace(entry.protection, backing_path=str(backing)))
            observation, _ = _observe_chain(fd, physical, paths)
            if entry.scratch_scopes is not None:
                with storage_scope_fds(fd, entry, paths):
                    pass
            observed.append(observation)
        _require(_single_line(boot_path) == current_boot
                 and gateb_lock.read_owner_file(acquisition, manifest_path) == manifest_raw
                 and (manifest.revision == 7 or gateb_lock.read_owner_file(acquisition, serial_path) == serial_raw)
                 and read_storage(acquisition, manifest_path.parent, manifest) == storage_raw,
                 "ready: publication changed during observation")
        if manifest.revision == 8:
            gateb_lock.check_owner_publication(acquisition, manifest_path.parent)
    return current_boot, rows, observed


def _dumpable() -> bool:
    prctl = ctypes.CDLL(None, use_errno=True).prctl
    prctl.argtypes = (ctypes.c_int,) + (ctypes.c_ulong,) * 4
    prctl.restype = ctypes.c_int
    flag = prctl(3, 0, 0, 0, 0)  # PR_GET_DUMPABLE
    _require(flag in (0, 1, 2), "prctl: unknown dumpable state")
    return flag != 0


def _core_limit_is_nonzero() -> bool:
    return resource.getrlimit(resource.RLIMIT_CORE) != (0, 0)


def sample_memory_policy(paths: HostPaths = HostPaths()) -> dict[str, Status]:
    """Check effective settings without modifying them or accepting secrets."""
    return gateb_policy.sample_memory_policy(paths.proc, paths.sys, local_checks=(
        ("dumpable", _dumpable), ("core_limit", _core_limit_is_nonzero),
    ))


def allocation_availability(fd: int, chain: ChainObservation, paths: HostPaths) -> Availability:
    """Read capacity from the held root of the generation proved by readiness."""
    geometry = chain.mounted_geometry
    _require(geometry is not None, "capacity: mounted geometry unbound")
    target = paths.mounts / chain.protection.allocation
    with ExitStack() as held:
        visible = _open_directory(target)
        held.callback(os.close, visible)
        info = _descriptor_stat(fd)
        _require(os.path.samestat(info, _descriptor_stat(visible))
                 and info.st_dev == os.makedev(*chain.device)
                 and _mount_id(fd, paths) == chain.mount_id
                 and _mount_id(visible, paths) == chain.mount_id,
                 "capacity: allocation mount root unproved")
        return physical_availability(fd, geometry=geometry)


def physical_availability(fd: int, *, geometry: MountedGeometry | None = None) -> Availability:
    """Read physical counters from a pinned allocation root or external ledger parent."""
    value = bytearray(_FSXATTR.size)
    try:
        result = fcntl.ioctl(fd, _FS_IOC_FSGETXATTR, value)
    except OSError as error:
        raise HostUnknown("capacity: project inheritance unreadable") from error
    _require(result == 0, "capacity: project inheritance unreadable")
    flags, = _FSXATTR.unpack(value)
    _require(not flags & _FS_XFLAG_PROJINHERIT, "capacity: project inheritance set")
    try:
        fs = os.fstatvfs(fd)
    except OSError as error:
        raise HostUnknown("capacity: statvfs unavailable") from error
    _require(fs.f_frsize > 0 and 0 <= fs.f_bavail <= fs.f_bfree <= fs.f_blocks
             and 0 <= fs.f_favail <= fs.f_ffree <= fs.f_files,
             "capacity: invalid statvfs counters")
    _require(geometry is None or geometry == MountedGeometry(fs.f_blocks, fs.f_files, fs.f_frsize),
             "capacity: mounted geometry differs")
    return Availability(fs.f_bavail, fs.f_favail, fs.f_frsize)


def require_capacity(available: Availability, demand: CapacityDemand) -> Availability:
    """Refuse before a writer if its remaining demand exceeds this sample."""
    _require(type(demand.blocks) is int and type(demand.inodes) is int and type(demand.block_size) is int
             and demand.blocks >= 0 and demand.inodes >= 0 and demand.block_size > 0,
             "capacity: invalid remaining demand")
    _require(demand.block_size == available.block_size, "capacity: demand uses the wrong allocation unit")
    if demand.blocks * demand.block_size > available.bytes or demand.inodes > available.inodes:
        raise CapacityBoundExceeded(available, demand)
    return available
