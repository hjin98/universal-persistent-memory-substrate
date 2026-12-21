"""Gate B recovery-copy observations on the existing held namespaces."""

from collections import defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, replace
import fcntl
from hashlib import file_digest, sha256
import os
from pathlib import Path, PurePosixPath
import re
import stat

from . import gateb_lock as locks, gateb_protocol as model
from .bootstrap import SERVICES
from .embedding import TOKENIZER_SHA256
from .gateb_b0d_lock import endpoint_matches
from .gateb_b3_workload import ANCHOR_DATA, ARCHIVE_SELECTION, SOCKET_DIRECTORIES
from .gateb_adapter import CustodyView, HostObservation
from .gateb_ledger import check_supervisor_lifecycle, is_projection_temporary, require
from .gateb_project_quota import ProjectQuota
from .gateb_storage import INSTANCE_PROJECTS
from .ids import is_id
from .objectstore import _STAGED


_FORMS = {
    ".upmsimg": ("custody", "sealed", False),
    ".upmsimg.partial": ("custody", "partial", False),
    ".working": ("custody", "working", False),
    ".staging": ("scratch:decompress", "staging", True),
    ".verify": ("scratch:verify", "destination", True),
    ".stage": ("stage", "destination", True),
    ".diag": ("scratch:diag", "destination", False),
}
_SUFFIXES = "|".join(map(re.escape, _FORMS))
_NAME = re.compile(r"upms-b8-([0-9a-f]{64})-([1-9][0-9]*)(" + _SUFFIXES + ")")
_PG_SOCKET = re.compile(r"\.s\.PGSQL\.([1-9][0-9]{0,4})(\.lock)?")
_ROOTS = frozenset(role for role, _, _ in _FORMS.values())
NONCE_NAMES = (".upms-nonce", ".upms-nonce.tmp")
_PG_DIRECTORIES = frozenset((
    "base", "global", "pg_commit_ts", "pg_dynshmem", "pg_logical", "pg_multixact", "pg_notify",
    "pg_replslot", "pg_serial", "pg_snapshots", "pg_stat", "pg_stat_tmp", "pg_subtrans", "pg_tblspc",
    "pg_twophase", "pg_wal", "pg_xact",
))
_PG_FILES = frozenset(("PG_VERSION", "pg_hba.conf", "pg_ident.conf", "postgresql.auto.conf",
                       "postgresql.conf", "postmaster.opts"))
_LIVE_DIRECTORIES = frozenset(("pg", "keys", "objects", "log"))
_LIVE_OPTIONAL_DIRECTORIES = frozenset(("credentials", "tokenizer", "archive-staging"))
_NON_COPY = {
    "custody": dict.fromkeys(("authority", "journal"), False),
    "stage": {"marker": False},
    **{role: {"lost+found": True} for role in model.PROFILE_SCRATCH},
}
_READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC


def _check_objects(root, names):
    reason = "live_instance_inventory_unproved"
    require(names == {"objects", "staging"}, reason)
    with ExitStack() as held:
        staging = os.open("staging", _READ | os.O_DIRECTORY, dir_fd=root)
        held.callback(os.close, staging)
        for entry in os.listdir(staging):
            require(_STAGED.fullmatch(entry) and _lookup(staging, entry, directory=False), reason)
        objects = os.open("objects", _READ | os.O_DIRECTORY, dir_fd=root)
        held.callback(os.close, objects)
        for name in os.listdir(objects):
            require(re.fullmatch(r"[a-z2-7]{2}", name), reason)
            shard = os.open(name, _READ | os.O_DIRECTORY, dir_fd=objects)
            try:
                for unit in os.listdir(shard):
                    require(is_id(unit) and unit.startswith(name) and _lookup(shard, unit, directory=False), reason)
            finally:
                os.close(shard)


