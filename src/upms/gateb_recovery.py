"""Gate B recovery-copy observations on the existing held namespaces."""

from collections import defaultdict
from dataclasses import dataclass, replace
from hashlib import sha256
import os
from pathlib import Path, PurePosixPath
import re
import stat

from . import gateb_lock as locks, gateb_protocol as model
from .gateb_adapter import CustodyView, HostObservation
from .gateb_ledger import check_supervisor_lifecycle, is_projection_temporary, require
from .ids import is_id


_NAME = re.compile(r"upms-b8-([0-9a-f]{64})-([1-9][0-9]*)(\.upmsimg\.partial|\.upmsimg|\.working|\.staging)")
_FORMS = {
    ".upmsimg": ("custody", "sealed"),
    ".upmsimg.partial": ("custody", "partial"),
    ".working": ("custody", "working"),
    ".staging": ("scratch:decompress", "staging"),
}
_OTHER_OWNERS = frozenset(("stage", "scratch:verify", "scratch:diag"))
_ROOTS = _OTHER_OWNERS | {"custody", "scratch:decompress"}
_READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC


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


def prospective_copies(enrollment, attempt, destinations, *, generations):
    """Derive the copy-owner obligations that precede the first writer.

    The three additional copy owners supply their exact names. The caller
    still needs the durable model INVENTORY record before admitting a writer.
    """
    require(type(attempt) is int and attempt > 0, "recovery_copy_attempt_unproved")
    require(tuple(generations) == model.PROFILE_SCRATCH
            and all(type(number) is int and number > 0 for number in generations.values()),
            "recovery_copy_generation_unproved")
    stem = f"upms-b8-{_tag(enrollment)}-{attempt}"
    names = tuple(destinations)
    require({role for role, _, _ in names} == _OTHER_OWNERS, "recovery_copy_owners_incomplete")
    require(all(_basename(name) and not is_projection_temporary(role, name)
                and not name.startswith(("upms-b8-", "upgrade-")) and type(directory) is bool
                for role, name, directory in names),
            "recovery_copy_destination_unproved")
    require(len(names) == len({(role, name) for role, name, _ in names}), "recovery_copy_destination_ambiguous")
    return tuple(Copy(role, stem + suffix, kind, attempt, kind == "staging", generations.get(role))
                 for suffix, (role, kind) in _FORMS.items()) + tuple(
        Copy(role, name, "destination", attempt, directory, generations.get(role)) for role, name, directory in names)


def _checked_namespace(acquisition, descriptor_session, endpoint, cutover, lease):
    check_supervisor_lifecycle(acquisition)
    endpoint = Path(endpoint)
    require(all(lock.root.is_relative_to(acquisition.root) and lock.actor == "S" and lock.mode == "exclusive"
                and lock.protocol == locks.PROTOCOL for lock in (cutover, lease))
            and cutover.root == lease.root
            and cutover.target == endpoint.with_name(endpoint.name + ".cutover")
            and lease.target == endpoint.with_name(endpoint.name + ".lease"),
            "recovery_copy_namespace_exclusion_unproved")
    cutover.check()
    lease.check()
    require(isinstance(descriptor_session, locks._DescriptorSession), "descriptor_session_unproved")
    descriptor_session.revalidate(acquisition)
    # The B-0b helper owns the revalidated duplicates. Reuse those exact pins.
    pins = descriptor_session._pins
    require(_ROOTS <= pins.keys(), "recovery_copy_allocation_unavailable")
    return pins


def _classify(role, name, tag, obligations):
    matched = _NAME.fullmatch(name)
    if matched:
        found, ordinal, suffix = matched.groups()
        expected_role, kind = _FORMS[suffix]
        require(role == expected_role, "recovery_copy_at_wrong_root")
        # int() can refuse an overlong decimal; preserve that as a producer hold.
        try:
            attempt = int(ordinal)
        except ValueError as error:
            raise model.Refused("recovery_copy_name_unclassifiable") from error
        return Copy(role, name, kind, attempt if found == tag else 0, kind == "staging")
    if name.startswith("upgrade-"):
        base = name.removeprefix("upgrade-").removesuffix(".partial")
        if base.endswith(".upmsimg") and is_id(base.removesuffix(".upmsimg")):
            require(role == "custody", "recovery_copy_at_wrong_root")
            kind = "legacy-partial" if name.endswith(".partial") else "legacy-sealed"
            return Copy(role, name, kind, 0)
    require((role, name) in obligations, "recovery_copy_name_unclassifiable")
    return obligations[role, name]


