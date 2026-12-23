"""Gate B recovery-copy observations on the existing held namespaces."""

from collections import defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, replace
import fcntl
from functools import partial
from hashlib import sha256
import errno
import os
from pathlib import Path, PurePosixPath
import re
import stat

from . import gateb_lock as locks, gateb_protocol as model
from .gateb_b0d_lock import endpoint_matches
from .gateb_b3_workload import ANCHOR_DATA, ARCHIVE_SELECTION, SOCKET_DIRECTORIES
from .gateb_adapter import CustodyView, HostObservation
from .gateb_ledger import check_supervisor_lifecycle, is_projection_temporary, require
from .gateb_project_quota import ProjectQuota
from .gateb_scratch import COPY_STEM_PATTERN, SCOPES, option_a_enabled
from .gateb_storage import INSTANCE_PROJECTS
from .ids import is_id
from .instance_layout import NONCE_NAMES, READ as _READ, lookup, resident_use, sparse_segments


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
_NAME = re.compile(COPY_STEM_PATTERN + "(" + _SUFFIXES + ")")
_PG_SOCKET = re.compile(r"\.s\.PGSQL\.([1-9][0-9]{0,4})(\.lock)?")
_ROOTS = frozenset(role for role, _, _ in _FORMS.values())
_NON_COPY = {
    "custody": dict.fromkeys(("authority", "journal"), False),
    "stage": {"marker": False},
    **{role: {"lost+found": True} for role in model.PROFILE_SCRATCH},
}
_lookup = partial(lookup, refused=model.Refused)


def check_live_project(live, pg):
    project = INSTANCE_PROJECTS["live"][0]
    quota = ProjectQuota(live, ioctl=fcntl.ioctl)
    quota.check_tag(live, project)
    sparse = sparse_segments(pg, os.geteuid())
    resident_use(live, pg, os.geteuid(), sparse)
    quota.check_descendants(live, os.fstat(live).st_dev, project)
    require(sparse_segments(pg, os.geteuid()) == sparse, "live_instance_inventory_unproved")