def check_live_inventory(live, pg):
    """Check the stopped live instance layout beneath the role and PGDATA pins."""
    reason = "live_instance_inventory_unproved"
    names = set(os.listdir(live))
    require(_LIVE_DIRECTORIES <= names <= (_LIVE_DIRECTORIES | _LIVE_OPTIONAL_DIRECTORIES
                                          | {"pg.log", *NONCE_NAMES}), reason)
    require(os.path.samestat(os.fstat(pg), os.stat("pg", dir_fd=live, follow_symlinks=False)), reason)
    for name in sorted(names & (_LIVE_DIRECTORIES | _LIVE_OPTIONAL_DIRECTORIES)):
        directory = os.open(name, _READ | os.O_DIRECTORY, dir_fd=live)
        try:
            info = os.fstat(directory)
            require(info.st_uid == os.geteuid() and info.st_dev == os.fstat(live).st_dev
                    and stat.S_IMODE(info.st_mode) == 0o700, reason)
            entries = set(os.listdir(directory))
            if name == "keys":
                require(entries == {"kms.json"}, reason)
                stored = _lookup(directory, "kms.json", directory=False)
                require(stored is not None and stat.S_IMODE(stored.st_mode) == 0o600, reason)
            elif name == "log":
                require(entries == {"local.log"} and _lookup(directory, "local.log", directory=False)
                        is not None, reason)
            elif name == "tokenizer":
                require(entries == {"tokenizer.json"} and _lookup(directory, "tokenizer.json", directory=False)
                        is not None, reason)
                with os.fdopen(os.open("tokenizer.json", _READ, dir_fd=directory), "rb") as content:
                    first = os.fstat(content.fileno())
                    require(file_digest(content, "sha256").hexdigest() == TOKENIZER_SHA256
                            and first.st_ctime_ns == os.fstat(content.fileno()).st_ctime_ns
                            and os.path.samestat(first, os.stat("tokenizer.json", dir_fd=directory,
                                                               follow_symlinks=False)), reason)
            elif name == "credentials":
                require(entries <= {f"{service}.credential" for service in SERVICES}, reason)
                for entry in entries:
                    stored = _lookup(directory, entry, directory=False)
                    require(stored is not None and stat.S_IMODE(stored.st_mode) == 0o600, reason)
            elif name == "objects":
                _check_objects(directory, entries)
            require(os.path.samestat(info, os.stat(name, dir_fd=live, follow_symlinks=False)), reason)
        finally:
            os.close(directory)
    if "pg.log" in names:
        info = _lookup(live, "pg.log", directory=False)
        require(info is not None and info.st_nlink == 1, reason)
    cluster = set(os.listdir(pg))
    require(_PG_DIRECTORIES <= cluster <= _PG_DIRECTORIES | _PG_FILES
            and {"PG_VERSION", "postgresql.conf", "pg_hba.conf"} <= cluster, reason)
    for name in sorted(cluster):
        require(_lookup(pg, name, directory=name in _PG_DIRECTORIES, empty=name == "pg_tblspc")
                is not None, reason)
    require(names == set(os.listdir(live)) and cluster == set(os.listdir(pg)), reason)


def check_live_project(live):
    project = INSTANCE_PROJECTS["live"][0]
    quota = ProjectQuota(live, ioctl=fcntl.ioctl)
    quota.check_tag(live, project)
    quota.check_descendants(live, os.fstat(live).st_dev, project)
    uid = os.geteuid()
    for _, directories, files, parent in os.fwalk(".", dir_fd=live, follow_symlinks=False):
        for name in (*directories, *files):
            info = os.stat(name, dir_fd=parent, follow_symlinks=False)
            require(info.st_uid == uid and (not stat.S_ISREG(info.st_mode) or info.st_blocks * 512 >= info.st_size),
                    "live_instance_inventory_unproved")


@dataclass(frozen=True)
class Copy:
    role: str
    name: str
    kind: str
    attempt: int
    directory: bool = False
    generation: int | None = None


@dataclass(frozen=True)
class Inventory:
    present: tuple[Copy, ...]
    obligations: tuple[Copy, ...]
    source: HostObservation

    def custody_view(self):
        return CustodyView(self.present, self.obligations, False)

    def conflicts(self, role, path, *, generation=None):
        """Identify overlap in this observation without granting removal."""
        path = PurePosixPath(path)
        require(role in _ROOTS and not path.is_absolute() and ".." not in path.parts,
                "recovery_copy_removal_scope_unproved")
        expected = next((scratch.mapping for scratch in self.source.scratches if scratch.role == role), None)
        require(generation == expected, "recovery_copy_removal_generation_unproved")
        return tuple(copy for copy in (*self.present, *self.obligations) if copy.role == role
                     and (path == PurePosixPath(".") or path.parts[0] == copy.name))

    def project(self, observed):
        """Feed only custody and decompression observations to 11i."""
        require(observed is self.source, "recovery_copy_observation_changed")
        residue = tuple((copy.attempt, copy.name) for copy in self.present if copy.role == "custody")
        staging = tuple(copy.attempt for copy in self.present if copy.role == "scratch:decompress")
        return replace(observed, capture_residue=residue,
                       scratches=tuple(replace(slot, capture_staging=staging)
                                       if slot.role == "scratch:decompress" else slot
                                       for slot in observed.scratches))