def _lookup(fd, name, *, directory):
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
                and info.st_uid == os.geteuid() and bool(info.st_mode & stat.S_IRUSR)
                and not info.st_mode & 0o022 and (not directory or bool(info.st_mode & stat.S_IXUSR)),
                "recovery_copy_unreadable")
        require(os.path.samestat(info, os.stat(name, dir_fd=fd, follow_symlinks=False)),
                "recovery_copy_identity_changed")
        return info
    finally:
        os.close(opened)


def observe_inventory(acquisition, observed, endpoint, cutover, lease, enrollment, obligations=()):
    """Observe even names whose attempt is absent from the ledger.

    Each root is positively enumerated and each expected name is looked up
    against its pin. A failed scan returns no absence claim to the adapter.
    """
    try:
        tag = _tag(enrollment) if enrollment is not None else None
        pins = _checked_namespace(acquisition, observed.descriptor_session, endpoint, cutover, lease)
        require(tuple(slot.role for slot in observed.scratches) == model.PROFILE_SCRATCH,
                "recovery_copy_allocation_unavailable")
        generations = {}
        for slot in observed.scratches:
            require(type(slot.mapping) is int and slot.mapping > 0 and slot.directory is not None
                    and slot.directory.role == slot.role
                    and slot.directory.inode == os.fstat(pins[slot.role][1]).st_ino,
                    "recovery_copy_allocation_unavailable")
            generations[slot.role] = slot.mapping
        expected = {(copy.role, copy.name): copy for copy in obligations}
        require(len(expected) == len(obligations), "recovery_copy_destination_ambiguous")
        require(all(role in _ROOTS and _basename(name) and not is_projection_temporary(role, name)
                    for role, name in expected), "recovery_copy_destination_unproved")
        require(all(generations.get(copy.role) == copy.generation for copy in obligations),
                "recovery_copy_allocation_unavailable")
        copies = []
        links = defaultdict(list)
        for role in sorted(_ROOTS):
            _, fd = pins[role]
            listed = set(os.listdir(fd))
            for name in sorted(listed | {name for root, name in expected if root == role}):
                if is_projection_temporary(role, name):
                    continue
                copy = _classify(role, name, tag, expected)
                info = _lookup(fd, name, directory=copy.directory)
                require((info is not None) == (name in listed), "recovery_copy_inventory_changed")
                if info is not None:
                    copies.append(replace(copy, generation=generations.get(role)))
                    if not copy.directory:
                        links[info.st_dev, info.st_ino].append((copy, info.st_nlink))
        for aliases in links.values():
            names = {copy.name for copy, _ in aliases if copy.role == "custody"}
            require(all(count == len(aliases) for _, count in aliases)
                    and (len(aliases) == 1 or len(names) == len(aliases) == 2
                         and any(name + ".partial" in names for name in names)),
                    "recovery_copy_alias_ambiguous")
        _checked_namespace(acquisition, observed.descriptor_session, endpoint, cutover, lease)
        return Inventory(tuple(copies), tuple(obligations), observed)
    except (OSError, locks.LockUnavailable) as error:
        raise model.Refused("recovery_copy_inventory_unproved") from error


def verify_partial_alias(acquisition, descriptor_session, endpoint, cutover, lease, enrollment, final_name,
                         durable_final_fd, *, settled_selection):
    """Check the namespace precondition for partial cleanup, without unlinking.

    The sealer's exact final-link durability proof supplies the held descriptor.
    A name lookup or equal bytes cannot supply that proof.
    """
    require(settled_selection is False, "recovery_copy_removal_held_by_od5")
    require(durable_final_fd is not None, "recovery_copy_final_durability_unproved")
    require(_basename(final_name), "recovery_copy_name_unclassifiable")
    copy = _classify("custody", final_name, _tag(enrollment), {})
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