@dataclass(frozen=True)
class Copy:
    role: str
    name: str
    kind: str
    attempt: int
    directory: bool = False
    generation: int | None = None
    scope: str | None = None

    @property
    def path(self):
        return PurePosixPath(self.scope, self.name) if self.scope is not None else PurePosixPath(self.name)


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
                     and (path.is_relative_to(copy.path) or copy.path.is_relative_to(path)))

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
    return tuple(Copy(role, stem + suffix, kind, attempt, directory, generations.get(role),
                      _scope_name(role, stem + suffix))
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


def _scope_name(role, name):
    return next((scope.name for scope in SCOPES.get(role.removeprefix("scratch:"), ())
                 if name in scope.directories + scope.option_a_directories
                 or scope.copy_suffix and name.endswith(scope.copy_suffix)), None)


def _classify(role, name, tag):
    if name in _OPTION_A_NAMES:
        require(role == "scratch:verify", "recovery_copy_at_wrong_root")
        require(option_a_enabled(), "recovery_copy_name_unclassifiable")
    if name in SOCKET_DIRECTORIES.values():
        require(role == "scratch:verify", "recovery_copy_at_wrong_root")
        return Copy(role, name, "postgres-socket", 0, True, scope=_scope_name(role, name))
    if name in {ANCHOR_DATA, ARCHIVE_SELECTION}:
        require(role == "scratch:verify", "recovery_copy_at_wrong_root")
        return Copy(role, name, "postgres-scratch", 0, True, scope=_scope_name(role, name))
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
        return Copy(role, name, kind, attempt if found == tag else 0, directory, scope=_scope_name(role, name))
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
            require(not _reserved_copy_name("scratch:verify", entry), "recovery_copy_at_wrong_root")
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


def _check_nested_names(role, parent, name, expected, *, changing=False):
    # Only ordinary descendants of the two mutable trees can disappear.
    # The declared tree itself and copy directories use the strict walk.
    opened = os.open(name, _READ | os.O_DIRECTORY, dir_fd=parent)
    try:
        require(os.path.samestat(os.fstat(opened), expected), "recovery_copy_inventory_changed")
        _walk_nested_names(role, opened, changing)
    finally:
        os.close(opened)


def _walk_nested_names(role, fd, changing):
    for child in os.listdir(fd):
        require(not (_reserved_copy_name(role, child) or _PG_SOCKET.fullmatch(child)),
                "recovery_copy_at_wrong_root")
        for _ in range(3):
            try:
                info = os.stat(child, dir_fd=fd, follow_symlinks=False)
            except FileNotFoundError:
                if not changing:
                    raise
                break
            if not stat.S_ISDIR(info.st_mode):
                break
            try:
                directory = os.open(child, _READ | os.O_DIRECTORY, dir_fd=fd)
            except OSError as error:
                if not changing or error.errno not in {errno.ENOENT, errno.ENOTDIR}:
                    raise
                continue
            try:
                if os.path.samestat(os.fstat(directory), info):
                    _walk_nested_names(role, directory, changing)
                    break
                require(changing, "recovery_copy_inventory_changed")
            finally:
                os.close(directory)
        else:
            raise model.Refused("recovery_copy_inventory_changed")


def observe_inventory(acquisition, observed, endpoint, cutover, lease, enrollment, obligations=(), *,
                      open_scopes=None):
    """Observe even names whose attempt is absent from the ledger.

    Each root is positively enumerated and each expected name is looked up
    against its pin. A failed scan returns no absence claim to the adapter.
    """
    return _observe_inventory(acquisition, observed, endpoint, cutover, lease, enrollment, obligations,
                              disposition=False, open_scopes=open_scopes)


def observe_disposition_inventory(acquisition, observed, endpoint, cutover, lease, enrollment):
    """Observe the instance roots for a disposition with measured unmapped scratch."""
    return _observe_inventory(acquisition, observed, endpoint, cutover, lease, enrollment, (),
                              disposition=True).project(observed)


def _observe_inventory(acquisition, observed, endpoint, cutover, lease, enrollment, obligations, *, disposition,
                       open_scopes=None):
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
        expected = {(copy.role, copy.scope, copy.name): copy for copy in obligations}
        require(len(expected) == len(obligations), "recovery_copy_destination_ambiguous")
        for copy in obligations:
            _check_obligation(copy, tag)
        require(all(generations.get(copy.role) == copy.generation for copy in obligations),
                "recovery_copy_allocation_unavailable")
        copies = []
        links = defaultdict(list)
        def inspect(role, fd, *, scope=None, children=()):
            listed = set(os.listdir(fd))
            require(set(children) <= listed, "recovery_copy_inventory_unproved")
            listed.difference_update(children)
            legacy = scope is None and not children
            names = {name for root, place, name in expected if root == role and (legacy or place == scope)}
            for name in sorted(listed | names):
                if is_projection_temporary(role, name):
                    continue
                if role == "live" and not _reserved_copy_name(role, name):
                    continue
                non_copy = _NON_COPY.get(role, {})
                if scope is None and (name in NONCE_NAMES or name in non_copy):
                    owner = (0, os.geteuid()) if name == "lost+found" else None
                    info = _lookup(fd, name, directory=non_copy.get(name, False),
                                   empty=name in ("lost+found", "pg_tblspc"), owner=owner)
                    require(info is not None, "recovery_copy_inventory_changed")
                    continue
                if role in model.PROFILE_SCRATCH and (name == "pg_hba.conf" or _PG_SOCKET.fullmatch(name)):
                    raise model.Refused("recovery_copy_at_wrong_root")
                copy = _classify(role, name, tag)
                require(legacy or copy.scope == scope, "recovery_copy_at_wrong_root")
                info = _lookup(fd, name, directory=copy.directory)
                require((info is not None) == (name in listed), "recovery_copy_inventory_changed")
                if info is not None:
                    if copy.kind == "postgres-socket":
                        _socket_sidecars(fd, name, info)
                        continue
                    if copy.kind == "postgres-scratch":
                        _check_postgres_scratch(fd, info)
                        if scope is not None:
                            _check_nested_names(role, fd, name, info, changing=True)
                        continue
                    if scope is not None and copy.directory:
                        _check_nested_names(role, fd, name, info)
                    copies.append(replace(copy, generation=generations.get(role)))
                    if not copy.directory:
                        links[info.st_dev, info.st_ino].append((copy, info.st_nlink))
        with ExitStack() as held:
            for role in sorted(roots if disposition else _ROOTS):
                _, fd = pins[role]
                scopes = open_scopes(role, fd, held) if open_scopes is not None else {}
                defined = SCOPES.get(role.removeprefix("scratch:"), ())
                if scopes:
                    require(scopes.keys() == set(defined), "recovery_copy_scope_unbound")
                else:
                    require(not (set(os.listdir(fd)) & {scope.name for scope in defined}),
                            "recovery_copy_scope_unbound")
                inspect(role, fd, children=tuple(scope.name for scope in scopes))
                for scope, scope_fd in scopes.items():
                    inspect(role, scope_fd, scope=scope.name)
        for aliases in links.values():
            names = {copy.name for copy, _ in aliases if copy.role == "custody"}
            require(all(count == len(aliases) for _, count in aliases)
                    and (len(aliases) == 1 or len(names) == len(aliases) == 2
                         and any(name + ".partial" in names for name in names)),
                    "recovery_copy_alias_ambiguous")
        _checked_namespace(acquisition, observed.descriptor_session, endpoint, cutover, lease,
                           disposition=disposition)
        return Inventory(tuple(copies), tuple(obligations), observed)
    except (OSError, locks.LockUnavailable, RecursionError) as error:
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