def _tag(enrollment):
    require(type(enrollment) is str and bool(enrollment), "recovery_copy_enrollment_unproved")
    return sha256(enrollment.encode("utf-8")).hexdigest()


def _basename(name):
    return type(name) is str and name not in ("", ".", "..") and "/" not in name and "\0" not in name


def _reserved_copy_name(role, name):
    return (bool(_NAME.fullmatch(name)) or name.startswith(("upms-b8-", "upgrade-", ".upms-b1-"))
            or name in _OPTION_A_NAMES or name in SOCKET_DIRECTORIES.values()
            or is_projection_temporary(role, name))


def prospective_copies(enrollment, attempt, *, generations):
    """Derive all copy-owner paths from the owner line and INVENTORY scope."""
    require(type(attempt) is int and attempt > 0, "recovery_copy_attempt_unproved")
    require(tuple(generations) == model.PROFILE_SCRATCH
            and all(type(number) is int and number > 0 for number in generations.values()),
            "recovery_copy_generation_unproved")
    stem = f"upms-b8-{_tag(enrollment)}-{attempt}"
    return tuple(Copy(role, stem + suffix, kind, attempt, directory, generations.get(role))
                 for suffix, (role, kind, directory) in _FORMS.items())


def _checked_namespace(acquisition, descriptor_session, endpoint, cutover, lease, *, disposition=False):
    check_supervisor_lifecycle(acquisition)
    endpoint = Path(endpoint)
    require(all(lock.root.is_relative_to(acquisition.root) and lock.actor == "S" and lock.mode == "exclusive"
                and endpoint_matches(acquisition, lock, endpoint, scope)
                for lock, scope in ((cutover, ".cutover"), (lease, ".lease")))
            and cutover.root == lease.root,
            "recovery_copy_namespace_exclusion_unproved")
    cutover.check()
    lease.check()
    require(isinstance(descriptor_session, locks._DescriptorSession), "descriptor_session_unproved")
    descriptor_session.revalidate(acquisition)
    # The B-0b helper owns the revalidated duplicates. Reuse those exact pins.
    pins = descriptor_session.pins
    if disposition:
        require(pins.keys() == set(model.PERSISTENT_ROLES), "recovery_copy_allocation_unavailable")
    else:
        require(_ROOTS <= pins.keys(), "recovery_copy_allocation_unavailable")
    return pins


_OPTION_A_NAMES = frozenset({ANCHOR_DATA, ARCHIVE_SELECTION, SOCKET_DIRECTORIES["anchor"]})
# Set only in a reviewed revision that binds the exact owner record choosing
# SC-R4-1 option (a) and authorizing these inventory rows.
_OPTION_A_OWNER_DECISION_SHA256 = "5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51"


def _classify(role, name, tag):
    if name in _OPTION_A_NAMES:
        require(role == "scratch:verify", "recovery_copy_at_wrong_root")
        # An activation value must name the ratification that authorized these rows.
        require(_OPTION_A_OWNER_DECISION_SHA256 ==
                "5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51",
                "recovery_copy_name_unclassifiable")
    if name in SOCKET_DIRECTORIES.values():
        require(role == "scratch:verify", "recovery_copy_at_wrong_root")
        return Copy(role, name, "postgres-socket", 0, True)
    if name in {ANCHOR_DATA, ARCHIVE_SELECTION}:
        require(role == "scratch:verify", "recovery_copy_at_wrong_root")
        return Copy(role, name, "postgres-scratch", 0, True)
    matched = _NAME.fullmatch(name)
    if matched:
        found, ordinal, suffix = matched.groups()
        expected_role, kind, directory = _FORMS[suffix]
        require(role == expected_role, "recovery_copy_at_wrong_root")
        # int() can refuse an overlong decimal; preserve that as a producer hold.
        try:
            attempt = int(ordinal)
        except ValueError as error:
            raise model.Refused("recovery_copy_name_unclassifiable") from error
        return Copy(role, name, kind, attempt if found == tag else 0, directory)
    if name.startswith("upgrade-"):
        base = name.removeprefix("upgrade-").removesuffix(".partial")
        if base.endswith(".upmsimg") and is_id(base.removesuffix(".upmsimg")):
            require(role == "custody", "recovery_copy_at_wrong_root")
            kind = "legacy-partial" if name.endswith(".partial") else "legacy-sealed"
            return Copy(role, name, kind, 0)
    raise model.Refused("recovery_copy_name_unclassifiable")


def _check_obligation(copy, tag):
    require(_basename(copy.name) and copy.name not in NONCE_NAMES and _NAME.fullmatch(copy.name),
            "recovery_copy_destination_unproved")
    measured = _classify(copy.role, copy.name, tag)
    require(measured.attempt > 0 and replace(measured, generation=copy.generation) == copy,
            "recovery_copy_destination_unproved")


def _lookup(fd, name, *, directory, empty=False, owner=None):
    flags = _READ | (os.O_DIRECTORY if directory else 0)
    try:
        opened = os.open(name, flags, dir_fd=fd)
    except FileNotFoundError:
        return None
    except PermissionError as error:
        raise model.Refused("recovery_copy_unreadable") from error
    try:
        info = os.fstat(opened)
        expected_type = stat.S_ISDIR if directory else stat.S_ISREG
        require(expected_type(info.st_mode) and info.st_dev == os.fstat(fd).st_dev and info.st_nlink > 0
                and info.st_uid in ((os.geteuid(),) if owner is None else owner) and bool(info.st_mode & stat.S_IRUSR)
                and not info.st_mode & 0o022 and (not directory or bool(info.st_mode & stat.S_IXUSR)),
                "recovery_copy_unreadable")
        if empty:
            require(not os.listdir(opened), "recovery_copy_name_unclassifiable")
        require(os.path.samestat(info, os.stat(name, dir_fd=fd, follow_symlinks=False)),
                "recovery_copy_identity_changed")
        return info
    finally:
        os.close(opened)


def _socket_sidecars(fd, name, expected):
    directory = os.open(name, _READ | os.O_DIRECTORY, dir_fd=fd)
    try:
        opened = os.fstat(directory)
        require(os.path.samestat(opened, expected) and opened.st_uid == os.geteuid()
                and stat.S_IMODE(opened.st_mode) == 0o700, "recovery_copy_unreadable")
        names = set(os.listdir(directory))
        ports = set()
        for entry in names:
            match = _PG_SOCKET.fullmatch(entry)
            require(entry == "pg_hba.conf" or match is not None, "recovery_copy_name_unclassifiable")
            if match is not None:
                port = int(match[1])
                require(port <= 65535, "recovery_copy_name_unclassifiable")
                ports.add(port)
            info = os.stat(entry, dir_fd=directory, follow_symlinks=False)
            socket = match is not None and match[2] is None
            expected_mode = stat.S_IFSOCK | 0o700 if socket else stat.S_IFREG | 0o600
            require(info.st_mode == expected_mode and info.st_dev == opened.st_dev
                    and info.st_uid == opened.st_uid and info.st_nlink == 1, "recovery_copy_unreadable")
        require(len(ports) <= 1, "recovery_copy_name_unclassifiable")
        require(names == set(os.listdir(directory)) and os.path.samestat(
            opened, os.stat(name, dir_fd=fd, follow_symlinks=False)), "recovery_copy_inventory_changed")
    finally:
        os.close(directory)


def observe_inventory(acquisition, observed, endpoint, cutover, lease, enrollment, obligations=()):
    """Observe even names whose attempt is absent from the ledger.

    Each root is positively enumerated and each expected name is looked up
    against its pin. A failed scan returns no absence claim to the adapter.
    """
    return _observe_inventory(acquisition, observed, endpoint, cutover, lease, enrollment, obligations,
                              disposition=False)


def observe_disposition_inventory(acquisition, observed, endpoint, cutover, lease, enrollment):
    """Observe the instance roots for a disposition with measured unmapped scratch."""
    return _observe_inventory(acquisition, observed, endpoint, cutover, lease, enrollment, (),
                              disposition=True).project(observed)


def _observe_inventory(acquisition, observed, endpoint, cutover, lease, enrollment, obligations, *, disposition):
    try:
        tag = _tag(enrollment) if enrollment is not None else None
        pins = _checked_namespace(acquisition, observed.descriptor_session, endpoint, cutover, lease,
                                  disposition=disposition)
        roots = model.PERSISTENT_ROLES if disposition else ("stage", "custody")
        for role in roots:
            directories = tuple(item for item in observed.directories if item.role == role)
            require(len(directories) == 1 and directories[0].inode == os.fstat(pins[role][1]).st_ino,
                    "recovery_copy_allocation_unavailable")
        require(tuple(slot.role for slot in observed.scratches) == model.PROFILE_SCRATCH,
                "recovery_copy_allocation_unavailable")
        generations = {}
        for slot in observed.scratches:
            if disposition:
                require(slot.mapping is None and slot.directory is None and slot.capture_staging == (),
                        "recovery_copy_allocation_unavailable")
                continue
            require(type(slot.mapping) is int and slot.mapping > 0 and slot.directory is not None
                    and slot.directory.role == slot.role
                    and slot.directory.inode == os.fstat(pins[slot.role][1]).st_ino,
                    "recovery_copy_allocation_unavailable")
            generations[slot.role] = slot.mapping
        expected = {(copy.role, copy.name): copy for copy in obligations}
        require(len(expected) == len(obligations), "recovery_copy_destination_ambiguous")
        for copy in obligations:
            _check_obligation(copy, tag)
        require(all(generations.get(copy.role) == copy.generation for copy in obligations),
                "recovery_copy_allocation_unavailable")
        copies = []
        links = defaultdict(list)
        for role in sorted(roots if disposition else _ROOTS):
            _, fd = pins[role]
            listed = set(os.listdir(fd))
            for name in sorted(listed | {name for root, name in expected if root == role}):
                if is_projection_temporary(role, name):
                    continue
                if role == "live" and not _reserved_copy_name(role, name):
                    continue
                non_copy = _NON_COPY.get(role, {})
                if name in NONCE_NAMES or name in non_copy:
                    owner = (0, os.geteuid()) if name == "lost+found" else None
                    info = _lookup(fd, name, directory=non_copy.get(name, False),
                                   empty=name in ("lost+found", "pg_tblspc"), owner=owner)
                    require(info is not None, "recovery_copy_inventory_changed")
                    continue
                copy = _classify(role, name, tag)
                info = _lookup(fd, name, directory=copy.directory)
                require((info is not None) == (name in listed), "recovery_copy_inventory_changed")
                if info is not None:
                    if copy.kind == "postgres-socket":
                        _socket_sidecars(fd, name, info)
                        continue
                    if copy.kind == "postgres-scratch":
                        _check_postgres_scratch(fd, info)
                        continue
                    copies.append(replace(copy, generation=generations.get(role)))
                    if not copy.directory:
                        links[info.st_dev, info.st_ino].append((copy, info.st_nlink))
        for aliases in links.values():
            names = {copy.name for copy, _ in aliases if copy.role == "custody"}
            require(all(count == len(aliases) for _, count in aliases)
                    and (len(aliases) == 1 or len(names) == len(aliases) == 2
                         and any(name + ".partial" in names for name in names)),
                    "recovery_copy_alias_ambiguous")
        _checked_namespace(acquisition, observed.descriptor_session, endpoint, cutover, lease,
                           disposition=disposition)
        return Inventory(tuple(copies), tuple(obligations), observed)
    except (OSError, locks.LockUnavailable) as error:
        raise model.Refused("recovery_copy_inventory_unproved") from error


def _check_postgres_scratch(fd, info):
    require(info.st_dev == os.fstat(fd).st_dev and stat.S_IMODE(info.st_mode) == 0o700,
            "recovery_copy_unreadable")


def verify_partial_alias(acquisition, descriptor_session, endpoint, cutover, lease, enrollment, final_name,
                         durable_final_fd, *, settled_selection):
    """Check the namespace precondition for partial cleanup, without unlinking.

    The sealer's exact final-link durability proof supplies the held descriptor.
    A name lookup or equal bytes cannot supply that proof.
    """
    require(settled_selection is False, "recovery_copy_removal_held_by_od5")
    require(durable_final_fd is not None, "recovery_copy_final_durability_unproved")
    require(_basename(final_name), "recovery_copy_name_unclassifiable")
    copy = _classify("custody", final_name, _tag(enrollment))
    require(copy.kind == "sealed" and copy.attempt > 0, "recovery_copy_final_scope_unproved")
    try:
        pins = _checked_namespace(acquisition, descriptor_session, endpoint, cutover, lease)
        _, fd = pins["custody"]
        final = _lookup(fd, final_name, directory=False)
        require(final is not None, "recovery_copy_final_missing")
        held = os.fstat(durable_final_fd)
        require(os.path.samestat(held, final), "recovery_copy_final_identity_changed")
        partial = _lookup(fd, final_name + ".partial", directory=False)
        require(partial is not None and os.path.samestat(held, partial), "recovery_copy_partial_not_redundant")
        _checked_namespace(acquisition, descriptor_session, endpoint, cutover, lease)
    except (OSError, locks.LockUnavailable) as error:
        raise model.Refused("recovery_copy_inventory_unproved") from error
